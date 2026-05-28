# Lighthouse Audit — How to Run

> **Sprint 1 deliverable.** This playbook is the runbook for the "Lighthouse audit per docs/LIGHTHOUSE_RUN.md (30 min)" line item in Sprint 1. Run it now against v6.2.1; rerun after each MAJOR or MINOR bump, and at minimum once more after the real domain is wired (Sprint 5) so the audit covers HTTPS + real-domain robots.txt.

## Who runs this

**Chloe runs this on her real machine.** Cowork's sandbox doesn't have headless Chrome and can't talk to `localhost:8000`, so the agent can't execute Lighthouse end-to-end from chat. The agent's job is to keep this playbook current and to triage the scores once Chloe pastes them back.

## When to run

The site is ready for an audit now (v6.2.1 LIVE on GitHub, tagged `v6.2.1`). The audit only works against a real served page — opening the file directly in Chrome via `file://` won't give meaningful scores.

Rerun cadence:

- **Now (v6.2.1)** — baseline before launch.
- **After Sprint 5** (real domain + HTTPS) — picks up the canonical, robots.txt, and Best Practices score that only resolve on a real domain.
- **After Sprint 6** (real AdSense unit IDs wired) — confirms third-party JS doesn't tank Performance.
- **After Sprint 9** (tournament launch mode) — confirms live scorebug + auto-publisher don't introduce console errors or layout shift.

## What to run

Pick five surfaces — one per page class — so we can compare scores and catch regressions early.

1. **Homepage**: `index.html` (canonical at `/`)
2. **Team profile**: `teams/argentina.html` (representative of the 48 team pages)
3. **Stadium detail**: `stadiums/metlife-stadium.html` (representative of the 16 stadium pages; this surface has the new AdSense placeholder framework — 4 sidebar slots + 1 bottom billboard)
4. **Stadiums landing**: `index.html#view-stadiums` — exercises `renderStadiums()` + the 16-card grid
5. **Schedule tab**: `index.html#view-schedule` — heaviest JS / data-driven surface; runs the full 104-fixture render

