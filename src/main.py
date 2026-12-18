"""SEO Morning Brief — daily RSS monitoring pipeline."""

from __future__ import annotations

import os
import sys
from collections import Counter

from src.brain import (
    apply_brain_updates,
    filter_unprocessed,
    load_brain,
    mark_processed,
    save_brain,
)
from src.emailer import send_briefing, send_failure_alert
from src.fetcher import diversify_articles, fetch_recent_articles
from src.summarizer import generate_briefing


def _github_run_url() -> str | None:
    server = os.environ.get("GITHUB_SERVER_URL", "https://github.com").rstrip("/")
    repo = os.environ.get("GITHUB_REPOSITORY")
    run_id = os.environ.get("GITHUB_RUN_ID")
    if repo and run_id:
        return f"{server}/{repo}/actions/runs/{run_id}"
    return None


def run() -> None:
    print("SEO Morning Brief — starting run\n")

    # 1. Fetch articles from last 24 hours
    print("1. Fetching RSS feeds (last 24h)...")
    articles = fetch_recent_articles(hours=24)
    by_source = Counter(a.source for a in articles)
    print(f"   Found {len(articles)} articles across all feeds")
    if by_source:
        print("   By source: " + ", ".join(f"{k}={v}" for k, v in sorted(by_source.items())))

    # 2. Load brain and filter already-processed
    brain = load_brain()
    new_articles = filter_unprocessed(articles, brain)
    print(f"   {len(new_articles)} are new (not previously processed)")

    # 3. Diversify across sources, then generate briefing
    print("\n2. Generating briefing with Claude...")
    articles_to_process = diversify_articles(new_articles)
    briefing = generate_briefing(articles_to_process, brain)
    insights = briefing.get("todays_insights", [])
    actionable = sum(1 for i in insights if i.get("brainworthy", True))
    fyi = len(insights) - actionable
    print(f"   {len(insights)} topics ({actionable} actionable → brain, {fyi} FYI only)")
    priorities = briefing.get("priorities") or []
    if priorities:
        print("   Priorities: " + " | ".join(str(p) for p in priorities[:3]))

    # 4. Update brain (incremental — only new/changed actionable topics)
    print("\n3. Updating brain...")
    apply_brain_updates(brain, briefing.get("brain_updates", {}))
    mark_processed(brain, [a.url for a in articles_to_process])
    save_brain(brain)
    print(f"   Brain now has {len(brain.get('topics', []))} actionable topics")

    # 5. Send email
    print("\n4. Sending email...")
    send_briefing(briefing, brain)

    print("\nDone.")


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        try:
            send_failure_alert(str(exc), run_url=_github_run_url())
        except Exception as alert_exc:
            print(f"Also failed to send failure alert: {alert_exc}", file=sys.stderr)
        sys.exit(1)
