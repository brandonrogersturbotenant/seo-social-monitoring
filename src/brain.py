import json
import re
from datetime import date

from src.config import BRAIN_PATH, LEARNINGS_PATH

MAX_SNIPPET_CHARS = 280
MAX_STANDING_FOCUS = 8
MAX_FOCUS_CHARS = 180


def load_brain() -> dict:
    if BRAIN_PATH.exists():
        with open(BRAIN_PATH) as f:
            brain = json.load(f)
        _normalize_brain(brain)
        return brain
    return {
        "version": 2,
        "standing_focus": [],
        "topics": [],
        "processed_urls": [],
    }


def _coerce_snippet(topic: dict) -> str:
    snippet = (topic.get("snippet") or "").strip()
    if snippet:
        return snippet[:MAX_SNIPPET_CHARS]

    items = topic.get("action_items") or topic.get("bullets") or []
    for item in items:
        text = str(item).strip()
        if text:
            return text[:MAX_SNIPPET_CHARS]
    return ""


def _normalize_brain(brain: dict) -> None:
    """Normalize topics + seed standing_focus from archive if missing."""
    brain.setdefault("version", 2)
    brain.setdefault("topics", [])
    brain.setdefault("processed_urls", [])

    for topic in brain.get("topics", []):
        snippet = _coerce_snippet(topic)
        if snippet:
            topic["snippet"] = snippet
        else:
            topic.pop("snippet", None)
        topic.pop("action_items", None)
        topic.pop("bullets", None)
        topic.pop("sources", None)
        topic.pop("relevance_to_brands", None)

    focus = brain.get("standing_focus")
    if not isinstance(focus, list):
        focus = []
    cleaned = [str(x).strip()[:MAX_FOCUS_CHARS] for x in focus if str(x).strip()]
    if not cleaned:
        # Bootstrap from existing topic snippets so the first skim email isn't empty
        for topic in brain.get("topics", []):
            snip = _coerce_snippet(topic)
            if snip:
                cleaned.append(snip[:MAX_FOCUS_CHARS])
            if len(cleaned) >= MAX_STANDING_FOCUS:
                break
    brain["standing_focus"] = cleaned[:MAX_STANDING_FOCUS]


def save_brain(brain: dict) -> None:
    _normalize_brain(brain)
    BRAIN_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(BRAIN_PATH, "w") as f:
        json.dump(brain, f, indent=2)
        f.write("\n")
    _generate_learnings_md(brain)


def filter_unprocessed(articles: list, brain: dict) -> list:
    processed = set(brain.get("processed_urls", []))
    return [
        a
        for a in articles
        if getattr(a, "uid", None) not in processed and a.url not in processed
    ]


def mark_processed(brain: dict, articles_or_ids: list) -> None:
    """Record article uids (preferred) or raw url/id strings as processed."""
    processed = set(brain.get("processed_urls", []))
    for item in articles_or_ids:
        if hasattr(item, "uid"):
            processed.add(item.uid)
            if item.url:
                processed.add(item.url)
        else:
            processed.add(str(item))
    brain["processed_urls"] = sorted(processed)


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:60] or "topic"


def apply_standing_focus(brain: dict, focus: list) -> None:
    """Replace the email standing-focus list (max 8 one-liners)."""
    cleaned = []
    for line in focus or []:
        text = str(line).strip()
        if not text:
            continue
        cleaned.append(text[:MAX_FOCUS_CHARS])
        if len(cleaned) >= MAX_STANDING_FOCUS:
            break
    if cleaned:
        brain["standing_focus"] = cleaned
        brain["standing_focus_updated"] = date.today().isoformat()


def apply_brain_updates(brain: dict, updates: dict) -> None:
    """Optional archive topic merge (legacy / depth store for LEARNINGS.md)."""
    today = date.today().isoformat()
    revised_topics = updates.get("topics") or []
    drop_ids = {str(i) for i in (updates.get("drop_topic_ids") or []) if i}
    if not revised_topics and not drop_ids:
        return

    by_id: dict[str, dict] = {}
    for topic in brain.get("topics", []):
        topic_id = topic.get("id") or _slugify(topic.get("title", "topic"))
        if topic_id in drop_ids:
            continue
        by_id[topic_id] = topic

    for topic_update in revised_topics:
        topic_id = topic_update.get("id") or _slugify(topic_update.get("title", "topic"))
        if topic_id in drop_ids:
            continue

        snippet = (topic_update.get("snippet") or "").strip()
        if not snippet:
            items = topic_update.get("action_items") or topic_update.get("bullets") or []
            for item in items:
                text = str(item).strip()
                if text:
                    snippet = text
                    break
        if not snippet:
            continue

        by_id[topic_id] = {
            "id": topic_id,
            "title": topic_update.get("title") or topic_id,
            "snippet": snippet[:MAX_SNIPPET_CHARS],
            "last_updated": today,
        }

    brain["topics"] = sorted(
        by_id.values(),
        key=lambda t: (t.get("title") or "").lower(),
    )


def _generate_learnings_md(brain: dict) -> None:
    LEARNINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# SEO Brain\n"]
    lines.append(
        "Email shows only **Standing focus** (≤8 one-liners). "
        "Archive topics below are for depth, not the daily skim.\n"
    )

    focus = brain.get("standing_focus") or []
    lines.append("## Standing focus\n")
    if focus:
        for item in focus:
            lines.append(f"- {item}")
        lines.append("")
    else:
        lines.append("_Empty — will fill on the next briefing run._\n")

    topics = sorted(brain.get("topics", []), key=lambda t: (t.get("title") or "").lower())
    if topics:
        lines.append("## Archive\n")
        for topic in topics:
            snip = _coerce_snippet(topic)
            if snip:
                lines.append(f"- **{topic.get('title') or topic.get('id')}:** {snip}")
        lines.append("")

    LEARNINGS_PATH.write_text("\n".join(lines))
