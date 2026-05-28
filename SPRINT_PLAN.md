# World Cup 2026 — Sprint Plan (May 20 – June 10)

**Duration:** 21 days | **Target:** v1.0 launch June 10, 2026  
**Team:** Chloe (owner, content, review), Claude (code, scaffold, QA)

---

## Phase 1: Foundation (Days 1–3)

### Day 1: Fork & Strip
**Objective:** Create a clean, stripped-down scaffold ready for features.

- [ ] Create GitHub repo `World-Cup-2026` (Chloe handles)
- [ ] Clone locally to `/Users/danielstephenson/Documents/Claude/Projects/World Cup 2026/`
- [ ] Fork `detroit_sports_v10.5.html` → `world_cup_v1.html`
- [ ] Strip: Members landing (delete), 313 Club all copy (delete), Playground module (delete), Stub ledger code (delete)
- [ ] Keep: Design system (colors, fonts, spacing), Article architecture, Nav/header/footer, Team pages pattern, Scorebug logic
- [ ] Update `<title>` and `<meta>` tags for World Cup branding
- [ ] Remove references to "313 Club", "Stubs", "Detroit Sports"
- [ ] Swap hero to World Cup framing (e.g., "The 2026 World Cup" instead of "Detroit Sports")

**Output:** Clean `world_cup_v1.html` (reduced ~30% from v10.5, no unused JS)

---

### Day 2: Group Stage Tab
**Objective:** Build the group standings UI.

- [ ] Create **Group Stage tab** in main nav (alongside Teams, History if we keep it)
- [ ] Create standings table template:
  - Group selector (A–H dropdown)
  - Standings columns: Team | W | L | D | GD | Pts
  - Fixtures list below (Matchday filter or all)
  - Live/final score display per match
- [ ] Hardcode 2026 World Cup groups into JSON (groups.json):
  ```json
  {
    "A": ["USA", "Mexico", "Uruguay", "Panama"],
    "B": ["Spain", "England", "Netherlands", "Switzerland"],
    ...
  }
  ```
- [ ] Hardcode team data: flag emoji or image, team name, group
- [ ] Wire group selector to standings data
- [ ] Basic styling: match DS design system (serif headings, cream bg, red accents)

**Output:** Functional group stage tab with hardcoded standings and fixtures

---

### Day 3: Bracket Tab
**Objective:** Build the knockout bracket UI.

- [ ] Create **Bracket tab** in main nav
- [ ] Design bracket layout (inspired by ESPN/Yahoo March Madness):
  - Round of 16 (8 matches) → Quarterfinals (4) → Semifinals (2) → Final (1)
  - Clickable cells to "pick a winner"
  - Score display (once matches are played)
- [ ] Bracket state: store picks in localStorage (temporary; v1.1 moves to backend)
- [ ] Leaderboard mockup: show user's picks vs. actual results, basic scoring
- [ ] Wire predictions to simple scoring: 1 pt per correct pick (upgrade in v1.1)
- [ ] Basic styling: match group stage design

**Output:** Functional bracket UI with pick mechanism and leaderboard scaffold

---

**End of Phase 1:** Fully functional site structure. Ready for content.

---

## Phase 2: Content (Days 4–14)

### Days 4–7: Group Previews & Team Pages
**Objective:** Populate with substantive content.

- [ ] **8 group preview articles** (one per group):
  - Group composition (teams, seedings)
  - Key matchups to watch
  - Predictions (who advances?)
  - Star players per team
  - Historical context (previous tournaments)
  - Target: 600–800 words per preview
  
- [ ] **Option A (Lighter):** 8 group pages only (no individual team pages) — summarize teams within group context
- [ ] **Option B (Fuller):** 32 individual team pages (32 pages × roster + stats + preview = heavy lift, stretch goal for v1.1)
  
  **Recommendation:** Option A for v1 (saves 3–4 days), Option B in v1.1

- [ ] **Social meta tags** on all preview articles (og:*, twitter:*)
- [ ] **Article images** — use placeholder or find creative commons World Cup imagery

**Output:** 8 group preview articles live; team data in article pages or group pages

---

### Days 8–11: Match Recap Template & Scorebug Setup
**Objective:** Prepare infrastructure for live match coverage.

- [ ] Create match recap template (reusable for every match):
  - Match header: Team 1 vs Team 2, Group/Round, Stadium, Date
  - Score, possession, key stats (shots, corners, cards)
  - Goal scorers + timeline
  - Match highlights (if available)
  - Post-match analysis
  
- [ ] **Scorebug setup:**
  - Create a `scores.json` or `current_matches.json` with match data
  - Scorebug displays live (manual updates for v1, ESPN auto-fetch in v1.1)
  - Scorebug tied to homepage + team pages
  
