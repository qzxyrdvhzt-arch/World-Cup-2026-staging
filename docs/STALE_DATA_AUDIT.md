# Pre-Launch Stale Data + Broken Links Audit

**Run:** v5.2 amend session (May 24, 2026) — runs BEFORE Batch E audit per Chloe.
**Scope:** Sitewide sweep of main HTML + 48 team pages + 61 articles for (a) hardcoded data that should be ESPN-driven, and (b) blank/broken links.
**Status:** NOTATE ONLY — no fixes in this pass. Items feed into Batch E remediation.

---

## (a) Stale data vs ESPN truth

### Scores Hardcoded — **0 hit(s)**

_None found._

### Standings Hardcoded — **0 hit(s)**

_None found._

### Ticker Fallback Remaining — **0 hit(s)**

_None found._

### Opening Match Static — **1 hit(s)**

- `world_cup_v5.2.html — 'OPENING MATCH' literal string (strip-right ticker line above masthead)`

### Venue Mismatch Vs Espn — **2 hit(s)**

- `world_cup_v5.2.html  Ecuador v Curaçao  static='Arrowhead Stadium · Kansas City'  ESPN='GEHA Field at Arrowhead Stadium · Kansas City, Missouri'`
- `world_cup_v5.2.html  Argentina v Algeria  static='Arrowhead Stadium · Kansas City'  ESPN='GEHA Field at Arrowhead Stadium · Kansas City, Missouri'`

### Editorial Date Refs To Audit — **1 hit(s)**

- `articles/group-a-preview.html:169  <p class="lede">The first 48-team World Cup begins where every Mexican World Cup begins: at Estadio Banorte, seven thous`

### Countdown Target Hardcoded — **0 hit(s)**

_None found._

### R32 Bracket Unverified — **1 hit(s)**

- `world_cup_v5.2.html — KNOCKOUT_FIXTURES slot labels (A1, B2, 3A, W M5, L M29) reflect a v5.0 GUESS at FIFA's 2026 R32 bracket structure; verify against FIFA's official published bracket before tournament starts (after group draw lock).`

### Unsplash Placeholders — **1 hit(s)**

- `world_cup_v5.2.html  18 images.unsplash.com references (homepage hero, featured stories, article hero images) — replace per Backlog 'free imagery' plan`

---

## (b) Blank / broken links

### Empty Href — **0 hit(s)**

_None found._

### Hash No Handler — **1 hit(s)**

- `world_cup_v5.2.html:3557  <a href="#">Subscribe</a>`

### Broken Internal Href — **2 hit(s)**

- `world_cup_v5.2.html -> teams/' + slug + '.html (resolved: teams/' + slug + '.html)`
- `world_cup_v5.2.html -> teams/' + teamSlug(nm) + '.html (resolved: teams/' + teamSlug(nm) + '.html)`

---

## Triage notes for Batch E remediation

- **High priority:** any `scores_hardcoded` / `standings_hardcoded` / `countdown_target_hardcoded` regressions → blocking for tournament launch, since these will visibly show stale numbers once games start.
- **Medium priority:** `venue_mismatch_vs_espn` → cosmetic but visible; ESPN runtime overwrite via `__wcEnrichFixtures` will mask in-tab (Groups + Schedule + Team), but social-share OG images + first-paint still show static value.
- **Medium priority:** `r32_bracket_unverified` → not blocking pre-tournament but must be verified against FIFA published bracket before group stage ends June 27.
- **Medium priority:** `opening_match_static` → small strip-right ticker line above the masthead; becomes meaningless once tournament starts. Either drop entirely or wire to ESPN like the hero countdown.
- **Low priority:** `editorial_date_refs_to_audit` → editorial copy. Article-exclusion rule applies; defer to next content refresh unless factually wrong.
- **Low priority:** `unsplash_placeholders` → per "no licensed imagery" rule already closed, these are fine. Listed for completeness.
- **Per case:** `empty_href` / `hash_no_handler` / `broken_internal_href` → fix one-at-a-time; usually onclick handlers exist but escape this sweep's regex. Spot-check each.
