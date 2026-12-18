from __future__ import annotations

from datetime import date
from html import escape

import httpx

from src.config import get_env, load_sources


def _build_html(briefing: dict, brain: dict) -> str:
    config = load_sources()
    today = date.today().strftime("%A, %B %d, %Y")
    insights = briefing.get("todays_insights", [])
    priorities = [p for p in (briefing.get("priorities") or []) if p]
    topics = sorted(brain.get("topics", []), key=lambda t: (t.get("title") or "").lower())

    actions = [i for i in insights if i.get("brainworthy", True)]
    fyis = [i for i in insights if not i.get("brainworthy", True)]

    html = f"""
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; max-width: 680px; margin: 0 auto; color: #1a1a1a; font-size: 14px; line-height: 1.45;">
      <h1 style="font-size: 20px; border-bottom: 2px solid #2563eb; padding-bottom: 8px; margin-bottom: 8px;">
        SEO Morning Brief — {today}
      </h1>
    """

    if priorities:
        html += (
            '<div style="background:#f0f7ff; border-left: 4px solid #2563eb; '
            'padding: 12px 14px; margin: 0 0 20px;">'
            '<div style="font-size: 11px; font-weight: 700; letter-spacing: 0.04em; '
            'color: #2563eb; margin-bottom: 6px;">DO THIS TODAY</div>'
            "<ol style='margin: 0; padding-left: 18px;'>"
        )
        for item in priorities[:3]:
            html += f"<li style='margin: 2px 0;'>{escape(str(item))}</li>"
        html += "</ol></div>"

    if insights:
        html += (
            f'<p style="color:#666; margin: 0 0 16px;">'
            f"{len(actions)} action · {len(fyis)} fyi · {len(insights)} total</p>"
        )
    elif briefing.get("no_news_summary"):
        summary = escape(
            briefing.get(
                "no_news_summary",
                "Quiet news day — no significant SEO updates in your feeds.",
            )
        )
        html += f'<p style="color: #666; margin-top: 16px;">{summary}</p>'

    def _render_insight(item: dict, badge: str, badge_color: str) -> str:
        topic = escape(item.get("topic") or item.get("headline") or "Topic")
        summary = escape(item.get("summary") or item.get("detail") or "")
        brand_angle = escape(item.get("brand_angle") or "")
        source = escape(item.get("source", "Unknown"))
        url = escape(item.get("url", "#"), quote=True)
        action_items = item.get("action_items") or []
        if not action_items and item.get("detail"):
            action_items = [item["detail"]]

        if action_items:
            actions_html = "<ul style='margin: 4px 0 0; padding-left: 18px;'>"
            for action in action_items:
                actions_html += f"<li style='margin: 2px 0;'>{escape(action)}</li>"
            actions_html += "</ul>"
        else:
            actions_html = " <em>None — awareness only</em>"

        angle_html = ""
        if brand_angle:
            angle_html = (
                f'<li style="margin: 2px 0;"><strong>Why it matters:</strong> '
                f"{brand_angle}</li>"
            )

        return f"""
            <li style="border: 2px solid #000; padding: 12px 14px; margin: 0 0 12px;">
              <strong style="display: block; margin-bottom: 6px;">
                <span style="font-size: 10px; font-weight: 700; letter-spacing: 0.04em; color: {badge_color}; margin-right: 8px;">{badge}</span>
                {topic}
              </strong>
              <ul style="margin: 0; padding-left: 18px; list-style-type: disc;">
                <li style="margin: 2px 0;"><strong>Summary:</strong> {summary}</li>
                {angle_html}
                <li style="margin: 2px 0;">
                  <strong>Action Items:</strong>{actions_html}
                </li>
                <li style="margin: 2px 0;">
                  <strong>Source:</strong>
                  <a href="{url}" style="color: #2563eb;">{source}</a>
                </li>
              </ul>
            </li>
            """

    if actions:
        html += '<h2 style="font-size: 16px; color: #16a34a; margin: 8px 0 8px;">Action</h2>'
        html += '<ol style="padding-left: 22px; margin: 0;">'
        for item in actions:
            html += _render_insight(item, "ACTION", "#16a34a")
        html += "</ol>"

    if fyis:
        html += '<h2 style="font-size: 16px; color: #6b7280; margin: 20px 0 8px;">FYI</h2>'
        html += '<ol style="padding-left: 22px; margin: 0;">'
        for item in fyis:
            html += _render_insight(item, "FYI", "#6b7280")
        html += "</ol>"

    if topics:
        html += '<h2 style="font-size: 16px; color: #2563eb; margin-top: 28px; margin-bottom: 4px;">Running Brain</h2>'
        html += (
            '<p style="font-size: 13px; color: #666; margin-top: 0;">'
            f"Bite-sized playbook — {len(topics)} topics. "
            "Each snippet improves in place when new info arrives.</p>"
        )
        html += (
            '<div style="margin: 0; padding: 0;">'
        )
        for topic in topics:
            title = escape(topic.get("title") or topic.get("id") or "Topic")
            snippet = (topic.get("snippet") or "").strip()
            if not snippet:
                items = topic.get("action_items") or topic.get("bullets") or []
                snippet = (items[0] if items else "").strip()
            snippet_html = (
                escape(snippet)
                if snippet
                else '<span style="color:#888;">(empty)</span>'
            )
            html += (
                f'<div style="margin: 0 0 12px; padding-bottom: 10px; '
                f'border-bottom: 1px solid #eee;">'
                f'<strong style="display:block; margin-bottom: 2px;">{title}</strong>'
                f'<span style="color:#333; font-size: 13px; line-height: 1.4;">{snippet_html}</span>'
                f"</div>"
            )
        html += "</div>"

    brands = ", ".join(config["brands"])
    html += f"""
      <hr style="margin: 28px 0; border: none; border-top: 1px solid #e5e5e5;">
      <p style="font-size: 12px; color: #999;">
        Tracking {len(config["rss_feeds"])} RSS feeds · Brands: {escape(brands)}.
        <br>Manage sources in <code>config/sources.yaml</code> on GitHub.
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
        for k in ("topic", "summary", "source", "url")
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
    insights = briefing.get("todays_insights", [])
    priorities = [p for p in (briefing.get("priorities") or []) if p]
    actions = [i for i in insights if i.get("brainworthy", True)]
    google_updates = [i for i in insights if _is_google_update(i)]

    subject = f"SEO Morning Brief — {today}"
    if google_updates:
        topic = google_updates[0].get("topic") or "Google Update"
        subject = f"🚨 {topic} — {today}"
    elif priorities:
        subject += f" · {priorities[0]}"
    elif actions:
        subject += f" · {actions[0].get('topic', 'updates')}"
    elif insights:
        subject += f" ({len(insights)} topics)"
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
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; max-width: 680px; margin: 0 auto; color: #1a1a1a; font-size: 14px; line-height: 1.45;">
      <h1 style="font-size: 20px; border-bottom: 2px solid #dc2626; padding-bottom: 8px;">
        SEO Morning Brief FAILED — {today}
      </h1>
      <p>The weekday briefing did not send. Here's the actual error:</p>
      <pre style="background:#fef2f2; border: 1px solid #fecaca; padding: 12px; white-space: pre-wrap; font-size: 12px;">{safe_error}</pre>
      {link}
      <p style="font-size: 12px; color: #999; margin-top: 24px;">
        Repo: <code>seo-social-monitoring</code> · workflow: SEO Morning Brief
      </p>
    </div>
    """
    _send_email(subject=f"SEO Morning Brief FAILED — {today}", html=html)