- [ ] Create stub pages for first week of matches (placeholder recaps ready to populate live)

**Output:** Match recap template ready; scorebug wired; placeholder recaps created

---

### Days 12–14: Final Content + Polish
**Objective:** Fill remaining gaps, final QA.

- [ ] Write group analysis pieces (if time: deeper dives on Group A, B, etc.)
- [ ] Add star player profiles (link from group previews)
- [ ] Finalize team logos, flag images, player photos (or placeholder if real imagery unavailable)
- [ ] Social sharing test: verify og:* meta tags render correctly on Twitter, Facebook, LinkedIn
- [ ] Navigation QA: all links working, tab switching smooth, mobile nav functional

**Output:** Full content set; ready for QA phase

---

## Phase 3: QA & Launch (Days 15–21)

### Days 15–17: Browser QA
**Objective:** Ensure site works across devices.

- [ ] Desktop (Chrome, Safari, Firefox)
- [ ] Mobile (iOS Safari, Android Chrome)
- [ ] Tablet (iPad)
- [ ] Test: nav, articles, group standings, bracket, social sharing
- [ ] Fix any rendering issues, typos, dead links
- [ ] Test scorebug update flow (manual entry, refresh, live display)

**Output:** Bug-free site across devices

---

### Days 18–19: Performance & Polish
**Objective:** Final pass.

- [ ] Lighthouse audit (performance, accessibility, SEO)
- [ ] Image optimization (compress, lazy-load if needed)
- [ ] Final copy review (headlines, meta descriptions, article preview text)
- [ ] Ad slot placeholders (if monetization planned, set up structure)
- [ ] Finalize footer (links, copyright, contact)

**Output:** Production-ready site

---

### Days 20–21: Launch Buffer
**Objective:** Deploy, monitor, handle last-minute issues.

- [ ] Create GitHub release v1.0
- [ ] Deploy to hosting (if applicable)
- [ ] Smoke test live site
- [ ] Monitor for errors, user issues
- [ ] **Launch day (June 10):** Go live

**Output:** v1.0 live

---

## Data Structure (v1)

### groups.json
```json
{
  "A": {
    "teams": ["USA", "Mexico", "Uruguay", "Panama"],
    "matches": [
      {"home": "USA", "away": "Mexico", "date": "2026-06-15", "stadium": "MetLife", "group": "A"},
      ...
    ],
    "standings": {
      "USA": {"W": 1, "D": 0, "L": 0, "GD": 2, "Pts": 3},
      ...
    }
  },
  ...
}
```

### fixtures.json
```json
{
  "matches": [
    {
      "id": "match-1",
      "home": "USA",
      "away": "Mexico",
      "date": "2026-06-15T16:00:00Z",
      "stadium": "MetLife Stadium",
      "group": "A",
      "score": null,
      "status": "scheduled"
    },
    ...
  ]
}
```

### standings.json (updates as tournament progresses)
```json
{
  "groups": {
    "A": [
      {"rank": 1, "team": "USA", "W": 1, "D": 0, "L": 0, "GD": 2, "Pts": 3},
      ...
    ]
  }
}
```

---

## Risk Assessment

| Risk | Impact | Mitigation |
|------|--------|-----------|
| **Scope creep** | High | Strict v1 list; no new features after Day 3 |
| **Content bottleneck** | High | Pre-write previews in parallel (Chloe starts Day 1) |
| **Bracket UI complexity** | Medium | Start with simple click-to-pick; upgrade in v1.1 |
| **ESPN API unavailable** (for later) | Low | Already decided to hardcode v1; API is v1.1 problem |
| **Mobile responsiveness bugs** | Medium | Daily mobile testing starting Day 8 |

---

## Success Criteria (v1.0 Launch)

- ✅ Site live and accessible
- ✅ Group stage tab + standings functional
- ✅ Bracket tab + pick interface functional
- ✅ 8 group previews published
- ✅ Team pages (or group summaries) live
- ✅ Scorebug wired (manual updates working)
- ✅ Social sharing meta tags on all articles
- ✅ Mobile-responsive
- ✅ No critical bugs
- ✅ Git history clean, v1.0 tagged on GitHub

---

## Post-Launch (v1.1 Roadmap)

- [ ] ESPN API integration (live scores, play-by-play)
- [ ] Bracket leaderboard (persistent scoring, user accounts)
- [ ] Prediction game scoring engine (points for picks, streaks, bonuses)
- [ ] User accounts (bracket saves, article bookmarks)
- [ ] Ad integration (AdSense or sponsorships)
- [ ] Advanced analytics (match stats, player performance)
- [ ] 32 individual team pages (expanded from group summaries)

---

*Sprint Plan v1.0 — May 20, 2026*
