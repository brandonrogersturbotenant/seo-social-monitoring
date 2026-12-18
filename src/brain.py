import json
import re
from datetime import date

from src.config import BRAIN_PATH, LEARNINGS_PATH

MAX_SNIPPET_CHARS = 280


def load_brain() -> dict:
    if BRAIN_PATH.exists():
        with open(BRAIN_PATH) as f:
            brain = json.load(f)
        _normalize_topics(brain)
        return brain
    return {"version": 1, "topics": [], "processed_urls": []}


def _coerce_snippet(topic: dict) -> str:
    """Prefer snippet; fall back to legacy action_items/bullets."""
    snippet = (topic.get("snippet") or "").strip()
    if snippet:
        return snippet[:MAX_SNIPPET_CHARS]

    items = topic.get("action_items") or topic.get("bullets") or []
    for item in items:
        text = str(item).strip()
        if text:
            return text[:MAX_SNIPPET_CHARS]
    return ""


def _normalize_topics(brain: dict) -> None:
    """Migrate legacy multi-bullet topics into a single evolving snippet."""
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


def save_brain(brain: dict) -> None:
    _normalize_topics(brain)
    BRAIN_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(BRAIN_PATH, "w") as f:
        json.dump(brain, f, indent=2)
        f.write("\n")
    _generate_learnings_md(brain)


def filter_unprocessed(articles: list, brain: dict) -> list:
    processed = set(brain.get("processed_urls", []))
    return [a for a in articles if a.url not in processed]


def mark_processed(brain: dict, urls: list[str]) -> None:
    processed = set(brain.get("processed_urls", []))
    processed.update(urls)
    brain["processed_urls"] = sorted(processed)


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:60] or "topic"


def apply_brain_updates(brain: dict, updates: dict) -> None:
    """Merge Claude's incremental brain updates into the playbook.

    Each run returns only NEW/CHANGED topics plus optional drop_topic_ids.
    Unmentioned topics are kept. Updated topics replace their snippet in place
    so the brain improves over time without growing into bullet lists.
    """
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
            # Accept legacy action_items from an older prompt shape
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
    _normalize_topics(brain)


def _generate_learnings_md(brain: dict) -> None:
    LEARNINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# SEO Brain — Running Learnings\n"]
    lines.append(
        "Bite-sized playbook. Each topic is one evolving snippet — rewritten "
        "in place when new info arrives, not a growing bullet list.\n"
    )

    topics = sorted(brain.get("topics", []), key=lambda t: (t.get("title") or "").lower())
    if not topics:
        lines.append("_No learnings yet. They'll appear here after the first briefing._\n")
    else:
        for topic in topics:
            lines.append(f"## {topic['title']}\n")
            snippet = _coerce_snippet(topic)
            if snippet:
                lines.append(f"{snippet}\n")
            else:
                lines.append("_(empty)_")
            lines.append("")

    LEARNINGS_PATH.write_text("\n".join(lines))
