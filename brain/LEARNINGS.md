# SEO Brain — Running Learnings

Condensed action playbook. Revised each morning — bullets are updated in place, not appended forever.

## 2026 Google Ranking Factors

- Prioritize original content/data assets, content quality, and backlink acquisition over marginal technical fixes on already-healthy sites — these rank as top factors in expert surveys.

## Accessibility & SEO

- Run an accessibility audit (semantic HTML, alt text, heading structure, ARIA labels, keyboard navigation) on key page templates as a dual-purpose SEO/accessibility improvement.

## Affiliate/Partner Brand Bidding Leakage

- Build a recurring search test list to detect partners bidding on brand terms in paid ads.
- Capture ad evidence and match violations to specific partner/affiliate accounts.
- Run this audit periodically given affiliate/comparison-site prevalence in the PM software niche.

## AI Agent Resource Discovery (ARD)

- Use Lighthouse's ARD audit and similar vendor AI-discoverability audits as early diagnostics, not compliance signals — re-audit once the community ARD standard finalizes.
- Track NLWeb/ASK protocol, WebMCP, and WordPress's canonical MCP Adapter as complementary agentic-web discovery/commerce mechanisms; pilot the MCP Adapter on a WordPress property and assess whether checkout/lead-gen forms are agent-accessible.
- Review robots.txt and bot-detection logic for connector/cloud-browser-based personal AI agents that bypass traditional crawler user-agent patterns.
- Deprioritize llms.txt investment — a 300K-domain study found no measurable impact on AI visibility or citations.

## AI Agent SEO Tooling (MCP / Claude Code)

- Pilot MCP-based/agentic SEO tools (including Semrush MCP and general MCP-server setups) to unify rank, GSC, and AI-citation data queries into one plain-English interface, cutting manual export/spreadsheet joins.
- Split audit work into deterministic automated checks, a local LLM for explanation, and human judgment for final calls rather than full automation.
- Test low-stakes, high-volume tasks against local/on-device models to cut API costs before defaulting to frontier-model tooling.
- Pilot on one brand site before scaling across the portfolio, and evaluate against manual process time savings before broad adoption.

## AI Citations

- Reframe KPIs around appearing more often over time, not holding a permanent citation — citation volatility is normal and shifts with model/UI updates (e.g., AI Overviews external-link rates swinging between 15% and 70%).
- Audit top-ranking pages to check whether AI engines quote the brand or a competitor on the same query, and restructure with direct-answer openings and clearly scoped claims to win the citation.
- Identify the small 'citation core' of sites AI platforms repeatedly cite per topic and prioritize authority-building to break into that set.
- Build an evidence library (case studies, integration docs, outcome data, proof points) on decision pages so AI-driven visibility converts to trust, not just inclusion on a list.
- Mine support/call transcripts for recurring customer questions to find missing content, then measure post-publish whether those pages get cited.

## AI Content Parity / Shadow Web Risk

- Audit any content served specifically to AI crawlers/feeds (llms.txt, hidden data feeds, AI-only pages) for factual parity with the public-facing site.
- Avoid cloaking-adjacent practices where AI systems see different claims/data than human visitors — treat as a long-term trust and policy risk, not just a technical shortcut.

## AI Content Quality Control

- Mandate human editorial review gates for all AI-assisted content across blogs and help centers, extended to titles, alt text, and other metadata.
- Audit AI-assisted content for spam-pattern signals (thin, unoriginal, mass-produced pages) given expanding spam enforcement to UGC-adjacent platforms and tools.
- Document a formal fact-check sign-off step before publishing AI-assisted content, with visible sourcing and honest product-limitation statements.
- Pilot a structured content-refresh workflow (automated stale-page detection + LLM-drafted update + human approval) rather than ad hoc refreshes.
- Verify no author bios or bylines use fabricated/deceptive authorship information.

## AI Crawler Access

- Build a deliberate bot policy that classifies crawlers by purpose (training vs. retrieval vs. agent/on-demand fetch) rather than applying a single copy-pasted block list.
- Run a server log analysis to confirm which AI crawlers actually hit key templates and whether pages render correctly for them.
- Audit key templates for server-side rendering or static HTML fallbacks since ChatGPT, Claude, and Perplexity still largely fail to render JavaScript.
- Before or during any CDN migration, verify Googlebot isn't being throttled/blocked and origin servers can absorb crawl-rate spikes.
- Separate crawling-access decisions (robots.txt) from AI-training-use decisions — robots.txt only governs crawling, not downstream content use.

