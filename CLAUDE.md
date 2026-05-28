# Project Context — World Cup 2026 Sports Website

---

## 🧭 Project posture (settled 2026-05-25)

Read this before assuming the site needs commercial-grade compliance, infrastructure, or scope. Decisions that future sessions inherit:

- **The WC site is a personal editorial blog.** Operated by Chloe individually. No LLC pre-tournament. No transactions, no accounts, no e-commerce. The whole project is a test/proving ground for the larger Detroit Sports mission. See `memory/wc2026_personal_blog_posture.md`.
- **LLC formation deferred** until post-tournament when DS resumes. The DS LegalZoom checklist still applies; just not this calendar window.
- **Compliance is lean.** Only two legal documents exist: `legal/privacy.html` + `legal/cookies.html`. Terms of Use and DMCA designated-agent paperwork were **intentionally NOT drafted** — no commerce + sole author + no UGC = no need. Footer disclaimer covers trademark posture. See `memory/wc2026_legal_docs_lean.md`.
- **Ad revenue is multi-network and opportunistic.** Apply to **Ezoic + AdSense in parallel** the moment the domain is live. Ezoic typically approves in 24-48 hr and often outperforms AdSense at low traffic; AdSense is the slower-but-more-durable long-term play. If neither approves by June 11, launch without ads and add as approved. See `memory/wc2026_ad_strategy_multi_network.md`.
- **Domain is not a launch-blocking critical path.** Without "must have AdSense at launch" pressure, domain purchase can wait until ~June 5-9 (~48 hr DNS propagation buffer). Pre-purchase work continues in parallel.
- **Contact email convention: `admin@<domain>`** (e.g., `admin@copa26.news`). Single inbox handles data rights, privacy, copyright, security. See `memory/site_email_convention.md`.
- **Scope discipline matters.** Twitter/social/chat feature deferred indefinitely; site-wide language translation rejected (machine quality bar + workload-multiplier). Personal blog stays small. See `memory/wc2026_twitter_chat_deferred.md`.

---

## 🚀 Quick Start

**Read this file first.** This is the entry point for every session on this project.


**Current stable baseline: v7.1.1 — BUILT, pending push (May 28, 2026).** PATCH bump on v7.1. Font self-host, infra/perf only — zero visible change. Replaces the Google Fonts dependency (the css2 <link> + the fonts.googleapis/gstatic preconnects) with a self-hosted assets/fonts/fonts.css across all 130 live surfaces (main + index + 48 team pages + 16 stadium pages + 1 live article + 60 library articles + 2 legal pages). The 13 woff2 binaries (variable Source Serif 4 + Inter, all weights/subsets) + the generated fonts.css were fetched on Chloe's Mac via scripts/fetch_self_host_fonts.sh (the sandbox is egress-blocked from gstatic); the swap was applied via scripts/patch_self_host_fonts.py --main world_cup_v7.1.1.html (frozen-baseline-safe, idempotent, per-subdir relative paths so file:// review and the served domain both resolve). Drops a render-blocking third-party request → faster LCP, and removes the Google CDN dependency. Validation: 130/130 surfaces swapped (idempotent re-run 0), 8/8 inline scripts parse, no live googleapis/gstatic/preconnect tags remain, index.html mirrors with noindex stripped, robots.txt extended with the v7.1.1 Disallow line. world_cup_v7.1.1.html is the new frozen baseline; v7.1 preserved on disk as the prior frozen baseline.

**Previous stable baseline: v7.1 LIVE on GitHub, tagged `v7.1` (May 28, 2026).** MINOR bump on v7.0.1. Sprint 20 quick-wins bundle, three reader-facing changes. (1) Squad stat-column polish on all 29 populated team pages: the G/A/Y/R columns doubled from width:2.6rem to 5.2rem and a dashed divider added before the G column (header + every body row) to match the existing dashed split before Y, so the stat block reads as a symmetric [G A | Y R] group. Pure CSS, applied in place via scripts/patch_squad_stat_columns.py + scripts/patch_squad_g_divider.py (both idempotent, dry-run-able; 19 preliminary pages skipped). (2) Teams-landing blurb removal: the one-line team subtext ("Golden generation, one last shot.", "Reigning champions. Messi's farewell.", etc.) dropped from the alphabetical Teams cards in renderTeamsByGroup_v11, consistent with the v6.5.8 scrub; TEAM_BLURBS dict left defined-but-unused (mirrors the v6.5.9 GROUP_BLURBS treatment). (3) Tournament Stats nav shell (pulled forward from Sprint 10): new top-level "Stats" surface between Stadiums and the hidden Articles route — nav-link, <section id="view-stats"> with hero + rails + billboard, renderStats() "Leaderboards open at kickoff" empty-state, routeFromHash + navigateTo hook + setActiveNav label + page-stats SEARCH_INDEX entry; aggregation logic stays in Sprint 10. The hero countdown is intentionally left byte-identical to v7.0.1 (pre-tournament hype countdown); the live model — scorebug cycles today's matches, rolls to next day's schedule ~6am ET, no countdown — is deferred to the scorebug extension (Sprint 9) per the wc2026-live-hero-model memory. An earlier v7.1 build of a separate countdown→Today's-Matches card was rejected and fully reverted. Validation: 8/8 inline scripts parse via node --check; brace pairs 157/92/38/248/72/13/0/6 (block 2 +3 from the page-stats search entry; block 4 +1 from renderStats); hero block byte-identical to v7.0.1; index.html mirrors with noindex stripped; robots.txt extended with the v7.1 Disallow line. world_cup_v7.1.html is the new frozen baseline; v7.0.1 preserved on disk as the prior frozen baseline.

