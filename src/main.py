"""SEO Morning Brief — daily RSS monitoring pipeline."""

from __future__ import annotations

import os
import sys
from collections import Counter

from src.brain import (
    apply_standing_focus,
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

    print("1. Fetching RSS feeds (last 24h)...")
    articles = fetch_recent_articles(hours=24)
    by_source = Counter(a.source for a in articles)
    print(f"   Found {len(articles)} articles across all feeds")
    if by_source:
        print("   By source: " + ", ".join(f"{k}={v}" for k, v in sorted(by_source.items())))

    brain = load_brain()
    new_articles = filter_unprocessed(articles, brain)
    print(f"   {len(new_articles)} are new (not previously processed)")

    print("\n2. Generating skim briefing with Claude...")
    articles_to_process = diversify_articles(new_articles)
    briefing = generate_briefing(articles_to_process, brain)
    updates = briefing.get("updates") or []
    focus = briefing.get("standing_focus") or []
    print(f"   {len(updates)} source updates · {len(focus)} standing focus lines")
    if updates:
        print("   Sources: " + ", ".join(u.get("source", "?") for u in updates))

    print("\n3. Updating standing focus...")
    apply_standing_focus(brain, focus)
    mark_processed(brain, [a.url for a in articles_to_process])
    save_brain(brain)
    print(f"   Standing focus now has {len(brain.get('standing_focus') or [])} items")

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