## AI Diagnostic Reliability

- Treat AI-generated SEO root-cause diagnoses as hypotheses requiring human verification against GSC/analytics, not conclusions.
- Maintain an internal triage checklist (crawling, tracking, algorithm, manual action, migration/site-quality issues) so teams don't over-rely on confident-sounding but unverified AI answers.

## AI Localization/Translation Quality

- Benchmark leading LLMs directly against human translators for any planned multilingual content expansion.
- Select translation workflow (model vs. human vs. hybrid) per content type based on task-specific performance rather than defaulting to human-only.

## AI Overviews

- Abandon rigid position (1-10) tracking on AIO/AI Mode-exposed queries — focus on outcomes (visits/conversions), not rank, especially with confirmed sustained CTR losses over multi-month windows.
- Re-audit commercial query AIOs regularly given AIO coverage now exceeding 80% of searches — prioritize reviews, pricing, and comparison page types.
- Treat AI Overviews external-link rates as volatile (recently swung from 70% back to 15%) — track trend over quarters, not single snapshots, before changing citation strategy.
- Monitor ads blending further into AI Overviews/AI Mode/Copilot on commercial queries and reassess citation strategy if that expands to rental/PM queries.
- Track AI Mode UI instability (new carousel 'Where to learn more' cards, multi-image upload, tab/model changes) as signals of continued SERP volatility, not durable feature bets.

## AI Paid Media Compliance & Attribution

- Audit default AI automation settings in Google/Meta/OpenAI ad accounts for compliance risk given fair housing/financial-services ad regulations relevant to rental and property management advertising.
- Confirm AI-generated content disclosure labeling is applied correctly on ads served into newly added regions (California, South Korea, Vietnam) alongside existing EU/India/New York requirements.
- Review AI-generated 'review summaries' now appearing directly in Google Search ads for accuracy against actual brand reviews; flag inaccuracies via support.
- Apply the IAB's evidence-based attribution framework (four-step test) before crediting AI-assistant-claimed conversions in Google Ads reporting.
- Avoid frequent budget/targeting changes that reset Smart Bidding's continuous background learning per updated Performance Max guidance.

## AI Search Attribution

- Pull 12-month GA4 LLM-referral traffic data per brand before allocating significant new budget to GEO/AEO tactics; integrate the new native GA4 AI Overviews/AI Mode report and Search Console API AI-performance fields to avoid manual exports.
- Update analytics referral rules to capture Gemini's UTM parameters and build fallback referrer-domain detection for ChatGPT traffic since OpenAI dropped UTM parameters.
- Avoid treating Direct-traffic increases as proof of AI-driven visibility; apply bot-filtering and server-log cross-checks before attributing any Direct lift to AI assistants.
- Stop relying on single-prompt AI visibility checks; require multi-run, multi-phrasing sampling before drawing citation-presence conclusions.
- Use real-world benchmarks (e.g., strong organic growth coexisting with fast-growing AI referral share) when framing AI's contribution in stakeholder reporting, rather than treating AI and organic as zero-sum.

## AI Search Strategy Diagnostics

- Run a layered diagnostic (crawlability/access, content accuracy, structured data, citation performance) before investing in AI-visibility content rewrites.
- Fix the weakest layer first — content rewrites won't help if AI systems can't reach the site or are citing wrong information.
- Benchmark maturity against a phased foundation-to-authority framework rather than defaulting to more content volume.

## AI Shopping Agent Readiness

- Audit plan/pricing/product pages for plain-text answers to common transactional questions (cancellation, billing, trial terms, fees) rather than relying solely on structured data.
- Benchmark brand pages against agent-readiness failure patterns and current best-practice guidance for AI shopping agent visibility.
- Monitor Google's expanding Universal Commerce Protocol direct-checkout rollout (now including YouTube Ads) and AI Mode sponsored-product blending tests for relevance to transactional rental/application flows.
- Prioritize owned-channel (direct site, app, email) booking/application paths as a hedge against Google-mediated transaction capture.