> Earlier stable baselines (v6.7.3 → v1.0): see [`docs/archive/VERSION_HISTORY.md`](docs/archive/VERSION_HISTORY.md). Per the 2026-05-28 archive rule (R1), only the current stable + immediately-prior stable live in this file.

**Next focus (post-v7.1, May 28, 2026):** Sprint 8 roster fills continue as federation finals announce (29/48 done, 19 pending). Sprint 20 pre-domain prep bundle is mostly landed — v7.0.1 shipped the sed script / footer wiring / cookie banner / analytics stubs / sandbox infra / June 9 reminder; v7.1 shipped the Squad column polish + Stats nav shell + Teams-landing blurb removal. Sprint 20 is essentially complete — v7.1.1 shipped the **font self-host** (woff2 fetched on Chloe's Mac, swapped across 130 surfaces); the **pages-staging branch** + deploy-staging workflow are in place (staging served from a separate World-Cup-2026-staging repo). The **scorebug extension** (+ the live-hero model: scorebug cycles today's matches, rolls to next day ~6am ET, no countdown — see the wc2026-live-hero-model memory) is isolated as its own next version given its risk history. Sprint 18 has one time-locked task (June 9 FIFA rankings refresh). Sprint 18 has one time-locked task (June 9 FIFA rankings refresh). Domain cutover (Sprints 5/7/6) is sequenced post-purchase; total post-domain work compresses to ~4.5h with ~45m critical path. Sprint 11 (backend leaderboard) and Sprint 12 (dark mode) **dropped**. Sprint 13 (mobile rebuild) **descoped** to a 2h tactical pass. Full status: the `wc-2026-sprint-board` Cowork artifact.

---

## What This Project Is

A lightweight, fast-moving sports website covering the **2026 FIFA World Cup** (48 teams in 12 groups → 32-team knockout). Built as a proof-of-concept for testing content velocity, tournament-specific UI architecture (groups, brackets), and live sports coverage at scale.

**Owner:** Chloe (`chlorob99@icloud.com`)
**GitHub repo:** `qzxyrdvhzt-arch/World-Cup-2026` — **Private** (per repo-default-private rule)
**Release history:** See [`docs/archive/VERSION_HISTORY.md`](docs/archive/VERSION_HISTORY.md) for the full per-version changelog and timeline.

**Active priority callout (added May 22, 2026):**
> When a new session starts and Chloe doesn't immediately specify which project to work on, **default to World Cup 2026, not Detroit Sports Website.** WC has a hard external deadline (tournament kickoff June 11). Detroit Sports is on a slower cadence and can be paused. This applies until the WC tournament ends in July 2026.

**Relationship to Detroit Sports Website:**
- This is a **testing ground** for tournament architecture, bracket UI, and content velocity
- Patterns learned here (group tables, knockout brackets) will port back to DS v12+
- Completely separate codebase; independent GitHub repo
- Not a competitor — a sandbox for learning
- The full v10.5 Detroit Sports design system was restored into world_cup_v1.html in v1.1 (the fork had silently dropped the `:root` token block) — both projects share the same editorial CSS foundation now

**Quick-access version artifacts (Cowork sidebar):**
- `detroit-sports-versions` — all 15 DS versions, current = v10.5
- `world-cup-2026-versions` — Cowork sidebar artifact in the **minimal format** (single copyable card showing the current stable URL — see [[artifact-format-current-version-only]]). Current = **v6.2.1 LIVE on GitHub, tagged `v6.2.1`** (Sprint 1 PATCH — search bar fixes). `world_cup_v6.2.html` is the frozen baseline; `index.html` is the indexable canonical mirror. **v0 launches with zero live articles; all 61 parked at `/library/articles/`; promotion model documented in v6.2 file header.** Next: Sprint 1 (Search bar test + Mobile QA + Lighthouse), or queued group-A promotion (`v6.2.1 = editorial + Group A live`) whenever Chloe is ready to ship the first piece.


---

## Project Scope (v1 Barebones)

### ✅ In Scope — v1 Launch
1. **News/Article architecture** — recaps, previews, group analysis, knockout analysis
2. **Live scores + scorebug** (static for v1, manual updates or ESPN integration in v1.1)
3. **Team pages** — 32 teams with rosters, group info
4. **Group Stage tab** — standings table (W-L-D-GD-Pts), fixtures, group assignments
5. **Bracket tab** — visual bracket UI (March Madness ESPN/Yahoo style), pick winners, leaderboard

### ⏳ Deferred to v1.1+
- ESPN API integration (live scores during tournament)
- Prediction game scoring engine
- User accounts + bracket leaderboard persistence
- Ad slots + monetization
- Advanced analytics


---

## File Map

