# Bilingual Articles Spec — ENG/ESP/POR Toggle

**Status:** Approved scope, ready to build
**Target version:** v5.3 (minor — iterating inside the existing article framework)
**Last updated:** 2026-05-25
**Owner:** Chloe

---

## 1. Goal

Selected articles publish in two or three languages. A small toggle in the top-right of the article body lets the reader switch between language versions. Spanish goes on articles featuring Spanish-speaking team nations; Portuguese on articles featuring Brazil or Portugal. All other articles, and all non-article surfaces (homepage, nav, team pages, stadiums, schedule, bracket), remain English-only.

**Strategic rationale:** the WC 2026 site's acquisition strategy includes nation-targeted SEO and Spanish-language Twitter outreach. Driving Spanish-speaking traffic to English-only landing pages wastes that outreach. Pre-translated mirror URLs convert that traffic; the toggle is the user-facing surface of the system.

**Explicitly out of scope (v0):**

- Site-wide bilingual UI (nav, footer, masthead, homepage)
- Team page translations
- Stadium descriptions, schedule, bracket, standings translations
- Search index in other languages
- French, Arabic, German, Japanese, Korean — revisit post-tournament if Spanish/Portuguese prove the model

---

## 2. URL structure

```
/articles/<slug>.html        ← English (canonical)
/articles/es/<slug>.html     ← Spanish mirror (when applicable)
/articles/pt/<slug>.html     ← Portuguese mirror (when applicable)
```

Slug filename is identical across languages. From any version, the other versions are at deterministic paths.

---

## 3. File system

```
articles/
├── mexico-croatia.html
├── brasil-preview.html
├── england-recap.html             ← English-only (no mirrors)
├── es/
│   ├── mexico-croatia.html
│   └── brasil-preview.html        ← also in /pt/
└── pt/
    └── brasil-preview.html
```

---

## 4. Per-article language tagging

Each English article declares which translations it supports via meta tags in `<head>`:

```html
<meta name="article:languages" content="en,es">
<meta name="article:slug" content="mexico-croatia">
```

The translation script reads `article:languages` and generates only the requested mirrors. The toggle component reads the same tag to decide which buttons to render. If the meta tag is absent or contains only `en`, no toggle renders — graceful degradation for English-only articles.

