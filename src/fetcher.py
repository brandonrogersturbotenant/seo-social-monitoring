from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import re

import feedparser
import httpx

from src.config import load_sources

# Prefer completeness: include many posts, but still round-robin so
# high-volume publishers (SER, SEJ) don't crowd out quieter sources.
MAX_PER_SOURCE = 15
MAX_ARTICLES_PER_RUN = 100
# Always include every recent item from these feeds before round-robin fill
PRIORITY_SOURCES = frozenset({"Google Search Status"})
# Core updates / status posts stay visible across multiple mornings
PRIORITY_LOOKBACK_HOURS = 72
DEFAULT_LOOKBACK_HOURS = 24


@dataclass
class Article:
    title: str
    url: str
    source: str
    published: datetime
    summary: str
    # Unique id for dedupe/processed tracking (Atom entry id may differ from link)
    uid: str = field(default="")

    def __post_init__(self) -> None:
        if not self.uid:
            self.uid = self.url


def _parse_published(entry: dict) -> datetime | None:
    for field_name in ("published_parsed", "updated_parsed"):
        parsed = entry.get(field_name)
        if parsed:
            return datetime(*parsed[:6], tzinfo=timezone.utc)

    for field_name in ("published", "updated"):
        raw = entry.get(field_name)
        if raw:
            try:
                return parsedate_to_datetime(raw).astimezone(timezone.utc)
            except (TypeError, ValueError):
                continue
    return None


def _clean_summary(entry: dict) -> str:
    summary = entry.get("summary", "") or entry.get("description", "")
    text = re.sub(r"<[^>]+>", " ", summary)
    return " ".join(text.split())[:500]


def _entry_uid(entry: dict, link: str) -> str:
    """Prefer Atom/RSS entry id so status updates with the same link aren't dropped."""
    entry_id = (entry.get("id") or "").strip()
    return entry_id or link


def fetch_recent_articles(
    hours: int = DEFAULT_LOOKBACK_HOURS,
    *,
    priority_hours: int = PRIORITY_LOOKBACK_HOURS,
) -> list[Article]:
    config = load_sources()
    now = datetime.now(timezone.utc)
    default_cutoff = now - timedelta(hours=hours)
    priority_cutoff = now - timedelta(hours=priority_hours)
    seen_uids: set[str] = set()
    articles: list[Article] = []

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "application/rss+xml, application/xml, text/xml, */*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }
    with httpx.Client(timeout=30, follow_redirects=True, headers=headers) as client:
        for feed in config["rss_feeds"]:
            name = feed["name"]
            url = feed["url"]
            cutoff = priority_cutoff if name in PRIORITY_SOURCES else default_cutoff
            try:
                response = client.get(url)
                response.raise_for_status()
                parsed = feedparser.parse(response.text)
            except Exception as exc:
                print(f"  [warn] Failed to fetch {name}: {exc}")
                continue

            for entry in parsed.entries:
                link = entry.get("link", "").strip()
                if not link:
                    continue
                uid = _entry_uid(entry, link)
                if uid in seen_uids:
                    continue

                published = _parse_published(entry)
                if published is None or published < cutoff:
                    continue

                seen_uids.add(uid)
                articles.append(
                    Article(
                        title=entry.get("title", "Untitled").strip(),
                        url=link,
                        source=name,
                        published=published,
                        summary=_clean_summary(entry),
                        uid=uid,
                    )
                )

    articles.sort(key=lambda a: a.published, reverse=True)
    return articles


def diversify_articles(
    articles: list[Article],
    max_total: int = MAX_ARTICLES_PER_RUN,
    max_per_source: int = MAX_PER_SOURCE,
) -> list[Article]:
    """Round-robin across sources so high-volume feeds don't monopolize the brief."""
    if not articles:
        return []

    by_source: dict[str, list[Article]] = defaultdict(list)
    for article in articles:
        by_source[article.source].append(article)

    for source in by_source:
        by_source[source].sort(key=lambda a: a.published, reverse=True)

    selected: list[Article] = []
    selected_uids: set[str] = set()
    per_source_counts: dict[str, int] = defaultdict(int)

    # Pass 0: pin priority feeds (e.g. Google Search Status / core updates)
    for source in sorted(PRIORITY_SOURCES):
        for article in by_source.get(source, []):
            if len(selected) >= max_total:
                break
            if per_source_counts[source] >= max_per_source:
                break
            if article.uid in selected_uids:
                continue
            selected.append(article)
            selected_uids.add(article.uid)
            per_source_counts[source] += 1

    # Pass 1: one newest article per remaining source
    sources_by_newest = sorted(
        by_source.keys(),
        key=lambda s: by_source[s][0].published,
        reverse=True,
    )
    for source in sources_by_newest:
        if len(selected) >= max_total:
            break
        if source in PRIORITY_SOURCES and per_source_counts[source]:
            continue
        article = by_source[source][0]
        if article.uid in selected_uids:
            continue
        selected.append(article)
        selected_uids.add(article.uid)
        per_source_counts[source] = 1

    # Pass 2: fill remaining slots round-robin, respecting per-source cap
    changed = True
    while len(selected) < max_total and changed:
        changed = False
        for source in sources_by_newest:
            if len(selected) >= max_total:
                break
            if per_source_counts[source] >= max_per_source:
                continue
            for article in by_source[source]:
                if article.uid in selected_uids:
                    continue
                selected.append(article)
                selected_uids.add(article.uid)
                per_source_counts[source] += 1
                changed = True
                break

    selected.sort(key=lambda a: a.published, reverse=True)

    source_summary = ", ".join(
        f"{src}={count}" for src, count in sorted(per_source_counts.items())
    )
    print(f"   Diversified to {len(selected)} articles ({source_summary})")
    return selected


def select_articles_for_brief(
    recent: list[Article],
    brain: dict,
    *,
    min_sources: int = 6,
) -> list[Article]:
    """Build the article set for today's skim.

    - Prefer never-seen articles
    - Always include Google Search Status from the priority lookback (even if seen)
    - If the day would be too thin, backfill other recent sources so the brief
      still reflects the last 24h industry pulse
    """
    from src.brain import filter_unprocessed

    processed = set(brain.get("processed_urls", []))
    new_articles = filter_unprocessed(recent, brain)
    status = [a for a in recent if a.source in PRIORITY_SOURCES]

    seed: list[Article] = []
    seen: set[str] = set()
    for article in list(status) + list(new_articles):
        if article.uid in seen:
            continue
        seed.append(article)
        seen.add(article.uid)

    selected = diversify_articles(seed)
    selected_uids = {a.uid for a in selected}
    sources = {a.source for a in selected}

    if len(sources) < min_sources:
        # Backfill distinct publishers from the full recent window (processed OK)
        for article in diversify_articles(recent):
            if article.uid in selected_uids:
                continue
            if article.source in sources:
                continue
            selected.append(article)
            selected_uids.add(article.uid)
            sources.add(article.source)
            if len(sources) >= min_sources:
                break

    selected.sort(
        key=lambda a: (
            0 if a.source in PRIORITY_SOURCES else 1,
            -a.published.timestamp(),
        )
    )
    print(
        f"   Brief set: {len(selected)} articles across {len(sources)} sources "
        f"({sum(1 for a in selected if a.uid not in processed and a.url not in processed)} new)"
    )
    return selected