## AI Visibility Monitoring Tools

- Pilot an AI-visibility dashboard that cross-references AI citation presence against actual Google click performance, incorporating the new native GA4/Search Console API AI-performance data to validate vendor scores.
- Benchmark AI rank-tracking vendors on cost-per-prompt and methodology before renewal/expansion, and audit prompt-tracking lists for narrowness/bias using varied phrasing and real user query patterns.
- Use Bing Webmaster Tools' Topics Portfolio to find queries where competitors are cited but the brand isn't, and prioritize content fixes against that gap list.
- Benchmark brand mention frequency in ChatGPT and other LLMs against direct category competitors to gauge relative AI share of voice.
- Adopt inclusion/framing/endorsement qualitative measures alongside citation counts and rankings when reporting AI visibility to stakeholders.

## AI-Era Content Validation Workflow

- Identify decision gaps competitors/AI summaries haven't addressed and fill them with original, proprietary knowledge.
- Prove claims with evidence/data before publishing, especially on YMYL legal and investment guide content.
- Test writing precise, unambiguous 'technical manual' style passages on key guide/help pages to improve LLM parsing and citation accuracy.
- Structure flagship content as modular, self-contained answer blocks that remain accurate and credible when excerpted out of context.

## Audience Data Quality for AI Agents

- Audit first-party audience/segment data quality feeding any AI-driven personalization, targeting, or agent-facing tools.
- Treat audience/data hygiene as a prerequisite for AI visibility strategy, not just an ads/marketing concern.

## Behavioral Data Analysis

- Adopt a tiered behavioral diagnostic approach — basic GSC data, mid-tier tools (heatmaps, scroll depth, session replay), and advanced engagement metrics — to diagnose drop-off points across the full search journey.
- Layer behavioral diagnostics onto existing GSC/analytics audits rather than relying on click/impression data alone to explain performance issues.

## Canonical Tag Hygiene

- Run periodic canonical tag audits across all brand domains, especially syndicated content, partner integrations, and shared templates.
- Review redirect implementations against Google's clarified guidance on how server-side redirects carry ranking signals and canonical consolidation.
- For any statically-generated site or section, confirm canonicals, sitemaps, redirects, and 404 handling are manually implemented since CMS plugin automation won't apply.

## Content Distribution System

- Assign a named distribution owner to every major content asset at publish time.
- Build a repeatable 90-day post-publish checklist (outreach, syndication, internal linking, PR) aimed at earning backlinks and AI citations.
- Review underperforming older content against this checklist to re-ignite distribution rather than only focusing on new launches.
- Extend outreach/monitoring to Reddit (including using Reddit Reviews-style signals to find recurring complaints/comparisons) given its growing role as a PR, community, and AI-citation source; evaluate standing up a branded subreddit as part of this strategy.

## Content Strategy — Listicles & Comparisons

- Audit existing comparison/listicle content for genuine reader utility (clear criteria, honest tradeoffs, real recommendations) rather than keyword-driven structure alone.
- Prioritize trust-building elements (methodology transparency, first-hand testing notes, evidence of real integrations/outcomes) on comparison pages targeted at commercial/buyer-intent queries.

## Content Strategy — Pillar Pages

- Audit top content hubs against pillar-page best practices (comprehensive hub page + internally linked cluster/spoke pages).
- Identify high-value topic areas lacking a clear pillar page and prioritize build-out to strengthen topical authority.

## Core Web Vitals — Soft Navigation

- Identify SPA/dashboard-style sections on brand sites that use client-side route changes without full page loads.
- Monitor CrUX experimental soft navigation metrics for these sections ahead of expected Search Console integration.

## Custom 404 Pages & Error Code Strategy

- Audit brand 404 pages for helpful navigation, search functionality, and links to popular/related content rather than default server-generated pages.
- Use 410 responses (not 404) for URLs you deliberately want crawled less frequently going forward; both codes de-index the same way, but 410 signals permanence.
- Treat 404 page UX as a conversion/retention lever, not an SEO ranking concern, since Google confirms 404s aren't a ranking threat.
- Review the updated Search Central troubleshooting/sitemaps docs for current guidance on when a 404 actually warrants a fix vs. being left alone.