```
World Cup 2026/
├── CLAUDE.md                    ← THIS FILE
├── SESSION_SUMMARY.md           ← Session tracking (auto-updated)
├── SPRINT_PLAN.md               ← Sprint breakdown (tasks, timeline, risks)
│
├── world_cup_v1.html            ← v1.0 / v1.1 / v2.0 (tagged on GitHub through v2.0). Frozen at v2.0 — do not edit further.
├── world_cup_v2.1.html          ← v2.1 (globe-print ball + new tagline). Frozen — historical baseline.
├── world_cup_v2.2.html          ← v2.2 (footer trademark removed + Tournament Reading AdSense slot). Frozen — historical baseline.
├── world_cup_v3.0.html          ← v3.0 (Teams landing rebuilt + 48 team profile pages added). Frozen — historical baseline.
├── world_cup_v3.1.html          ← v3.1 (ESPN integration: ticker + scorebug read live data from data/scores.json). Frozen — historical baseline.
├── world_cup_v3.2.html          ← v3.2 (ESPN-sourced kickoff times). Frozen — historical baseline.
├── world_cup_v3.3.html          ← v3.3 (Editorial content push: featured article + Group A; static homepage cards replaced with JS-rendered real-article grid). Frozen.
├── world_cup_v3.3.1.html … v3.3.11.html  ← v3.3.1–v3.3.11 (group-by-group editorial run, Groups B → L). Frozen baselines.
├── world_cup_v3.4.html          ← v3.4 (Pre-launch polish phase 1: festive paired-group Teams layout + side-rail AdSense + 8-card Latest Coverage cap). Frozen.
├── world_cup_v4.0.html          ← v4.0 (SEO foundation: canonical/OG/Twitter/sitemap/robots/favicon/noindex). Frozen.
├── world_cup_v4.1.html          ← v4.1 (Refreshed brand mark: circular red-and-gold badge with trophy on gold soccer-ball pedestal; patched into all 110 live pages + favicon). Frozen.
├── world_cup_v4.2.html          ← v4.2 (Brand rename: "World Cup 2026" → "Copa 2026" sitewide; base URL placeholder → copa2026.news). Frozen.
├── world_cup_v4.3.html          ← v4.3 (Bracket section hidden pre-launch: removed from nav, hero CTA, meta titles, search index, sidebar tool card, and team/article footer breadcrumbs. view-bracket section + renderer + state + router all preserved — URL still resolves). Frozen.
├── world_cup_v4.4.html          ← v4.4 (Gold outlining on homepage Twelve Groups cards: 2px gold border + warm-tinted shadow on default, gold-dark border + stronger warm shadow on hover. Border-radius 4px → 6px. Internal layout untouched). Frozen — full-border variant kept for reference; superseded by v4.4.1 (Chloe found the full border too heavy).
├── world_cup_v4.4.1.html        ← v4.4.1 (Reworked v4.4 gold pop: dropped the 2px gold border, restored 1px grey rule, put the gold into a top-anchored box-shadow — soft gold halo cast upward from the top of each card + neutral drop-shadow below). Frozen — kept as a reference baseline; superseded same-session by v4.4.2.
├── world_cup_v4.4.2.html        ← v4.4.2 (Homepage Twelve Groups cards use the v3.4 festive Teams-card pattern with gold top stripe). Frozen.
├── world_cup_v4.4.3.html        ← v4.4.3 (Same festive pattern extended to the matchday fixture cards in the Group Stage tab: .wc-fixture now has the warm-cream gradient + 1px grey rule + 4px gold top stripe + 6px radius + soft shadow + 3px hover lift. Internal dashed stadium separator preserved). Frozen.
├── world_cup_v4.5.html          ← v4.5 (Three formatting tweaks: masthead tagline curly quotes removed, Teams-landing heading "Group X" with letter at end in brand red, Group Stage tab strip in festive gold-top-stripe pattern). Frozen.
├── world_cup_v4.5.1.html        ← v4.5.1 (First per-pair color exploration on Teams-landing group headers: AB ink, CD red, EF gold, GH ink+red letter, IJ ink+gold letter, KL red+gold letter; underline matches dominant pair color). Frozen — design exploration.
├── world_cup_v4.5.2.html        ← v4.5.2 (Second per-pair exploration: AB all gold, CD all red, EF ink+gold underline, then GH/IJ/KL all ink with the "View standings" link alternating red/ink within each pair). Frozen — design exploration.
├── world_cup_v4.5.3.html        ← v4.5.3 (Four-option compare: AB=all gold, CD=ink+gold underline, EF=ink heading + gold "View standings" + gold underline, GH/IJ/KL=all ink. Used to pick the final treatment). Frozen — design exploration.
├── world_cup_v4.5.4.html        ← v4.5.4 (LOCKED Teams-landing group-header treatment: ink heading + ink letter + ink "View standings" link + 2px gold underline rule). Frozen — superseded by v5.0.
├── world_cup_v5.0.html          ← v5.0 (NEW Schedule tab: chronological calendar of all 104 matches with by-team / by-group / by-stage filters). Frozen — superseded by v5.0.1.
├── world_cup_v5.0.1.html        ← v5.0.1 (Schedule-tab filter refinement: Stage chips removed, warm cream/gold editorial filter-card). Frozen — superseded by v5.0.2.
├── world_cup_v5.0.2.html        ← v5.0.2 (Schedule filter card repaletted to seafoam/teal + side-rail skyscrapers). Frozen — superseded by v5.0.3.
├── world_cup_v5.0.3.html        ← v5.0.3 (Data correction: 72 group fixtures rewritten with correct dates + matchups; ticker + featured-lede date references corrected). Frozen — superseded by v5.0.4.
├── world_cup_v5.0.4.html        ← v5.0.4 (Venue path pivot — `__wcEnrichFixtures` now overwrites .wc-fixture .stadium text with ESPN-sourced venue · city whenever scores.json has a match; static team-home fiction remained as the pre-launch fallback. 48 team profile pages corrected with FOX-sourced venues. Hash-aware router added — index.html#view-teams now opens Teams landing). Frozen — superseded by v5.0.5.
├── world_cup_v5.0.5.html        ← v5.0.5 (Static fallback venues now match reality — `tournamentData` fixture stadiums + KNOCKOUT_FIXTURES stadiums all updated to real FOX-sourced 2026 host-city venues. Groups + Schedule tabs render correct venues on first paint, even before ESPN scores.json populates. ESPN-driven overwrite still wins at runtime via `__wcEnrichFixtures`). Frozen — superseded by v5.1.
├── world_cup_v5.1.html          ← v5.1 (Batch A pre-launch polish). Frozen baseline.
├── world_cup_v5.2.html          ← v5.2 (Batch B visual + live-data polish). Frozen baseline.
├── world_cup_v5.2.1.html        ← v5.2.1 (Batch E stale-data remediation: removed .strip-right div + static "22 days to kickoff" span + 6 Arrowhead → GEHA Field renames + R32 verification finding documented in code comment). Frozen baseline.
├── world_cup_v6.0.html          ← v6.0 (Batch D Stadiums tab v0 — MAJOR bump. New nav surface; 16-venue country-grouped landing + 16 /stadiums/{slug}.html detail pages. NO-PHOTOS variant: flag-anchored card head, solid-ink gradient hero on detail pages. Photo fields preserved in VENUES data for future re-enable. renderStadiums + buildStadiumSearchEntries + page-stadiums SEARCH_INDEX entry). Frozen baseline.
├── world_cup_v6.0.1.html        ← v6.0.1 (Batch D PATCH — Final-pill fix + sections centered). Frozen baseline.
├── world_cup_v6.0.2.html        ← v6.0.2 (Batch D PATCH — event-naming convention enforced; hash router includes 'stadiums'; FIFA short name dropped; About left-anchored at 95ch; matchup dead-center). Frozen baseline.
├── world_cup_v6.0.3.html        ← v6.0.3 (Batch D PATCH — About body drops max-width: 95ch). Frozen baseline.
├── world_cup_v6.0.4.html        ← v6.0.4 (Batch E R32 bracket structure rewrite — KNOCKOUT_FIXTURES + R32_MATCHUPS rewritten to FIFA spec; slot labels swap A1/B2/3A → 1A/2B/3ABCDF; match IDs renumbered M73–M104; Bracket view legend; 16 stadium detail pages regenerated; predictions-leak grep clean). Frozen baseline.
├── world_cup_v6.1.html          ← v6.1 (MINOR bump on v6.0.4 — Stadiums tab content cleanup + AdSense framework. Five flagged sentences removed; em-dash sweep across detail pages + main stadium copy; group-letter pills replace generic "Group Stage"; Maradona "La Mano de Dios" added to Banorte; "(Estadio Azteca)" parenthetical added sitewide; Geha/Lumen Guinness reconciliation; KC line softened; AdSense skyscrapers × 2 per rail + bottom billboard added to all 16 detail pages). Frozen baseline.
├── world_cup_v6.1.1.html        ← v6.1.1 (Batch v6.1 PATCH — billboard moved INSIDE body column to close empty gap; Banorte gets "(2,200 meters)" next to "7,200 feet"). Frozen baseline.
├── world_cup_v6.1.2.html        ← v6.1.2 (Batch v6.1 PATCH — first attempt at rail-aligning the billboard via flex `margin-top: auto`; didn't take effect in practice per screenshot — superseded same-session by v6.1.3). Frozen baseline.
├── world_cup_v6.1.3.html        ← v6.1.3 (Batch v6.1 PATCH — explicit CSS Grid placement so billboard's bottom hard-aligns with the bottom of the skyscraper stack; markup moves billboard OUT of <main> and into row 2 of the page-shell grid). Frozen baseline.
├── world_cup_v6.2.html          ← v6.2 (Sprint 15 Editorial Library Cutover — all 61 articles moved to /library/articles/; every article surface renders Coming Soon while tab structure stays intact; sitemap + robots updated; renderers + SEARCH_INDEX + LIVE_GROUP_ARTICLES + featured-block all stripped; 48 team-page Articles tabs swapped to placeholders). Frozen baseline.
├── world_cup_v6.2.1.html        ← v6.2.1 (Sprint 1 PATCH — search bar test sweep + 5 fixes: stadium-type render, page-articles desc, team profile routing, group routing, alt-name keywords). Frozen baseline.
├── world_cup_v6.2.2.html        ← v6.2.2 (Sprint 1 PATCH — Lighthouse audit remediation). Frozen baseline.
├── world_cup_v6.2.3.html        ← v6.2.3 (Sprint 1 PATCH — Mobile QA tactical fixes). Frozen baseline.
├── world_cup_v6.3.html          ← v6.3 (MINOR — Sprint 2 + 8 combined, Group A pilot: FIFA rankings, Rosters tab, player-stats scaffold, Fun Facts card grid). Frozen baseline.
├── world_cup_v6.4.html          ← v6.4 (MINOR — team-page tab consolidation across all 48: 6/5 tabs → 4 [Schedule, Squad, Articles, Fun Facts]; hashAliases for retired routes; gold-dark wordmark; full main-HTML masthead chrome on team pages). Frozen baseline.
├── world_cup_v6.4.1.html        ← v6.4.1 (PATCH — Korea Republic Squad refinement: Caps/Min dropped, 10-col → 8-data-col + divider, build script updated). Frozen baseline.
├── world_cup_v6.4.2.html        ← v6.4.2 (PATCH — Korea Republic Squad spacing + secondary G/A vs Y/R dashed border-left on Y). Frozen baseline.
├── world_cup_v6.4.3.html        ← v6.4.3 (PATCH — All four personal-detail columns flush-left). Frozen baseline.
├── world_cup_v6.4.4.html        ← v6.4.4 (PATCH — Pos column tightened so left cluster hugs left margin). Frozen baseline.
├── world_cup_v6.4.5.html        ← v6.4.5 (PATCH — Articles nav-link hidden from primary nav on main HTML + 48 team pages). Frozen baseline.
├── world_cup_v6.4.6.html        ← v6.4.6 (PATCH — Group A preview article promoted library → live, end-to-end workflow test). Frozen baseline. LIVE on GitHub, tagged v6.4.6.
├── world_cup_v6.5.html          ← v6.5 (MINOR — Sprint 8 infrastructure: build_team_pages_v65.py + v65_TEMPLATE.json + scripts/data/README.md; no team-page changes yet). Frozen baseline.
├── world_cup_v6.5.1.html        ← v6.5.1 (PATCH — pre-tournament profile cards moved Squad → Fun Facts on all 44 non-Group-A team pages; 8-card grid now unified across all 48; patch_v651_cards_squad_to_funfacts.py). Main HTML byte-identical to v6.5 except file-header comment.
├── world_cup_v6.7.4.html        ← v6.7.4 (PATCH — sp-label editorial scrub across all 61 articles). Frozen baseline. LIVE on GitHub, tagged v6.7.4.
├── world_cup_v7.0.html          ← v7.0 (MAJOR — Sprint 18 / new top-level Rankings tab; sortable FIFA-ranking table of all 48). Frozen baseline.
├── world_cup_v7.0.1.html        ← v7.0.1 (PATCH — Sprint 20 pre-domain prep: analytics stubs, cookie banner shell, footer legal links ×127, sandbox infra, domain sed script; + Squad presentation polish). Frozen baseline.
├── world_cup_v7.1.html          ← v7.1 (MINOR — Sprint 20 quick-wins: Squad stat-column widen + dashed G divider across 29 team pages; Teams-landing blurb removal; Tournament Stats nav shell). Frozen baseline.
├── world_cup_v7.1.1.html        ← CURRENT VERSION · v7.1.1 (PATCH — font self-host: Google Fonts → local assets/fonts/fonts.css across all 130 surfaces; infra/perf, zero visible change).
├── library/                     ← v6.2 — Editorial Library (parked content bank).
│   └── articles/                ← 60 HTML files (12 group previews + 47 team features + 1 promoted out as v6.4.6). Disallowed in robots.txt. Promotion process documented at top of world_cup_v6.2.html.
├── index.html                   ← Canonical homepage. Mirrors world_cup_v6.5.1.html.
│
├── stadiums/                    ← v6.0 (Batch D) — 16 self-contained venue detail pages, one per host stadium. Mirrors the /teams/*.html pattern. Generator script kept in session scratchpad for re-runnability.
│   ├── metlife-stadium.html · sofi-stadium.html · att-stadium.html
│   ├── mercedes-benz-stadium.html · hard-rock-stadium.html · gillette-stadium.html
│   ├── lincoln-financial-field.html · levis-stadium.html · lumen-field.html
│   ├── nrg-stadium.html · geha-field-arrowhead.html
│   ├── estadio-banorte.html · estadio-akron.html · estadio-bbva.html
│   └── bc-place.html · bmo-field.html
├── favicon.svg                  ← v4.1 brand mark, flat-color variant (unchanged in v4.2 / v4.3 / v4.4 / v4.4.1 / v4.4.2 / v4.4.3 / v4.5 / v4.5.1 / v4.5.2 / v4.5.3 / v4.5.4).
│
├── data/
│   └── scores.json              ← v3.1 — Live ESPN-fetched scoreboard data. Seeded with an empty payload; rewritten by CI every 10 min.
│
├── scripts/
│   ├── fetch_scores.py          ← v3.1 — Python (stdlib-only) ESPN fetcher. Maps team-name aliases, picks featured/ticker matches.
│   ├── build_team_pages_v63.py  ← v6.3 — Idempotent migration for Sprint 2 + 8 combined (Group A pilot: Rosters tab + Stats scaffold + Fun Facts cards).
│   ├── patch_v63_funfacts_cards.py ← v6.3 — Fun Facts card reorder (basics-first).
│   ├── build_team_pages_v64.py  ← v6.4 — Idempotent migration for tab consolidation across all 48 team pages (6/5 tabs → 4).
│   ├── build_team_pages_v65.py  ← v6.5 — Idempotent JSON-driven Squad-panel roster fill. Used by v6.5.x patches + v6.6 reconciliation. Aborts on data integrity issues (missing slug, squad size outside 23-26, invalid pos, zero/multiple captains). Supports --dry-run.
│   └── data/
│       ├── README.md            ← v6.5 — Operator how-to for roster JSONs: source priority, schema authoring, run/dry-run, post-patch validation.
│       └── v65_TEMPLATE.json    ← v6.5 — Documented schema example for per-federation roster JSONs.
│
├── .github/
│   └── workflows/
│       └── wc_scorebot.yml      ← v3.1 — Cron-scheduled (every 10 min) workflow that runs fetch_scores.py and commits scores.json back to main.
│
├── articles/                    ← Article pages (group analysis, previews, recaps)
│   ├── tournament-preview-2026.html   ← v3.3 — Featured tournament feature (Messi/Yamal/Haaland storylines + buried predictions footnote).
│   ├── group-a-preview.html           ← v3.3 — Group A preview (Mexico/SA/Korea/Czechia narrative + predicted standings footnote).
│   ├── team-mexico.html               ← v3.3 — Mexico team feature (Azteca opener, quinto partido).
│   ├── team-south-africa.html         ← v3.3 — South Africa team feature (Bafana back after 16 years).
│   ├── team-korea-republic.html       ← v3.3 — Korea Republic team feature (Son's last dance, Hong Myung-bo back).
│   ├── team-czechia.html              ← v3.3 — Czechia team feature (first WC in 20 years, Schick + Hložek generation).
│   └── ... (additional group previews + team articles ship iteratively in v3.4+)
│
├── teams/                       ← v3.0 — 48 individual team profile pages
│   ├── argentina.html · brazil.html · france.html · spain.html ...
│   ├── (one slug-named .html per team, 5 tabs each: Matches · Standings · Stats · Articles · Fun Facts)
│   └── (full list: 12 groups × 4 teams = 48 files)
│
├── data/                        ← Hardcoded tournament data (v1)
│   ├── groups.json              ← Group assignments, team rosters
│   ├── fixtures.json            ← Match schedule, dates, times
│   └── standings.json           ← Live/static standings (updated manually or ESPN)
│
└── docs/                        ← Planning & reference
    └── TOURNAMENT_STRUCTURE.md  ← 2026 WC groups, fixtures, key dates
```

