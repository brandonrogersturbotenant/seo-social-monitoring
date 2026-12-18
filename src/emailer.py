from __future__ import annotations

from datetime import date
from html import escape

import httpx

from src.config import get_env, load_sources

LEARNINGS_URL = (
    "https://github.com/brandonrogersturbotenant/seo-social-monitoring/blob/main/brain/LEARNINGS.md"
)


def _build_html(briefing: dict, brain: dict) -> str:
    config = load_sources()
    today = date.today().strftime("%A, %B %d, %Y")
    updates = briefing.get("updates") or []
    focus = brain.get("standing_focus") or []

    html = f"""
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; max-width: 640px; margin: 0 auto; color: #1a1a1a; font-size: 15px; line-height: 1.45;">
      <h1 style="font-size: 18px; border-bottom: 2px solid #2563eb; padding-bottom: 8px; margin: 0 0 16px;">
        SEO Morning Brief — {today}
      </h1>
    """

    if updates:
        html += '<ul style="margin: 0 0 20px; padding-left: 20px;">'
        for item in updates:
            source = escape(item.get("source") or "Source")
            url = escape(item.get("url") or "#", quote=True)
            blurb = escape(item.get("blurb") or "")
            html += (
                f'<li style="margin: 0 0 12px;">'
                f'<a href="{url}" style="color:#2563eb; font-weight:600; text-decoration:none;">{source}</a>'
                f" — {blurb}</li>"
            )
        html += "</ul>"
    else:
        summary = escape(
            briefing.get("no_news_summary")
            or "Quiet news day — nothing material in the feeds."
        )
        html += f'<p style="color:#666; margin: 0 0 20px;">{summary}</p>'

    html += (
        '<h2 style="font-size: 14px; color: #2563eb; margin: 8px 0 8px; '
        'letter-spacing: 0.02em;">STANDING FOCUS</h2>'
    )
    if focus:
        html += '<ul style="margin: 0 0 8px; padding-left: 20px;">'
        for line in focus:
            html += f'<li style="margin: 0 0 8px;">{escape(str(line))}</li>'
        html += "</ul>"
    else:
        html += '<p style="color:#888; margin: 0 0 8px;">No standing items yet.</p>'

    brands = ", ".join(config["brands"])
    html += f"""
      <hr style="margin: 22px 0; border: none; border-top: 1px solid #e5e5e5;">
      <p style="font-size: 12px; color: #999; margin: 0;">
        Tracking {len(config["rss_feeds"])} feeds · Brands: {escape(brands)}.
        <br>Full archive:
        <a href="{LEARNINGS_URL}" style="color:#2563eb;">brain/LEARNINGS.md</a>
      </p>
    </div>
    """
    return html


def _send_email(*, subject: str, html: str) -> None:
    config = load_sources()
    email_to = get_env("EMAIL_TO", config["delivery"]["email"])
    email_from = get_env("RESEND_FROM", "onboarding@resend.dev")
    api_key = get_env("RESEND_API_KEY")

    response = httpx.post(
        "https://api.resend.com/emails",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "from": email_from,
            "to": [email_to],
            "subject": subject,
            "html": html,
        },
        timeout=30,
    )

    if response.status_code >= 400:
        raise RuntimeError(f"Resend API error ({response.status_code}): {response.text}")

    print(f"  Email sent to {email_to}")


def _is_google_update(item: dict) -> bool:
    blob = " ".join(
        str(item.get(k) or "")
        for k in ("source", "blurb", "url", "topic", "summary")
    ).lower()
    return any(
        needle in blob
        for needle in (
            "core update",
            "spam update",
            "google search status",
            "status.search.google",
            "ranking update",
        )
    )


def send_briefing(briefing: dict, brain: dict) -> None:
    today = date.today().strftime("%A, %B %d, %Y")
    updates = briefing.get("updates") or []
    google_updates = [i for i in updates if _is_google_update(i)]

    subject = f"SEO Morning Brief — {today}"
    if google_updates:
        subject = f"🚨 Google Update — {today}"
    elif updates:
        subject += f" · {updates[0].get('source', 'updates')}"
    else:
        subject += " · quiet day"

    _send_email(subject=subject, html=_build_html(briefing, brain))


def send_failure_alert(error: str, *, run_url: str | None = None) -> None:
    """Send a useful failure email instead of relying on GitHub's generic alert."""
    today = date.today().strftime("%A, %B %d, %Y")
    safe_error = escape(error)
    link = ""
    if run_url:
        link = (
            f'<p style="margin-top: 16px;"><a href="{escape(run_url, quote=True)}" '
            'style="color:#2563eb;">View workflow run</a></p>'
        )

    html = f"""
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; max-width: 640px; margin: 0 auto; color: #1a1a1a; font-size: 14px; line-height: 1.45;">
      <h1 style="font-size: 18px; border-bottom: 2px solid #dc2626; padding-bottom: 8px;">
        SEO Morning Brief FAILED — {today}
      </h1>
      <p>The briefing did not send. Here's the actual error:</p>
      <pre style="background:#fef2f2; border: 1px solid #fecaca; padding: 12px; white-space: pre-wrap; font-size: 12px;">{safe_error}</pre>
      {link}
      <p style="font-size: 12px; color: #999; margin-top: 24px;">
        Repo: <code>seo-social-monitoring</code> · workflow: SEO Morning Brief
      </p>
    </div>
    """
    _send_email(subject=f"SEO Morning Brief FAILED — {today}", html=html)
