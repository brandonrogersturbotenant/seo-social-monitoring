from __future__ import annotations

import json
from datetime import date

import anthropic

from src.config import get_env, load_sources
from src.fetcher import Article

DEFAULT_MODEL = "claude-sonnet-5"
MAX_UPDATES = 8
MAX_STANDING_FOCUS = 8
MAX_TOKENS = 6000
MAX_BLURB_CHARS = 420
MAX_FOCUS_CHARS = 180


def _build_prompt(articles: list[Article], brain: dict, *, compact: bool = False) -> str:
    config = load_sources()
    brands = ", ".join(config["brands"])
    today = date.today().strftime("%A, %B %d, %Y")
    update_cap = 5 if compact else MAX_UPDATES
    focus_cap = 5 if compact else MAX_STANDING_FOCUS

    articles_text = ""
    for i, a in enumerate(articles, 1):
        summary = a.summary[:220] if compact else a.summary[:400]
        articles_text += f"""
--- Article {i} ---
Source: {a.source}
Title: {a.title}
URL: {a.url}
Published: {a.published.isoformat()}
Summary: {summary}
"""

    standing = brain.get("standing_focus") or []
    # Compact archive context — titles only so the model can merge/drop into standing focus
    archive_titles = [t.get("title") for t in brain.get("topics", []) if t.get("title")]
    brain_context = json.dumps(
        {
            "standing_focus": standing[:MAX_STANDING_FOCUS],
            "archive_topic_titles": archive_titles[:40],
        },
        indent=2,
    )

    return f"""You are Brandon's SEO skim brief writer. Brands: {brands}.
Today is {today}.

Goal: a brief he can finish in under 5 minutes. Ruthlessly short. No essays. No card layouts.

## A) Today's updates — one bullet per SOURCE
Return at most {update_cap} items. ONE item per source (merge that source's stories into one blurb).
Skip fluff, product ads, and minor noise.

Each blurb is MAX 3 short sentences covering: what happened → why it matters → what to do (or "watch only").
No brand domain names. Under {MAX_BLURB_CHARS} characters.

### CRITICAL: Google Search Status
If Google Search Status has a core/spam/ranking update or incident:
- It MUST be first in updates
- Blurb = quick rundown of what Google announced, rollout/completed status, and what to do
- Prefer the official status.search.google.com URL

## B) Standing focus — the email "brain" (COMPLETE rewrite every run)
Return a COMPLETE revised standing_focus list of at most {focus_cap} one-liners.
These are the only brain items in the email — highest-leverage actions, live situations, and research findings worth acting on.
Rewrite/merge/drop from the existing standing_focus + today's news + archive titles.
Each line under {MAX_FOCUS_CHARS} chars. No dates as prefixes. No brand domains.
Do NOT return 50 topics. Do NOT use multi-bullet mini-essays.

## Response format — ONLY valid JSON, no markdown fences
{{
  "updates": [
    {{
      "source": "Source name",
      "url": "https://best-link",
      "blurb": "What happened. Why it matters. What to do."
    }}
  ],
  "standing_focus": [
    "One-liner standing note (complete revised list, max {focus_cap})"
  ],
  "no_news_summary": "Only if updates is empty — one quiet-day sentence."
}}

## EXISTING BRAIN CONTEXT
{brain_context}

## NEW ARTICLES
{articles_text if articles_text.strip() else "No new articles — revise standing_focus only; updates may be empty."}
"""


def generate_briefing(articles: list[Article], brain: dict) -> dict:
    client_kwargs = {"api_key": get_env("ANTHROPIC_API_KEY")}
    workspace_id = get_env("ANTHROPIC_WORKSPACE_ID", "")
    if workspace_id:
        client_kwargs["default_headers"] = {"anthropic-workspace-id": workspace_id}

    client = anthropic.Anthropic(**client_kwargs)
    model = get_env("ANTHROPIC_MODEL", DEFAULT_MODEL)

    try:
        return _call_and_parse(client, model, articles, brain, compact=False)
    except RuntimeError as first_exc:
        msg = str(first_exc).lower()
        if any(
            s in msg
            for s in ("model not found", "credit balance", "workspace id", "missing required")
        ):
            raise
        print(f"  [warn] Briefing parse failed ({first_exc}); retrying compact prompt...")
        return _call_and_parse(client, model, articles, brain, compact=True)


