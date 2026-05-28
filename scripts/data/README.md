# Roster data — v6.5 Squad fills

This directory holds the per-federation roster JSONs that `scripts/build_team_pages_v65.py`
reads to populate the Squad panel on each team profile page. Each JSON drives one team page's
Squad tab end-to-end: 26-row table, captain marker, footnote with coach + announcement date.

## What goes here

One file per federation, named `v65_<team-slug>.json` where the slug matches the filename
in `/teams/`. Example: `v65_switzerland.json` drives `/teams/switzerland.html`. Schema
documented in `v65_TEMPLATE.json` and in the `build_team_pages_v65.py` docstring; both
are the source of truth.

## Source priority for accurate rosters

When pulling a federation's 26-man squad, use this order (most authoritative first):

1. **Federation press release.** Every UEFA / CONMEBOL / CONCACAF / AFC / CAF / OFC federation
   posts the final squad on their own site. Search "<federation acronym> 2026 World Cup squad"
   (e.g., "SFV", "DFB", "Canada Soccer", "FIFA"). These are the canonical source for
   name spelling, age, and club assignments at the moment of announcement.
2. **Wikipedia's "2026 FIFA World Cup squads" aggregator** at
   <https://en.wikipedia.org/wiki/2026_FIFA_World_Cup_squads>. Tracks every confirmed
   squad with shirt number, position, DOB, caps, and club. **Note:** the static-HTML
   fetch returns only table headers — to capture the populated tables, view the page in
   a browser or use a JavaScript-rendering scraper.
3. **ESPN's consolidated squad list page** —
   <https://www.espn.com/soccer/story/_/id/48757621/2026-world-cup-squad-lists-players-announced-all-48-teams>
   keeps a running list of announcements.
4. **beIN Sports / Yahoo Sports / The Athletic** — useful for cross-checking captain
   designations and any late substitutions (FIFA permits replacements up to 24 hours
   before a team's first match).

Always cross-reference at least two of the above before saving a roster. Add the URLs to
the `cross_check_urls` array in the JSON so future-you can re-verify quickly.

## Filling out a roster JSON

1. Copy `v65_TEMPLATE.json` to `v65_<team-slug>.json`.
2. Strip every `_comment_` and `_*_help_` key — those are documentation only and would not
   cause errors but bloat the file.
3. Set `team_slug`, `coach`, `announcement_date` (ISO date), `source_url` (primary), and
   optionally `cross_check_urls` (array).
4. Populate the `players` array with 23-26 entries. Conventional order is GK / DF / MF / FW
   (matching FIFA's published squad lists) but the script does not enforce ordering.
5. Exactly one player gets `"captain": true`. Others can omit the key or set it to `false`.
6. Position codes are FIFA convention: `GK`, `DF`, `MF`, `FW`.
7. Ages are integers (computed as age on 2026-06-11, the tournament's first day).
8. Player names use the exact diacritics the federation publishes (e.g., `Granit Xhaka`,
   `Manuel Akanji`, `Granit Hadžibegić`). Club names use the federation's convention.

## Running the script

One federation:

```
cd "/Users/danielstephenson/Documents/Claude/Projects/World Cup 2026"
python3 scripts/build_team_pages_v65.py scripts/data/v65_switzerland.json
```

A whole group at once (every JSON for the group):

```
python3 scripts/build_team_pages_v65.py scripts/data/v65_group_b/*.json
```

Dry-run (validates JSONs and previews patches without writing):

```
python3 scripts/build_team_pages_v65.py --dry-run scripts/data/v65_switzerland.json
```

The script is idempotent — re-running against an already-populated team page overwrites
the Squad panel cleanly. The v6.6 FIFA-official June 2 sweep will use the exact same
script with updated JSONs.

## Validation after each run

After patching, sanity-check the team page:

```
# Inline scripts still parse:
node --check <(grep -oP '(?<=<script>).*?(?=</script>)' teams/switzerland.html | head -1)

# Squad table has 9 cells per row (4 left + divider + 4 right):
grep -c '<tr>' teams/switzerland.html

# Captain marker present:
grep -c '(C)</td>' teams/switzerland.html   # Should print 1

# v6.5 marker present:
grep 'v6.5 squad populated' teams/switzerland.html
```

Open the team page in Chrome and visually confirm:

- Squad tab loads and the table renders.
- Pos / Player / Age / Club hug the left margin.
- G / A | Y / R sit tight on the right with the secondary dashed border-left on Y.
- Captain row has "(C)" suffix on the Player cell.
- Footnote shows the coach's name + announcement date.
- Tab switching to Schedule / Articles / Fun Facts still works.

## Version cadence

- `v6.5` (May 26, 2026) — infrastructure release: script + schema + this README. No
  team pages populated yet.
- `v6.5.x` (rolling) — each federation populated as its roster JSON is verified. Likely
  cadence: one federation per PATCH bump, or one group bundled per PATCH bump if
  research can batch cleanly.
- `v6.6` (June 2-3, 2026) — FIFA's official squad-list publication. Sweep all 48 teams
  against the official list; re-run the script with updated JSONs to reconcile any
  federation-vs-FIFA discrepancies.

## Notes

- Group A teams are NOT in this directory's scope. Korea Republic was populated in v6.4
  via the v6.4 script (`scripts/build_team_pages_v64.py`). Mexico / Czechia / South Africa
  keep their v6.3 federation-announcement-context placeholder until their squads land,
  then v6.5.x patches via this script will overwrite them with the populated table.
- The script's regex matches both the v6.4 placeholder Squad panel AND an already-
  populated v6.5 Squad panel, so re-runs against a populated page work cleanly.
- Player counts outside 23-26 (FIFA's allowed range) cause the script to abort the
  entire run for that federation.