**Tagging guidance (Chloe's call per article, but starting heuristics):**

- Articles featuring Mexico, Argentina, Spain, Colombia, Uruguay, Peru, Ecuador, or other Spanish-speaking nations → `en,es`
- Articles featuring Brazil or Portugal → `en,pt`
- Mexico vs. Brazil → `en,es,pt`
- When in doubt, enable the translation. The cost of a translation nobody reads is a few cents.

---

## 5. Toggle UI

### Position

**Top right of the article body.** Anchored to the article container, right-aligned, sitting above the headline area. Visible immediately on page load so a non-English speaker who landed on the English version sees it before deciding to bounce.

On desktop, the toggle floats right at the top of the article container. On mobile (narrow viewport), it stays right-aligned but the headline wraps below it; the toggle never overlaps content.

### Visual style

A single segmented toggle, not two separate buttons. The segments are visually connected by a shared red border, making it clear they're one control with mutually exclusive states.

- **Active segment:** solid red fill, white text, no inner border
- **Inactive segment:** transparent interior, red text, separated from the active segment by a thin red divider (continuation of the outer border)
- **Both:** uppercase 3-letter codes, small letter-spacing, ~32–36px height
- **Hover (inactive only):** soft red wash on the background
- **Active is not interactive** — `cursor: default`, no hover effect

A 2-language toggle (ENG | ESP) shows two segments. A 3-language toggle (ENG | ESP | POR) shows three. Same visual rules.

### HTML structure

```html
<nav class="lang-toggle" aria-label="Article language">
  <a href="/articles/mexico-croatia.html"
     class="lang-toggle__btn lang-toggle__btn--active"
     hreflang="en"
     aria-current="true"
     lang="en">ENG</a>
  <a href="/articles/es/mexico-croatia.html"
     class="lang-toggle__btn"
     hreflang="es"
     lang="es">ESP</a>
</nav>
```

Active state is rendered at translation time, not via JavaScript. Each language version of the article is written with its own segment marked active. No client-side logic, no FOUC, fully indexable.

Inactive segments are real `<a>` anchors to the mirror file — works without JS, works with right-click "Open in new tab," works when shared as a link.

### CSS sketch (refine against existing tokens)

```css
.lang-toggle {
  display: inline-flex;
  float: right;
  margin: 0 0 16px 16px;
  border: 1.5px solid var(--accent-red);
  border-radius: 4px;
  overflow: hidden;
  font: 600 12px/1 var(--font-sans);
  letter-spacing: 0.08em;
}

.lang-toggle__btn {
  padding: 7px 14px;
  text-decoration: none;
  color: var(--accent-red);
  background: transparent;
  transition: background 0.15s, color 0.15s;
}

.lang-toggle__btn + .lang-toggle__btn {
  border-left: 1.5px solid var(--accent-red);
}

.lang-toggle__btn:hover {
  background: var(--accent-red-soft, rgba(200, 16, 46, 0.08));
}

.lang-toggle__btn--active,
.lang-toggle__btn--active:hover {
  background: var(--accent-red);
  color: #fff;
  cursor: default;
}

@media print {
  .lang-toggle { display: none; }
}
```

Replace `--accent-red` and `--accent-red-soft` with the actual token names from the site's `:root` block.

### Accessibility

- `aria-label="Article language"` on the `<nav>`
- `aria-current="true"` on the active segment
- `lang` attribute on each segment matches its target language (helps screen readers pronounce "ENG"/"ESP"/"POR" if needed; can also be styled with `:lang()` selectors if ever useful)
- Keyboard-accessible by default (real anchors)
- Focus states must be visible — keep the default outline or design a custom one

---

## 6. hreflang and SEO plumbing

Each language version includes alternates in `<head>`:

```html
<link rel="alternate" hreflang="en" href="https://[domain]/articles/mexico-croatia.html">
<link rel="alternate" hreflang="es" href="https://[domain]/articles/es/mexico-croatia.html">
<link rel="alternate" hreflang="x-default" href="https://[domain]/articles/mexico-croatia.html">
<link rel="canonical" href="[the current page's URL]">
```

- `x-default` always points to English (the fallback locale)
- `canonical` on each page points to **itself**, not to the English version. Each language version is canonical for its own locale.
- `<html lang="es">` (or `en`, `pt`) at the page level, not just `en` everywhere

`sitemap.xml` includes one entry per language version of each translated article. The Spanish and Portuguese URLs go in alongside the English ones.

---

## 7. Translation pipeline

### Script

`scripts/translate_article.py`

### Usage

```
python scripts/translate_article.py articles/mexico-croatia.html
```

Optional flag: `--lang es` or `--lang pt` to translate to one specific language; otherwise the script reads `article:languages` and translates to all non-English targets.

### Behavior

1. Parse the English HTML
2. Read `article:languages` meta — abort with a notice if only `en`
3. Read `article:slug` meta
4. For each target language not equal to `en`:
   - Extract the article body (everything inside the main editorial container; the script needs to know which selector — settle on `<article>` or `<main class="article-body">` at build time)
   - Send the body to Claude Sonnet with the translation prompt below
   - Substitute the translated body back into a copy of the full page
   - Update on the copy: `<html lang>`, `<title>`, the toggle's active-segment marker, the `canonical` link, all `hreflang` alternates, the article footer (add the attribution line — see §9)
   - Write to `articles/<lang>/<slug>.html`
5. Print a summary: which files were written, which were skipped, any warnings

### Translation prompt (template)

```
You are translating an editorial sports article from English to
{Mexican Spanish | Brazilian Portuguese}. Preserve HTML structure
exactly — do not add, remove, or reorder tags. Translate only the
visible text content inside elements.

Rules:
- Keep proper nouns in their original form: team names (Detroit Lions,
  New York Knicks, Manchester United), player surnames, stadium names
  (Estadio Azteca stays Estadio Azteca; MetLife Stadium stays MetLife
  Stadium), sponsor names, broadcaster names.
- Translate country names: "United States" → "Estados Unidos" /
  "Estados Unidos". "England" → "Inglaterra". Etc.
- Use natural sports terminology in the target language:
    match → partido (es) / partida (pt)
    goal → gol
    group stage → fase de grupos
    knockout round → fase eliminatoria (es) / fase eliminatória (pt)
    extra time → tiempo extra / prorrogação
    penalty shootout → tanda de penales / disputa de pênaltis
- Numbers, dates, statistics, scores stay as written.
- Pull quotes stay attributed to the same speaker; translate the quote
  text into the target language.
- Match the editorial voice: confident, observational, knowledgeable.
  Neither breathless nor flat.

Output: the translated HTML body only, no preamble, no code fences.
```

**Cost:** roughly $0.02–0.05 per article on Sonnet. Negligible at expected volume.

**Spanish dialect:** Mexican Spanish is the default. Justification: Mexico is the largest Spanish-speaking audience for a Detroit-adjacent / US-hosted tournament, and Mexican Spanish is broadly readable by other Latin American audiences. If a specific article centers on Argentina or Spain, can override with a one-line addition to the prompt at translation time.

**Portuguese dialect:** Brazilian Portuguese. Portugal is a much smaller WC audience; Brazil dominates.

---

## 8. Publish flow

1. Chloe writes the English article in `articles/<slug>.html`
2. Chloe sets `<meta name="article:languages" content="en,es">` (or `en,pt`, or `en,es,pt`) based on relevance
3. Run `python scripts/translate_article.py articles/<slug>.html`
4. Script generates mirror(s); prints a summary
5. Chloe spot-checks each translation in a browser — read top-to-bottom, fix any awkward phrasing manually
6. Commit + pull-rebase + push (per the standard PP order)
7. Sitemap regenerates as part of the same commit (either as a build step or a script invocation)

---

## 9. Translation attribution

Each translated article includes a small attribution line in the article footer, below the body, above any other metadata:

- Spanish: `Traducción asistida por IA · Revisada por el editor`
- Portuguese: `Tradução assistida por IA · Revisada pelo editor`

Styling: small (~11px), italic, muted-ink color, low contrast — present but not loud.

**Why include it:**

- Transparency: readers know what they're looking at
- Trust: the "Revisada por el editor" line credits the manual review Chloe is doing and signals quality control
- Expectations: occasional translation idiosyncrasies are forgivable when the reader knows the pipeline
- Cheap: one line in the page template, generated at translation time

Only appears on translated pages (`/es/` and `/pt/`). The English original has no such line.

---

## 10. Initial backfill

One-time pass over the existing article archive:

1. Audit each current article; decide eligibility; set the `article:languages` meta on qualifying ones
2. Run the translation script across all eligible articles
3. Spot-check every generated mirror in a single sitting
4. Ship all backfilled translations as part of the v5.3 release commit

Estimated 8–15 articles to translate based on current article volume. Roughly 2 hours of human review on top of script runtime.

---

## 11. Risks and edge cases

**Article updates.** If Chloe edits an English article after translation, the Spanish/Portuguese versions go stale. Mitigation: re-run the translation script when an article is meaningfully edited. The script can be re-run safely — it overwrites the mirror file. (Future enhancement: a timestamp comparison that flags stale mirrors.)

**Translation quality.** The prompt above produces solid output for sports prose, but idioms can land flat. The spot-check step is non-negotiable. Don't trust-publish.

**Mixed-team articles.** A "Mexico vs. Brasil" preview gets ENG/ESP/POR. Three segments fit comfortably in the toggle row at expected sizes.

**Mobile crowding.** Top-right placement on mobile must not push the headline awkwardly. Test on iPhone-width viewports before release. If crowding becomes an issue, fall back to centering the toggle above the headline on mobile (`@media (max-width: 600px) { .lang-toggle { float: none; display: flex; justify-content: center; } }`).

**Missing mirror files.** If a translated article's mirror file doesn't exist (e.g., script failure), the toggle segment shouldn't render or should be disabled. The translation script should fail loudly so this is caught at publish time, not by users.

**Discovery for non-English speakers.** Without a courtesy banner, a Spanish speaker landing on an English article relies on noticing the toggle. The top-right placement and the red accent fill of the active segment make it visible, but consider adding a banner ("Este artículo está disponible en Español →") in v5.4 if the audience signals confusion or low toggle-click rates.

**Bookmarks and shares.** Users can directly share `/articles/es/<slug>.html` URLs. The toggle on the shared Spanish page links back to the English version. This works as designed; no special handling needed.

---

## 12. What stays English-only (explicit non-goals)

- Homepage, navigation, footer, masthead
- Team pages
- Stadiums, Schedule, Standings, Bracket
- Search index entries
- Page chrome on translated articles — the masthead and footer of `/articles/es/mexico-croatia.html` is still English. Only the article body is Spanish.

This is the bifurcation Chloe approved. If Spanish-speaking users wonder why the homepage isn't translated, that's a demand signal — log it, revisit post-tournament if it's loud.

---

## 13. Versioning

**Suggested version: v5.3.** Per the SemVer rule in memory (forward-looking from WC v5.1 onward): MINOR = iterate inside existing framework. Bilingual articles iterate within the article framework — they don't introduce a new top-level surface. The build script and file convention are infrastructure, but they exist in service of articles.

If Chloe wants to mark this as a bigger statement (translation infrastructure is reusable for any future site-wide expansion), v6.0 is defensible. Her call.

---

## 14. Build sequence (suggested)

Roughly 1–2 focused sessions:

**Session 1 — Architecture + script + UI**

- Lock in the article body selector
- Build `scripts/translate_article.py` end-to-end
- Build the `.lang-toggle` component and CSS, using the existing site tokens
- Add the toggle to the article template
- Add `hreflang` and `canonical` logic to the article template
- Wire the attribution footer line

**Session 2 — Backfill + QA + sitemap + ship**

- Tag each existing article's `article:languages` meta
- Run translation script across the eligible set
- Spot-check every generated mirror
- Update `sitemap.xml` to include mirror URLs
- Mobile QA on iPhone-width viewport
- Push v5.3 (per the standard PP order)

---

## 15. Open questions (none blocking)

- Final article body selector — confirm at session 1 start by reading the current article template
- Exact red token names — confirm at session 1 start by reading the current `:root` block
- Whether `sitemap.xml` is regenerated by a script or hand-edited at publish time — confirm at session 1
- Whether to add a `--dry-run` flag to the translation script (probably yes; trivial to add)

---

## 16. Future iterations (post-launch, not part of v5.3)

- **v5.4 (maybe):** Courtesy banner on English versions of translatable articles, pointing Spanish/Portuguese speakers to the toggle
- **v5.5+ (maybe):** Translation freshness check — flag mirrors whose source article changed after translation
- **Post-tournament:** Extend bilingual to site-wide surfaces if Spanish/Portuguese traffic demand warrants it
- **Post-tournament:** Consider French (France/Senegal/Morocco/Côte d'Ivoire) if there's a demonstrable acquisition strategy for that audience
