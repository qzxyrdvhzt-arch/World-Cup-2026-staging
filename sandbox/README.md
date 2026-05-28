# /sandbox/ — unlisted experiments

A scratch space for in-progress experiments, layout tests, palette explorations,
and one-off mockups that need to be reachable at a real URL (over GitHub Pages
or the pages-staging branch) but should NOT be indexed by search engines or
linked from any nav/footer surface.

Treat this folder the same way the project treats `world_cup_vX.Y.html` frozen
baselines: each experiment lives in its own file or subfolder, never overwrites
an earlier one, and is referenced explicitly when needed.

## Rules

1. **Every file in this folder must carry `<meta name="robots" content="noindex, nofollow">`** in its `<head>`. The folder is also Disallow'd in `/robots.txt` as a belt-and-suspenders, but `noindex` is the load-bearing line — a crawler can ignore robots.txt, it can't ignore noindex if it actually fetches the page.
2. **Nothing here is linked from any live nav, footer, search index, or sitemap.xml.** The only way an experiment becomes discoverable is by sharing its URL directly.
3. **Versioning matches the main convention.** A second iteration of a layout exploration named `groups-3col.html` ships as `groups-3col-v2.html` (or `groups-3col-2026-05-30.html` if a date stamp reads more naturally for that experiment). Prior versions stay frozen on disk. No in-place overwrite.
4. **One feature per file.** If an experiment grows enough to need siblings, give it a subfolder: `/sandbox/groups-3col/index.html`, `/sandbox/groups-3col/with-cards.html`, etc.
5. **Cleanup is opt-in, not automatic.** Experiments don't expire. If a folder is genuinely dead, move it to `docs/archive/sandbox/` (preserving git history) rather than deleting.

## Naming convention

Pick whichever reads clearest:

| Pattern                     | When to use                                                   |
| --------------------------- | ------------------------------------------------------------- |
| `feature-name.html`         | One-off probe; no follow-up expected.                         |
| `feature-name-v2.html`      | Second iteration of an experiment with the same conceptual goal. |
| `feature-name-YYYY-MM-DD.html` | Time-anchored snapshot (palette tests, mid-build checkpoints). |
| `feature-name/index.html`   | The experiment has grown to multiple files.                   |

## Required head boilerplate

Every standalone HTML file in this folder MUST include:

```html
<meta name="robots" content="noindex, nofollow" />
<meta name="referrer" content="no-referrer" />
<link rel="canonical" href="about:blank" />
<!-- Sandbox file — not part of the live site. No nav, no footer wiring, no SEO. -->
```

The `<link rel="canonical" href="about:blank" />` line discourages search
engines from thinking this URL is canonical for anything; the `referrer` line
keeps inbound visits from leaking the source URL.

## What does NOT belong here

- **Per-version frozen baselines.** Those stay at the repo root as `world_cup_vX.Y.html` and inherit the existing robots.txt Disallow pattern. Sandbox is for things that never had a public version.
- **Production-bound article drafts.** Articles in flight live at `library/articles/`. Sandbox is for layout/UX/visual experiments, not editorial drafts.
- **One-off marketing pages, ad mockups for partners, share-this-link-with-friends one-pagers.** Those are the *right* use of sandbox.

## Adding a new experiment — checklist

1. Create the file with the required head boilerplate above.
2. Confirm it doesn't get added to any of the renderers in `world_cup_vX.Y.html` (`SEARCH_INDEX`, `routeFromHash` known-sections list, nav, footer).
3. Confirm `robots.txt` still has `Disallow: /sandbox/` (it should — added in Sprint 20).
4. Push as part of any release. The Disallow + per-file noindex keeps it out of search.
5. Share the URL directly with whoever needs to see it.

## Removing an experiment

If an experiment is well and truly done:

1. `git mv sandbox/feature-name.html docs/archive/sandbox/feature-name.html`
2. The archive folder is also robots.txt-blocked + noindex'd — same posture.

Don't `git rm`. The session-history-preserved version helps future Claude sessions understand what was tried and why.