Skip the live `/articles/` surfaces — every card on the homepage's Latest Coverage, the Tournament Reading sidebar, the Articles tab, and the team-profile Articles tabs are "Coming soon" placeholders post-Sprint 15. There's no real article HTML to audit. (The 61 frozen articles live at `/library/articles/`, but they're `Disallow`'d in robots.txt and don't need to score well.)

## How to serve locally

The site is static HTML, so any local server works. Simplest path:

```bash
cd ~/Documents/Claude/Projects/World\ Cup\ 2026
python3 -m http.server 8000
```

Then in Chrome:
- `http://localhost:8000/` (homepage)
- `http://localhost:8000/teams/argentina.html`
- `http://localhost:8000/stadiums/metlife-stadium.html`
- `http://localhost:8000/#view-stadiums`
- `http://localhost:8000/#view-schedule`

## How to run Lighthouse

**Option A — Chrome DevTools (no install required, recommended):**

1. Open the page in Chrome.
2. Open DevTools (⌘+⌥+I on Mac).
3. Click the **Lighthouse** tab.
4. Categories: check **Performance**, **Accessibility**, **Best Practices**, **SEO**. Leave PWA unchecked (we're not a PWA).
5. Device: **Mobile** for the first run (Google indexes mobile-first), then **Desktop** for the second.
6. Mode: **Navigation (default)**.
7. Click **Analyze page load**.

**Option B — Lighthouse CLI (scriptable, slower):**

```bash
npm install -g lighthouse
lighthouse http://localhost:8000/ \
  --output html \
  --output-path ./docs/lighthouse-runs/$(date +%Y-%m-%d)/homepage-mobile.html \
  --emulated-form-factor=mobile \
  --view
```

Repeat per surface × per device. Save outputs under `docs/lighthouse-runs/YYYY-MM-DD/`.

## Target scores

Anchors for triage — anything below these is a fix list, anything above is a "leave it for now."

| Category | Mobile target | Desktop target | Hard floor |
|---|---|---|---|
| Performance | 80+ | 90+ | 60 |
| Accessibility | 95+ | 95+ | 90 |
| Best Practices | 95+ | 95+ | 90 |
| SEO | 100 | 100 | 95 |

Mobile Performance is the most likely red. AdSense and Ezoic both check Core Web Vitals as part of approval — a sub-60 mobile Performance score will push us to the back of the queue, so that's the gating number for Sprint 6.

## What to expect

Based on v6.2.1 static analysis (May 26, 2026):

### Expected high scores (90+)
- **Accessibility**: heavy ARIA usage (59 references on the homepage), semantic HTML, `<html lang="en">`, no inline color-contrast offenders found in the markup. Watch for any flagged contrast on the muted-ink-on-cream paper combos (`--ink-muted: #6b7280` on `--bg: #faf8f4` is the closest call).
- **Best Practices**: no `console.error` calls; all 9 console writes are `console.warn` inside try/catch blocks (won't fail the "Browser errors" audit). No deprecated APIs.
- **SEO**: canonical, meta description, og + twitter cards, mobile-friendly viewport, all pages `<meta name="robots" content="index, follow">` on `index.html` and the live subdirectories. Should be 100 once served on the real domain.

### Likely yellow/red flags

- **Performance — LCP (Largest Contentful Paint)**: the homepage hero uses a 2000×900 Unsplash background image (`photo-1574629810360-7efbbe195018` at `q=85`, ~280 KB). No `<img>` tag exists — it's a CSS `background-image` on the hero section — so Lighthouse can't apply automatic lazy-loading or its Image Element audit. **Quick win**: add a `<link rel="preload" as="image">` for the hero in `<head>`. Cuts LCP by ~300–500 ms.
- **Performance — Render-blocking resources**: Google Fonts CSS is render-blocking. Already mitigated via `preconnect` to `fonts.googleapis.com` + `fonts.gstatic.com` and `display=swap`, but Lighthouse may still suggest inlining a font subset.
- **Performance — Unused CSS**: every page ships the full v10.5 design system inline (~2300 lines of CSS). Some isn't needed on team profile or stadium pages. Acceptable for v1; revisit only if Performance drops below the floor.
- **Performance — Total Blocking Time**: 5 inline `<script>` blocks (~25 KB unminified across `tournamentData` + `KNOCKOUT_FIXTURES` + `VENUES` + renderers + scorebot IIFE). On mobile this is the most likely yellow flag. The scorebot polling IIFE runs after DOMContentLoaded so it shouldn't block first paint.
- **Performance — LCP on stadium detail pages**: stadium pages use a solid-ink gradient hero (no image) post v6.0 NO-PHOTOS revert, so they should perform *better* than the homepage on LCP. The risk shifts to the matches-list render and the 4 sidebar AdSense placeholder slots.
- **Accessibility — Decorative `data-ad-slot` divs**: the AdSense placeholder framework added in v6.1 uses dashed-border CSS divs with `data-ad-slot="..."` hooks and a "Google AdSense · …" label. Lighthouse may or may not flag these as decorative — if it does, add `aria-hidden="true"` on the wrapper.
- **Best Practices — HTTPS**: at `localhost` Lighthouse may flag this as missing HTTPS. Ignore for the localhost run; it'll resolve once on the real domain (Sprint 5).
- **SEO — Robots.txt and sitemap reachability**: only validate after Sprint 5 (real domain) — the sitemap currently references `https://copa2026.news` which doesn't resolve.

### Known false-positives that are safe to ignore

- "Site doesn't have a manifest.json" → we're not a PWA. Ignore.
- "Image elements don't have explicit width/height" → there are no `<img>` tags, only CSS backgrounds. The hero CSS already pins dimensions; Lighthouse may still flag it for CLS but no layout shift actually occurs.
- "Document doesn't have a valid `<link rel="canonical">`" on localhost — the canonical points to `copa2026.news`. Once the real domain is wired (Sprint 5) and Lighthouse runs against it, this will pass.
- "Links rely on color alone for differentiation" if it flags the gold-on-cream wordmark + accent-red CTA combo — the brand is intentional and meets WCAG AA contrast.

## What to capture for the follow-up

For each of the 5 surfaces × 2 devices (mobile + desktop) = 10 runs:

1. **Overall scores** (perf / a11y / best-practices / SEO).
2. **Top 3 opportunities** Lighthouse flags under Performance.
3. **Any failed audit** under SEO, Accessibility, or Best Practices.
4. **Any console error** Lighthouse surfaces under "Browser errors logged to the console."

Paste those into a chat reply, or save the Lighthouse HTML reports under `docs/lighthouse-runs/YYYY-MM-DD/` and ping me with the directory. I'll prioritize the fix list into PATCH-bumpable items and queue them.

## Quick-win fixes to consider before the first run

These take ~10 minutes total and will move the homepage Performance score by an estimated 10–15 points. If you want to maximize the score before the first run, do these first:

1. **Preload the hero image on the homepage:**
   ```html
   <link rel="preload" as="image"
         href="https://images.unsplash.com/photo-1574629810360-7efbbe195018?w=2000&h=900&fit=crop&q=85" />
   ```
   Add right after the `<link rel="canonical">` in `index.html` head. Cuts LCP by ~300–500 ms on mobile.

2. **Trim Unsplash quality from `q=85` to `q=70`** — visual diff is negligible at hero scale, file size drops ~30%. Same change at lines 70, 80, and 2390 of `index.html`. Run a `grep -rn "q=85" .` across the project to catch any other surfaces using the same param.

3. **Add `loading="lazy"` to the og:image meta** — not strictly necessary (meta tags don't load images at all) but some auditors check it. Skip if low-priority.

None of these are blockers for the first run. They're follow-up optimizations after we see actual numbers — but if you have the 10 minutes before kicking off, run them first so the baseline isn't artificially low.

## After the audit

Once the 10 runs are captured, the triage flow is:

1. Anything below the **hard floor** in the target-scores table → PATCH bump immediately (v6.2.2 et al).
2. Anything in the **mobile target range** but not hard floor → add to Sprint 1's tail or batch into the next PATCH.
3. Anything passing the targets but flagged with a "low-hanging" Lighthouse opportunity → log to the backlog as a v6.x optimization candidate; ship in the next MINOR.

Update this playbook's "What to expect" section with any new findings so the next run knows what's already been chased down.