## Enterprise SEO Process Silos

- Audit cross-team ownership gaps for technical SEO changes spanning multiple brand sites/subdomains to catch silo-driven inconsistencies.
- Standardize implementation checklists (schema, redirects, metadata) across brand properties so fixes on one site don't get missed on others.
- Build a scale-safe rollout process (templated changes, staged QA) before pushing SEO fixes across large or multi-brand site portfolios.

## Feed / Rendered Listing Data Integrity

- Audit live listing/product SERP presentation (prices, sale badges, images) against current source feed data to catch Google's cached/derived data mismatches.
- Set a recurring spot-check process for high-value listing pages comparing rendered search results to the actual feed.
- Throttle high-churn feed fields (price, availability) to avoid more-than-daily changes now that Merchant Center may disapprove products on mismatch detection.
- Remove any date strings from Merchant Center promotion titles' redemption section to avoid disapproval under updated editorial requirements.
- Build contingency into feed-dependent workflows given recurring Merchant Center/Merchant API/Feeds outages and policy churn.

## Google Algorithm Update

- Check GSC Performance and Manual Actions reports across all brand properties given confirmed significant pre-core-update volatility following the completed December 2026 spam update (Dec 8-9); watch for official confirmation of the pre-announced December 2026 core update.
- Discount third-party rank-tracker volatility readings during update windows; validate movement with first-party GSC data.
- Audit syndicated, partner, affiliate, and UGC content for compliance as Google's spam-enforcement scope expands to new UGC-adjacent platforms/tools.
- Confirm whether any brand property has a site reputation abuse manual action and check GSC notices for region-specific (EEA) impact changes.
- Reference Google's new consolidated Search Ranking Hub documentation and updated Quality Raters Guidelines (multipart query changes) when auditing ranking factors or briefing stakeholders.

## Google Indexing API

- Re-review Google's recently updated Indexing API documentation (approval process, sitemap guidance, and quota details) before planning any dependent listing-freshness workflows.
- Do not build listing-freshness strategy dependent on timely or predictable Indexing API behavior given documentation churn and historical approval delays.

## Google Search Profile Badges

- Keep Search Profile badge widgets live on named-author pages for mobile, since the Follow button was removed from desktop results but remains on mobile.
- Add LinkedIn as a connected profile link now that Google Search Profiles has been spotted supporting it alongside YouTube, TikTok, Instagram, X, Facebook, and website.
- Delay heavier investment in desktop-specific Search Profile UX until the feature stabilizes.
- Pair with the lowered 10K-follower eligibility threshold to capture follow-based visibility as traffic patterns shift.

## GSC Reporting

- Integrate the new Search Console API AI-performance data (back to May 18) and GA4's new AI Overviews/AI Mode report into dashboards, replacing manual UI exports and dedup'ing against standard click totals.
- Update automated Search Analytics API pulls/dashboards to use the branded-query, web multimodal, and multi-country/device filters.
- Audit any sudden click spikes for bot-traffic signatures before reporting them as organic performance gains; build a standard filtering method into monthly reporting.
- Treat 'Crawled/Discovered — Currently Not Indexed' status as a quality signal and prioritize content improvements over technical resubmission.
- Don't treat the Links report as a complete inventory — it's a sampled view; supplement with third-party backlink tools for toxic-link audits.

## Helpful Content Guidelines — Main Content & Fake Authors

- Audit key templates against Google's clarified Main Content definition to ensure substantive, original content (not boilerplate/ads/nav) is the clear primary focus.
- Verify all published author bios/profiles are real, accurate, and not fabricated or templated placeholders.
- Tie this audit into existing E-E-A-T and author schema initiatives given increased scrutiny and expanded spam enforcement.

## Hreflang & International Pages

- Audit international/market pages for unique local value (pricing, legal terms, regional specifics) rather than relying on hreflang tagging to carry ranking signal.
- Check GSC indexing status of hreflang-alternate URLs since Google may leave referenced market pages unindexed.
- Prioritize localized differentiation on market pages likely to surface in AI Mode/AI Overviews answers.

## Image Formats / JPEG XL