---


> Historical 'Current State' sections for v5.0, v3.3, v3.2, v3.1, v3.0, v2.2, v2.1, v2.0, and v1.1 were archived 2026-05-28 to [`docs/archive/VERSION_HISTORY.md`](docs/archive/VERSION_HISTORY.md). Current state for v7.0 is at the top of this file in the Quick Start section.

---

## Model Selection — Opus for everything

**Changed 2026-05-28 per Chloe.** With the Max 20x plan and no session-limit pressure, run **Opus** on every task in this project. The previous Haiku-first routing system and Opus/Sonnet/Haiku selection guide are retired.

Rationale: model-mismatch was the failure mode that produced the v1 vs. v2 quality gap on DS. Opus everywhere eliminates the risk that quick edits or content tweaks land in a weaker model and produce visibly worse output. The token-cost trade-off no longer matters at the current plan tier.

The only exception worth preserving: if a sub-agent is spawned for a narrow, well-defined lookup task (file search, grep), the agent can pick whatever model fits. The default for everything reaching Chloe is Opus.

---

## Working Conventions

- **No auto-commits or pushes.** Same rule as Detroit Sports Website — Chloe approves and runs git commands. See RULE 0 below.
- **Tag versions on GitHub.** v1.0 (launch), v1.1 (ESPN integration), etc.
- **Session summary auto-update.** Every session, update SESSION_SUMMARY.md with progress.
- **Scope discipline.** If a feature isn't on the v1 list, it goes to v1.1. No scope creep given the 3-week timeline.
- **Content velocity is the test.** Write recaps fast, publish fast. This is about proving tournament-pace coverage.

