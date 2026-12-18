from __future__ import annotations

import json
from datetime import date

import anthropic

from src.config import get_env, load_sources
from src.fetcher import Article

# Override with ANTHROPIC_MODEL if needed (default: current Sonnet)
DEFAULT_MODEL = "claude-sonnet-5"
MAX_TODAYS_INSIGHTS = 12
MAX_TOKENS = 8000
MAX_SNIPPET_CHARS = 280


def _build_prompt(articles: list[Article], brain: dict, *, compact: bool = False) -> str:
    config = load_sources()
    brands = ", ".join(config["brands"])
    today = date.today().strftime("%A, %B %d, %Y")
    insight_cap = 6 if compact else MAX_TODAYS_INSIGHTS

    articles_text = ""
    for i, a in enumerate(articles, 1):
        summary = a.summary[:280] if compact else a.summary
        articles_text += f"""
--- Article {i} ---
Source: {a.source}
Title: {a.title}
URL: {a.url}
Published: {a.published.isoformat()}
Summary: {summary}
"""

    brain_for_prompt = [
        {
            "id": t.get("id"),
            "title": t.get("title"),
            "snippet": (t.get("snippet") or "")[:MAX_SNIPPET_CHARS],
        }
        for t in brain.get("topics", [])
    ]
    brain_summary = json.dumps(brain_for_prompt, indent=2)

    return f"""You are an expert SEO analyst preparing a skimmable morning briefing for Brandon, who manages SEO for these rental/property management brands: {brands}.

Today is {today}.

## Your tasks

### A) Today's briefing (top of email)
1. Read EXISTING BRAIN and NEW ARTICLES.
2. Consolidate into at most {insight_cap} distinct TOPICS (group related coverage; not one card per article).
3. Prioritize what Brandon can act on this week for the brands above. Skip fluff / product ads.
4. Cite the best primary source URL per topic (prefer Google/official docs when available).
5. Mark each topic with brainworthy true/false (see rules below).
6. For each topic, optionally set brand_angle: one short sentence on why it matters for our portfolio (no need to list every domain).

Include BOTH:
- Actionable work we can do on brand websites (schema, content, CWV, local/GBP, internal linking, AI citation strategy, measurement, crawler policy, etc.)
- Interesting "cool new feature" / industry FYI items worth knowing today

Also return priorities: up to 3 short strings naming the most important ACTION items from today (what Brandon should do first). Empty list on a quiet day.

### CRITICAL: Google Search Status / core updates
Articles from "Google Search Status" (status.search.google.com) are highest priority.
- If ANY core update, spam update, ranking update, or search-system incident is announced or rolling out:
  - Always include it in todays_insights (do not drop it when capping).
  - Put it first in priorities.
  - Topic title like "Google Core Update" / "Google Spam Update" / "Google Search Incident".
  - Summary MUST give a quick rundown: what Google announced, whether it's rolling out / completed, and what it targets or is planned to do (in plain language).
  - brainworthy=true; update the brain snippet for that topic.
  - Prefer the official status.search.google.com URL as the source link.

### B) Brain updates — INCREMENTAL, ONE SNIPPET PER TOPIC
The brain is a durable playbook of bite-sized notes Brandon can skim later.
Each topic is ONE short snippet (1–2 sentences, under {MAX_SNIPPET_CHARS} chars) — NOT a bullet list.

Return ONLY topics that are NEW or materially CHANGED today (brainworthy=true).
Do NOT re-emit the full brain. Unmentioned existing topics are kept as-is.
Use drop_topic_ids only to remove topics that are no longer useful.

When updating an existing topic:
- Rewrite the snippet so it absorbs the new info and improves clarity.
- Do NOT append history, dated notes, or extra bullets.
- The snippet should get sharper over time, not longer.

Snippet style:
- Punchy, actionable or situationally useful.
- No brand domain names.
- No dates like "Sep 2026:" prefixes.
- Good: "Hold off blocking AI bots until first-party logs prove referral theft — CDN toggles often exempt Googlebot and won't cover Bing until early 2027."
- Bad: multi-bullet chronicles or long "Source says..." dumps.

### brainworthy rules
Set brainworthy=true when the topic implies durable work or ongoing situational awareness on our sites, e.g.:
- audits, tests, content/structure changes, schema, CWV, local/GBP ops, measurement/KPI changes, crawler/CDN policy, citation/AEO strategy
- Google core/spam/ranking updates (always)

Set brainworthy=false when it's mainly a cool feature with nothing clear to track or implement yet.

FYI items still appear in todays_insights — they just must NOT appear in brain_updates.

## Topic title rules (today + brain)
Short sortable labels: "Schema", "AI Citations", "Google Core Update", "AI Overviews", "Local SEO / GBP", "GSC Reporting", "AI Crawler Access".
NOT long article headlines.

## Today's action item rules
- High-level projects, audits, or concepts to test (or empty list for pure awareness items)
- No brand domain names
- 1–3 concise action items per topic when brainworthy; optional/empty for FYI

## Response format

Return ONLY valid JSON (no markdown fences). Keep it compact — stay well under output limits:
{{
  "priorities": ["Most important action for today", "..."],
  "todays_insights": [
    {{
      "type": "new" | "update",
      "topic": "Short Topic Title",
      "summary": "1-2 sentence summary of what changed or was learned.",
      "action_items": ["...", "..."],
      "brand_angle": "Optional one-liner on portfolio relevance.",
      "source": "Source name",
      "url": "https://article-url",
      "brainworthy": true
    }}
  ],
  "brain_updates": {{
    "topics": [
      {{
        "id": "kebab-case-slug",
        "title": "Short Topic Title",
        "snippet": "One improved 1-2 sentence bite-sized note (under {MAX_SNIPPET_CHARS} chars). Replaces the prior snippet."
      }}
    ],
    "drop_topic_ids": ["optional-ids-to-remove"]
  }},
  "no_news_summary": "If nothing worth reporting today, a brief note."
}}

todays_insights: at most {insight_cap} topics (Google Status updates always included first). Prefer ACTION over FYI when capping.
brain_updates.topics: ONLY new/changed brainworthy topics (often 0–5). Each has one snippet. Never dump the full brain.

## EXISTING BRAIN
{brain_summary if brain_summary.strip() != "[]" else "Empty — this is the first run."}

## NEW ARTICLES
{articles_text if articles_text.strip() else "No new articles found — return empty todays_insights and empty brain_updates unless a brain topic should be dropped."}
"""


def generate_briefing(articles: list[Article], brain: dict) -> dict:
    # Always call Claude so new articles become insights / brain updates,
    # even on quiet news days (empty insights + empty updates is fine).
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
        # Don't retry config/billing failures — only truncated/invalid JSON.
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

    insights = data.get("todays_insights") or []
    if not isinstance(insights, list):
        insights = []
    data["todays_insights"] = insights[:MAX_TODAYS_INSIGHTS]

    if "priorities" not in data or not isinstance(data.get("priorities"), list):
        data["priorities"] = [
            i.get("topic")
            for i in data["todays_insights"]
            if i.get("brainworthy", True) and i.get("topic")
        ][:3]

    if "brain_updates" not in data or not isinstance(data.get("brain_updates"), dict):
        data["brain_updates"] = {"topics": [], "drop_topic_ids": []}

    return data


def _extract_text(response) -> str:
    """Pull the assistant text from a Messages response (skip thinking blocks)."""
    parts = []
    for block in response.content:
        if getattr(block, "type", None) == "text":
            parts.append(block.text)
    if not parts:
        raise RuntimeError("Claude returned no text content in the response.")
    return "\n".join(parts)