- Avoid switching primary listing/blog/hero images to JPEG XL — Google reconfirmed Images and Discover previews still don't support the format.
- Audit any already-adopted JPEG XL images for broken previews in Google Images/Discover and fall back to supported formats (JPEG, WebP, AVIF) where needed.

## Large Site Indexing / Aggregator Pages

- If any brand property functions as a large listing/directory/aggregator site, audit the ratio of crawled-to-indexed pages rather than assuming crawl volume signals health.
- Consolidate, de-duplicate, or add unique value to thin aggregator-style pages to improve indexation rates.
- Segment large-site page types by revenue contribution (not just traffic) to prioritize which thin pages to fix, merge, or cut.
- Confirm homepage and key hub pages carry sufficiently unique, substantive content to avoid aggregator-style indexing suppression.

## Local SEO / GBP

- Use GBP post view counts (Search + Maps, 18-month lookback) to benchmark and optimize post content types, and increase posting cadence given Google Posts' higher placement in the local knowledge panel.
- Review all GBP post and listing content against the updated advertising/solicitation prohibited-content policy to avoid suspension risk.
- Audit GBP listings for auto-added and manually-addable Facebook Messenger links, ensure they route to active, monitored pages, and confirm expanded Google Maps messaging (iOS/Android) is also actively monitored.
- Review access to and quality of auto-replies in the expanding GBP AI-powered messaging feature before enabling broadly, and claim/verify ChatGPT Business Hub profiles to report both platforms side by side.
- Spot-check local pack listings for the current 'No reviews' display bug and report affected listings to Google rather than altering review strategy.

## Local Service Ads Lead Reporting

- Review updated LSA 'how leads work' documentation against current billing/dispute practices for any brand running Local Service Ads.
- Re-train local ops/support staff on what now qualifies as a billable phone lead and how lead-quality credits are handled.
- Update LSA creative/profile checklists now that Featured Professionals badges are being removed and headshots are optional with no serving impact.
- Audit campaign reporting for ad-unit misattribution given advertiser confusion distinguishing Local Service Ads from other local ad formats.

## Multimodal Image SEO

- Audit key listing/blog images for crawlability, descriptive alt text, structured data, and accessible file formats.
- Spot-check Google Images/multimodal visibility via GSC for image-heavy page templates and fix technical blockers limiting inclusion.

## PDF SEO / AEO

- Audit brand PDFs for text-based (not scanned-image) content to ensure crawlability and indexing.
- Verify links and images inside key PDFs are being processed/indexed correctly via URL inspection.
- Consider republishing high-value PDF guides as HTML pages to improve AI Mode/AEO citation potential and ranking flexibility.

## Platform Visibility Reporting Expansion

- Evaluate whether brand presence on social discovery platforms (including Reddit) should be tracked alongside traditional organic visibility metrics.
- Review Search Console's platform property options as they expand to include non-website properties.

## Product Page Copy for AI Agents

- Audit pricing/feature pages to ensure differentiator messaging exists in prose, not just schema/feed data, so AI shopping agents don't default to generic summaries.
- Verify policy/FAQ content (cancellation, billing, trial terms) is plainly readable in page text, since real-world agent testing shows agents fail transactional questions even on 'agent-ready' stores.

## Publisher Organic Traffic Decline

- Prioritize investment in direct channels (email, app, community) to hedge against accelerating YoY organic search/Discover referral decline, and against Google's push to monetize AI Mode with more in-answer ads rather than restoring click volume.
- Benchmark visibility trend against vertical-wide SaaS/publisher decline using multi-year, multi-market data; a 2-year site-level study found 45% of sites losing search visits still grew total traffic, so distinguish search-channel decline from overall business health before messaging stakeholders.
- Track revenue-per-visit alongside traffic metrics, per case studies showing traffic collapse can coincide with revenue growth when other channels and conversion quality improve.
- Review content cadence and freshness mix against Discover's freshness-algorithm factors and prepare for further Discover volatility.
- Monitor emerging AI publisher-licensing collectives (e.g., ILC/Yahoo Scout) as a potential supplemental monetization path for content used in AI answers.

## Rank Tracking Reliability