### Auto-archive rules (R1 + R2) — keep canonical docs slim, run before every push

**Established 2026-05-28** when CLAUDE.md + SESSION_SUMMARY.md had grown to 516 KB combined. These rules prevent re-bloat. Both are MANDATORY checklist items that the agent confirms in the PP message; the spec lives at `docs/archive/SESSION_ORGANIZATION.md`.

**Rule R1 — Version migration on release.** When a new public version ships, the agent does TWO file moves in the same commit:

1. Add the new version's paragraph to CLAUDE.md's "Recent releases" block at the top (Tier 1).
2. Cut the paragraph it displaces (formerly-prior-stable, now two-versions-old) from CLAUDE.md and paste it into `docs/archive/VERSION_HISTORY.md` under a new `### vX.Y` heading at the top of that file (Tier 2).

Net invariant: CLAUDE.md's "Recent releases" block holds **exactly 2 paragraphs at all times** — current stable + immediately-prior stable. Everything older lives in the archive.

**Rule R2 — Session migration during CP processing.** When the agent processes the CP (close package) step after a release pushes:

1. Add the new session's paragraph to SESSION_SUMMARY.md's last-5 detail block at the top.
2. Cut the oldest paragraph it displaces (now session N-5) from SESSION_SUMMARY.md and paste it into `docs/archive/SESSION_ARCHIVE_YYYY-MM.md` (current month) under a `## Session N` heading.
3. If `docs/archive/SESSION_ARCHIVE_YYYY-MM.md` for the current month doesn't exist yet, the agent creates it with a brief header before appending.

