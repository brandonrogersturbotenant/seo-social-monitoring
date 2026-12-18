# SEO Social Monitoring

Automated daily SEO morning briefings. Crawls RSS feeds from top SEO sources (including Google Search Status for core updates), compares against a running knowledge brain, and emails actionable insights by 8 AM Mountain Time.

## How it works

```
6:00 AM MT (daily)  →  Fetch RSS feeds (last 24h; Google Status pinned)
                    →  Load brain, skip already-processed URLs
                    →  Claude summarizes + deduplicates against brain
                    →  Update brain snippets in place
                    →  Email briefing via Resend
```

## Setup

### 1. Add API keys as GitHub Secrets

Go to your repo → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**

| Secret | Value |
|--------|-------|
| `ANTHROPIC_API_KEY` | Your Claude API key (`sk-ant-...`) |
| `ANTHROPIC_WORKSPACE_ID` | Workspace ID (`wrkspc_...`) — required for non-workspace-scoped keys |
| `RESEND_API_KEY` | Your Resend API key (`re_...`) |
| `RESEND_FROM` | Sender email (see note below) |
| `EMAIL_TO` | `brandon.rogers@turbotenant.com` |

**About `ANTHROPIC_WORKSPACE_ID`:** In [Anthropic Console](https://console.anthropic.com) → Settings → Workspaces, open your workspace and copy the ID (starts with `wrkspc_`). Or create an API key that is scoped to a specific workspace so this secret is not needed.

**About `RESEND_FROM`:** For testing, use `onboarding@resend.dev` (Resend's sandbox sender). For production, verify a domain in [Resend](https://resend.com/domains) (e.g. `turbotenant.com`) and use something like `seo-brief@turbotenant.com`.

### 2. Test locally (optional)

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Copy and fill in your keys
cp .env.example .env
# Edit .env with your API keys

# Run manually
python -m src.main
```

### 3. Test via GitHub Actions

After adding secrets, go to **Actions** → **SEO Morning Brief** → **Run workflow** to trigger a manual test run.

### 4. Automatic schedule

Runs **every day** at **6:00 AM Mountain Time** (including weekends, so Google core updates aren't missed until Monday). Email typically arrives within a few minutes.

## Managing sources

Edit `config/sources.yaml` to add or remove RSS feeds, creators, or brands. Commit and push — the next run picks up changes automatically.

```yaml
rss_feeds:
  - name: New Source
    url: https://example.com/feed/
```

## Email + brain format

**Do this today** — up to 3 priorities at the top of the email (and in the subject line).

**Today's sections** (ACTION first, then FYI; 2px black border per topic):
- Topic Title — tagged **ACTION** (goes to brain) or **FYI** (email only)
  - Summary (1–2 sentences)
  - Why it matters (optional portfolio angle)
  - Action Items (1–3 high-level projects/audits/tests — no brand domains named)
  - Source (linked)

**Running Brain** (incremental — one evolving snippet per topic):
- **Topic Title** — one short bite-sized note (1–2 sentences)
- New info **rewrites that snippet in place** so it gets sharper over time, not longer
- Cool new features / awareness items stay in Today's section only — they are not added to the brain

**Google Search Status** (`status.search.google.com`) is pinned: core/spam/ranking updates always surface first with a quick rundown of what Google announced, and the subject line flags them.

If the run fails, you get a **failure alert email** with the actual error (not just GitHub's generic "all jobs failed" notice).

## Source diversity

High-volume publishers (Search Engine Roundtable, Search Engine Journal) can post many times/day. The pipeline still **round-robins across sources** (up to **15 articles per feed**, **100 total per run**) so quieter feeds get read when they publish, without truncating a busy news day down to a tiny sample.

## Brands in scope

turbotenant.com, tenantcloud.com, rentler.com, ziprent.com, ipropertymanagement.com, reihub.net

## Project structure

```
config/sources.yaml     ← your feed list and settings
data/brain.json         ← knowledge repository
brain/LEARNINGS.md      ← readable brain export
src/
  fetcher.py            ← RSS ingestion
  summarizer.py         ← Claude analysis
  brain.py              ← brain read/write/dedup
  emailer.py            ← Resend delivery
  main.py               ← pipeline orchestrator
.github/workflows/      ← daily cron schedule
```