- Cross-check any third-party rank-tracking tool output against GSC Performance data given ongoing scraper-blocking, goto-link throttling, and reported result poisoning/fake data aimed at rank-tracking bots.
- Request vendor documentation on how they detect and handle suspect/flagged results, how goto-link throttling may affect their data collection, and what's surfaced to customers during a flag.
- Build contingency/redundancy into visibility reporting workflows rather than relying on a single rank-tracking vendor.
- Shift core reporting toward brand visibility, AI citations, and revenue metrics given confirmed rank-tracking outages exposed single-metric reporting risk.

## Reddit Brand Communities

- Evaluate standing up a branded subreddit focused on useful, recurring answers (rental/property management Q&A) rather than promotional content.
- Use Reddit's product/complaint summary tools to identify recurring issues and competitor comparisons, verifying against source comments before acting.
- Coordinate any subreddit strategy with existing Reddit monitoring/outreach workflows under the content distribution program.

## Referral/Link Spam Audits

- Audit backlink profiles for toxic referring domains across all brand properties on a recurring basis, not just at migration/recovery time, using third-party tools since GSC's Links report is sampled and incomplete.
- Cross-check GA4 referral traffic for spam/ghost referrer domains and filter them from reporting to avoid skewed channel analysis.

## Schema — AI Visibility Mistakes

- Audit schema across key templates for completeness and content-match accuracy (not just validator pass/fail), since mismatches actively hurt AI visibility.
- Prioritize fixing missing/outdated/mismatched structured data on pages targeted for AEO/AI citation.

## Schema — Review Snippets

- Check whether any health/safety-adjacent brand content falls into categories where Google may be suppressing review rich snippets despite valid markup.
- Avoid over-investing in review schema for affected content verticals until Google clarifies scope of the change.

## Schema — Video Structured Data

- Add creator/author properties to VideoObject schema on any video content to strengthen E-E-A-T signals.
- Coordinate with Search Profile badge rollout for named authors/creators across video and article content.
- Review emerging AI-search-specific video optimization guidance for applicability to schema and on-page video content strategy.

## Static Site SEO Gaps

- Audit any static-site-generator-based brand property or microsite for manually-required canonicals, sitemaps, redirects, metadata, schema, and 404 handling that CMS plugins normally automate.
- Weigh Astro-style islands architecture for any new lightweight/microsite builds where CWV performance is a priority.

## Technical SEO Process

- Review internal technical SEO audit workflows for prioritization and follow-through gaps, not just checklist/tooling coverage.
- Assign clear ownership and remediation SLAs for recurring audit findings across brand sites, and audit for silo/scale failure patterns common in multi-brand/enterprise setups.
- Apply scientific-method discipline (clear hypothesis, control group, adequate sample size, confounder checks) when designing and interpreting SEO experiments.

## UGC Fresh Data Program

- Google is accepting applications for its UGC data pipeline (separate from crawling) for forums/social platforms — review eligibility criteria and apply if any brand forum, reviews, or community section qualifies.
- Audit UGC sections for freshness, structure, and update cadence to strengthen eligibility for this or similar data-sharing arrangements.

## URL Syntax Handling

- Standardize on one form (raw vs. percent-encoded) for bracket characters in URLs across links, canonical tags, and sitemaps, since Google crawls the two forms as separate URLs.
- Audit any brand URLs containing square brackets (e.g., faceted/filter parameters) for indexing anomalies and duplicate-URL issues stemming from mixed encoding.
- Avoid introducing square brackets into new URL structures until consistent handling is verified.

## WordPress Platform Maintenance

- Apply WordPress 7.1.4 immediately across all WordPress-based brand properties and verify the updater functions correctly post-patch.
- Add plugin-update supply-chain verification (changelog review, vendor/ownership checks, delayed rollout window) to the patching process, not just blind auto-update.
- Audit for and remove/patch UpdraftPlus immediately given an active backdoor-attack breach affecting 3M+ installs.
- Confirm all WordPress-based brand properties and hosts have applied the PHP Core security patch and are on the latest patched core version, including Jetpack's recent accessibility/security update.
- Ensure any planned maintenance downtime serves a true 503 (configured outside PHP, e.g., at web server/CDN level) with robots.txt still reachable, to avoid Google dropping URLs after prolonged server errors.