Net invariant: SESSION_SUMMARY.md holds **exactly the last 5 sessions in detail at all times**, plus the session table and the running last-updated line.

**Mandatory PP-message confirmation line.** Every push package message must include a one-line audit trail confirming both migrations have happened, in this exact format:

```
R1: vX.Y → VERSION_HISTORY.md  ·  R2: Session N → SESSION_ARCHIVE_YYYY-MM.md
```

If a migration is a no-op (e.g., very early in a new project before there are 5 sessions to displace, or a release that doesn't displace a prior version), state it explicitly:

```
R1: vX.Y → no-op (fewer than 2 versions in Recent releases)  ·  R2: Session N → no-op (fewer than 5 sessions in file)
```

The PP gets rejected on review and must be redone if either confirmation is missing or if Chloe spots that the displaced content didn't actually move. The point of stating no-op explicitly is to make the omission auditable rather than silent — if the agent forgets, the empty confirmation line tells Chloe immediately.

**Why this works.** The rule fires on every release because it's part of the PP message format. CLAUDE.md and SESSION_SUMMARY.md stay at their target sizes (~38 KB and ~16 KB respectively) without ever needing a special cleanup session. The 2026-05-28 archive split was one-time backfill; from here forward, the canonical files self-maintain.

---

## Version Numbering — Semantic Versioning (forward-looking from v5.1)

> **Adopted May 24, 2026.** Aligns with the industry-standard **SemVer** (`semver.org`) spec and maps directly to Chloe's "New Idea / Iterate / Adjust" mental model. **Forward-looking only** — pre-v5.1 tags stay where they are; don't re-tag history.

**Format:** `vMAJOR.MINOR.PATCH` (e.g., `v6.0.0`, `v5.2.1`, `v5.1.3`). Trailing zeros are optional in everyday talk (`v6.0` reads fine; the release tag itself can use either form, just be consistent within a tag).

### What bumps each digit

- **MAJOR (X → X+1)** — **New Idea / Framework.** A new top-level surface, new IA pattern, or structural redesign that changes how the reader navigates or how the site is composed.
  - Examples: v5.0 (Schedule tab — new primary-nav surface), the upcoming **Stadiums tab → v6.0**, a future post-tournament site rebrand → v7.0.
  - Heuristic: if I'm adding a new `<section id="view-…">` or a new nav link, that's a MAJOR.
  - Always resets MINOR and PATCH to 0.

- **MINOR (Y → Y+1)** — **Iterate.** Meaningful additive work *inside an existing framework* — a batch of related polish items, a new render path on an existing surface, a feature wired into an existing tab. No new top-level surface.
  - Examples: v5.1 (Batch A polish — Full-schedule links + clickable team names + href cleanup + UX follow-ups), the upcoming **Batch B → v5.2**, future ESPN-pipeline extensions onto existing surfaces.
  - Heuristic: if I'm closing a batch of backlog items but not introducing a new tab, that's a MINOR.
  - Resets PATCH to 0.

- **PATCH (Z → Z+1)** — **Adjust iterations / cosmetic changes.** Bug fixes, copy tweaks, palette shifts, data corrections, formatting, single-surface visual refinements, validator-driven cleanups.
  - Examples: v5.0.1 (drop Stage filter + warm card), v5.0.2 (teal palette + rails), v5.0.3 (fixture-date correction), v5.0.4 (ESPN venue overwrite), v5.0.5 (real-venue fallback).
  - Heuristic: if I'm correcting, recoloring, or rewording something that already exists — no new surface, no new feature — that's a PATCH.

### Within Batch B (worked example)

Batch B has three items (#4 Groups rails · #1 live homepage ticker · #5 wire team pages to ESPN). All three iterate on existing surfaces, so the batch is a **MINOR bump → v5.2**.

If the items ship one at a time and need their own tags as I go, sub-decimals are the right tool:
- v5.2.0 — first item lands (e.g. Groups rails)
- v5.2.1 — second item adds to it (e.g. ticker)
- v5.2.2 — third item closes the batch (e.g. team-page wiring)
- Or, more commonly: bundle all three into one **v5.2** tag at the end of the batch and only use sub-decimals if a follow-up patch is needed after Chloe's review (same pattern as the v5.1 follow-ups — those would have been v5.1.1, v5.1.2 if shipped separately).

### When in doubt

Lean toward the smaller bump. A PATCH that turns out to be a MINOR is harmless; a MINOR that should have been a PATCH crowds the version log. The only bump that's hard to take back is a MAJOR — reserve it for genuinely new surfaces.

### Working note for Claude (the agent)

When proposing a version number for a build, name the bump type in the commit-message preamble — e.g., `v5.2 (MINOR — Batch B polish)` or `v5.2.1 (PATCH — ticker copy fix)` — so the rationale is captured in git history without needing this doc.

---

## 🚨 RULE 0 — Claude does not run write-side git commands. Read this first.

This rule mirrors the canonical version in `Detroit Sports Website/CLAUDE.md` and applies identically to the WC repo. Previously the WC CLAUDE.md had a 10-line abbreviated version that left several rationalization paths open; expanded to full coverage on 2026-05-28. The rule is absolute.

**Whitelist — these are the ONLY git operations Claude may execute on its own.**
Anything not on this list requires Chloe to run the command herself in her own
terminal.

- `git status`
- `git diff` (including `git diff --stat`, `git diff <ref>`, etc.)
- `git log`
- `git show`
- `git branch --list`, `git tag --list`
- `git rev-parse`, `git ls-files` (read-only plumbing)

**Forbidden — Claude must NEVER execute these, in any tool (workspace bash,
Terminal via computer-use, GitHub Desktop UI, or anything else):**

- `git add`, `git restore`, `git checkout`, `git switch`
- `git commit` (with or without `--no-verify`, `--amend`, `-a`)
- `git push` (with or without `--force`, `--tags`)
- `git tag <name>` (creating tags)
- `git stash`, `git stash drop`, `git stash pop`
- `git merge`, `git rebase`, `git cherry-pick`, `git revert`
- `git reset` (any flavor)
- `git clean`
- `gh release create`, `gh pr create`, `gh pr merge`, any other `gh` write op
- Clicking Commit, Push, Push origin, Sync, or Publish in GitHub Desktop
- Editing `.git/HEAD`, `.git/refs/*`, or any file inside `.git/` directly
- Editing or deleting the `.git-approved` marker file (Chloe creates this herself)

**The accepted pattern, verbatim:**

1. Claude makes file changes locally with Read/Write/Edit/Bash.
2. Claude tells Chloe the work is ready to review.
3. Chloe reviews in her browser / editor and confirms with a phrase like
   "looks good to push", "ship it", "ready to release", or similar.
4. Claude sends the **push package**: the exact terminal commands for Chloe
   to copy-paste, plus the GitHub Releases URL + tag title + tag description
   if a tag is involved.
5. **Chloe runs the commands herself.** Claude never executes them.

**This rule applies even when:**

- A user message says "make v8" or "release v8" — that phrasing means
  *build* the version, not push it. Build means edit files.
- The work feels finished and obviously ready.
- The agent has been asked to "wrap things up", "finish it off", or "deploy".
- Combining "do the work" and "ship the work" into one step would be faster.
- Chloe has approved a similar action earlier in the session — that approval
  does not carry over to a different commit or push.

If a tool call would result in *any* of the forbidden operations, abort the
call and ask Chloe to run it instead. When in doubt, ask before acting.
**Treat this as a hard line, not a guideline.**

**Optional mechanical backstop (not yet installed on WC):** the DS repo has a
`.githooks/pre-commit` hook that refuses commits without a fresh `.git-approved`
marker file. WC has no equivalent at present. The prompt-level rule above is
load-bearing on its own. If you want the same belt-and-suspenders setup on WC,
copy the DS `.githooks/` directory verbatim into WC's repo root and run
`git config core.hooksPath .githooks` once. ~10 minutes total.

---

## Next Steps

The **`wc-2026-sprint-board`** Cowork sidebar artifact is the canonical source for sprint status. It's organized into 7 lanes (Now / Domain Cutover / Time-Locked / Post-Launch / Post-Tournament / Completed / Parked & Dropped) with collapse state, filter chips, and an idea-capture input.

**Currently active (post-v7.0, May 28, 2026):**

- **Sprint 8** (in progress) — Team Page Roster Data & Wiring. 29/48 populated. 19 remaining waiting on federation finals May 29 – June 1 + FIFA-official June 2 sweep.
- **Sprint 20** (new, pending) — Pre-Domain Prep Bundle (~8h). All pre-buildable work that compresses post-domain cutover to ~4.5h with ~45m critical path. Sub-tasks: sed script, footer wiring, cookie banner shell, analytics stubs, scorebug extension, countdown swap, recap template, Stats nav shell, font self-host, /sandbox/ + pages-staging branch.
- **Sprint 18 follow-up** (time-locked) — Refresh FIFA Men's World Rankings against the June 9, 2026 FIFA publication. Ships as v7.0.1 PATCH. Memory: `[[wc2026-fifa-rankings-june9]]`.

**Sequenced for domain cutover (Sprints 5 → 7 → 6):**

- **Sprint 5** — Domain Cutover & Legal Finalization (~1.5h post-purchase).
- **Sprint 7** — Analytics Stack (~0.5h post-DNS).
- **Sprint 6** — Ad Network Activation (~2.5h post-approval).

**Time-locked:**

- **Sprint 9** — Tournament Launch Mode (~4.5h, activates June 11). Daily recap auto-publisher (3h) marked stretch; manual recaps for week 1, automate by week 2.

**Post-launch / conditional:**

- **Sprint 10** — Tournament Stats Tab data layer (~1.5h, after Sprint 8 + tournament live).
- **Sprint 13** — Mobile tactical pass (~2h, descoped from rebuild).
- **Sprint 16** — Mobile Performance Optimization (~3h, conditional on CrUX field data).

**Post-tournament:**

- **Sprint 14** — Port the scorebot pattern back to Detroit Sports (~2h).

**Dropped or parked:**

- **Sprint 11** (backend leaderboard + push notifications) — DROPPED 2026-05-28: ROI doesn't justify for a 6-week temporary site.
- **Sprint 12** (dark mode + hero exploration) — DROPPED 2026-05-28: permanent-brand work skipped on a tournament-only site.
- **Sprint 19** (bilingual articles + article rails) — PARKED outside repo at `~/Documents/Claude/Projects/_parked/sprint-19-bilingual-articles-and-article-rails/`. Strategic decision pending.

---

## Recent activity

*Last updated: 2026-05-28 — v7.1.1 (PATCH) built: font self-host across all 130 surfaces (Google Fonts → local assets/fonts/fonts.css). R1: v7.0.1 → VERSION_HISTORY.md · R2: no-op (same session as v7.1). Earlier this session: v7.1 (Sprint 20 quick-wins: Squad stat-column widen + dashed divider before G across 29 team pages, Teams-landing blurb removal, Tournament Stats nav shell; hero countdown left as-is). R1: v7.0 → VERSION_HISTORY.md · R2: Session 53 → SESSION_ARCHIVE_2026-05.md. Earlier today: doc archive split landed. CLAUDE.md trimmed from ~289 KB to a target ~60 KB; SESSION_SUMMARY.md from ~227 KB to a target ~25 KB. All historical content preserved verbatim in [`docs/archive/VERSION_HISTORY.md`](docs/archive/VERSION_HISTORY.md) and [`docs/archive/SESSION_ARCHIVE_2026-05.md`](docs/archive/SESSION_ARCHIVE_2026-05.md). Model selection rule changed to **Opus for everything** (was Haiku-first routing). Sprint board rewritten with 7 lanes + Sprint 20 (Pre-Domain Prep Bundle) + Sprint 11/12 dropped + Sprint 13 descoped. Pre-archive backups: `docs/archive/.CLAUDE.md.pre-archive-2026-05-28.bak` and `docs/archive/.SESSION_SUMMARY.md.pre-archive-2026-05-28.bak`.*

*Per-version 'Last updated' narrative previously pinned here has been moved verbatim to [`docs/archive/VERSION_HISTORY.md`](docs/archive/VERSION_HISTORY.md) under the heading 'Last updated trailing changelog (from end of CLAUDE.md)'. Future releases will append release notes there directly under a new `### vX.Y` heading rather than re-bloating this file.*