def _call_and_parse(
    client: anthropic.Anthropic,
    model: str,
    articles: list[Article],
    brain: dict,
    *,
    compact: bool,
) -> dict:
    prompt = _build_prompt(articles, brain, compact=compact)

    try:
        response = client.messages.create(
            model=model,
            max_tokens=MAX_TOKENS,
            thinking={"type": "disabled"},
            messages=[{"role": "user", "content": prompt}],
        )
    except anthropic.NotFoundError as exc:
        raise RuntimeError(
            f"Anthropic model not found: {model}. "
            "Set ANTHROPIC_MODEL to a valid model ID (e.g. claude-sonnet-5)."
        ) from exc
    except anthropic.BadRequestError as exc:
        message = str(exc).lower()
        if "credit balance" in message:
            raise RuntimeError(
                "Anthropic API credit balance is too low. "
                "Add credits at https://console.anthropic.com/settings/billing"
            ) from exc
        if "workspace" in message:
            raise RuntimeError(
                "This Anthropic API key requires a workspace ID. "
                "Add GitHub secret ANTHROPIC_WORKSPACE_ID (looks like wrkspc_...), "
                "or create a workspace-scoped key in the Anthropic console."
            ) from exc
        raise

    stop_reason = getattr(response, "stop_reason", None)
    raw = _extract_text(response).strip()
    if raw.startswith("```"):
        raw = raw.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    if stop_reason == "max_tokens":
        raise RuntimeError(
            f"Claude hit max_tokens ({MAX_TOKENS}); response truncated "
            f"({len(raw)} chars). Will retry compact if available."
        )

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            f"Invalid JSON from Claude ({exc}); first 200 chars: {raw[:200]!r}"
        ) from exc

    if not isinstance(data, dict):
        raise RuntimeError("Claude JSON root must be an object.")

    return _normalize_briefing(data)


def _normalize_briefing(data: dict) -> dict:
    """Normalize new skim schema; also accept legacy todays_insights shape."""
    updates = data.get("updates")
    if not isinstance(updates, list):
        # Legacy fallback
        legacy = data.get("todays_insights") or []
        updates = []
        for item in legacy:
            if not isinstance(item, dict):
                continue
            parts = [
                item.get("summary") or item.get("detail") or "",
                item.get("brand_angle") or "",
            ]
            actions = item.get("action_items") or []
            if actions:
                parts.append(" ".join(str(a) for a in actions[:2]))
            blurb = " ".join(p.strip() for p in parts if p and str(p).strip())
            updates.append(
                {
                    "source": item.get("source") or item.get("topic") or "Source",
                    "url": item.get("url") or "#",
                    "blurb": blurb[:MAX_BLURB_CHARS],
                }
            )

    cleaned_updates = []
    seen_sources: set[str] = set()
    for item in updates:
        if not isinstance(item, dict):
            continue
        source = str(item.get("source") or "").strip() or "Source"
        source_key = source.lower()
        if source_key in seen_sources:
            continue
        seen_sources.add(source_key)
        blurb = str(item.get("blurb") or item.get("summary") or "").strip()
        if not blurb:
            continue
        cleaned_updates.append(
            {
                "source": source,
                "url": str(item.get("url") or "#").strip() or "#",
                "blurb": blurb[:MAX_BLURB_CHARS],
            }
        )
        if len(cleaned_updates) >= MAX_UPDATES:
            break

    focus = data.get("standing_focus")
    if not isinstance(focus, list):
        # Legacy: pull from brain_updates topics / priorities
        focus = []
        for p in data.get("priorities") or []:
            if p:
                focus.append(str(p))
        for t in (data.get("brain_updates") or {}).get("topics") or []:
            snip = (t.get("snippet") if isinstance(t, dict) else None) or ""
            if snip:
                focus.append(str(snip))

    cleaned_focus = []
    for line in focus:
        text = str(line).strip()
        if not text:
            continue
        cleaned_focus.append(text[:MAX_FOCUS_CHARS])
        if len(cleaned_focus) >= MAX_STANDING_FOCUS:
            break

    return {
        "updates": cleaned_updates,
        "standing_focus": cleaned_focus,
        "no_news_summary": data.get("no_news_summary") or "",
        # Keep empty legacy keys so older callers don't break
        "todays_insights": [],
        "priorities": [],
        "brain_updates": {"topics": [], "drop_topic_ids": []},
    }


def _extract_text(response) -> str:
    parts = []
    for block in response.content:
        if getattr(block, "type", None) == "text":
            parts.append(block.text)
    if not parts:
        raise RuntimeError("Claude returned no text content in the response.")
    return "\n".join(parts)
