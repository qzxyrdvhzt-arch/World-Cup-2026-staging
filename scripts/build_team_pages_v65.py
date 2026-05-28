#!/usr/bin/env python3
"""
build_team_pages_v65.py - v6.5 Squad-panel roster fill.

Closes the data half of Sprint 8 (Team Page Roster Data & Wiring) one
federation at a time. The structural / layout half shipped in v6.4 (tab
consolidation across all 48 team pages) and v6.4.1-v6.4.4 (Korea Republic
Squad table refinements). This script takes that v6.4 Squad-panel shell
and replaces the v6.5-pending placeholder card on a non-Group-A team
page with a populated 8-data-column merged table:

    Pos  Player  Age  Club  | divider |  G  A | Y  R

Stats columns (G / A / Y / R) seed at zero pre-kickoff and update from
ESPN once the team plays its first match. Captain rows take a "(C)"
suffix on the Player cell. The 1-cell divider in the middle absorbs
leftover horizontal stretch as a dashed gap; the Y column carries a
secondary dashed border-left so the four stats columns read as G/A
"points" on the left half and Y/R "cards" on the right half. This
layout is byte-for-byte the v6.4.4 spec already populated for Korea
Republic — re-uses the same CSS rules and the same column structure.

The script is intentionally idempotent and wave-aware:

  - Re-running against an already-populated team page overwrites the
    Squad panel cleanly. Useful for v6.6's FIFA-official June 2 sweep
    when a Wave 1 roster needs reconciliation against the official
    list.
  - Marker-checked. A `<!-- v6.5 squad populated · {team_slug} · {date} -->`
    comment lands at the top of the patched Squad panel so a Read pass
    on the file confirms what version of the data is there.
  - Aborts on data integrity issues (missing slug, row count outside
    FIFA's 23-26 range, missing required field, file not found, panel
    pattern not found). Never partial-writes.

Usage (one federation at a time):

    cd "/Users/danielstephenson/Documents/Claude/Projects/World Cup 2026"
    python3 scripts/build_team_pages_v65.py scripts/data/v65_switzerland.json

Usage (a whole group, by passing every roster JSON in the group):

    python3 scripts/build_team_pages_v65.py scripts/data/v65_group_b/*.json

Dry run (no file writes, print what would change):

    python3 scripts/build_team_pages_v65.py --dry-run scripts/data/v65_switzerland.json

Roster JSON schema (see scripts/data/v65_TEMPLATE.json for a working example):

    {
      "team_slug": "switzerland",            // matches /teams/{slug}.html filename
      "coach": "Murat Yakin",
      "announcement_date": "2026-05-20",     // ISO date of federation announcement
      "source_url": "https://...",           // primary source (federation press release)
      "cross_check_urls": [                  // optional: outlets used to verify
        "https://en.wikipedia.org/wiki/2026_FIFA_World_Cup_squads",
        "https://www.beinsports.com/..."
      ],
      "players": [
        {
          "pos": "GK",                       // GK / DF / MF / FW (FIFA convention)
          "name": "Gregor Kobel",            // exact spelling incl. diacritics
          "age": 28,                         // integer, age as of 2026-06-11 (FIFA's age cutoff)
          "club": "Borussia Dortmund",       // most recent competitive club
          "captain": false                   // omit or false for all but the captain
        },
        ... 22-25 more players ...
      ]
    }

Player count must be 23-26 (FIFA submission allows 23-26 per federation).
Exactly one player must have `captain: true`.
"""

import argparse
import glob
import json
import os
import re
import sys
from datetime import date

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEAMS_DIR = os.path.join(REPO_ROOT, "teams")
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# -----------------------------------------------------------------------------
# Roster JSON validation
# -----------------------------------------------------------------------------

REQUIRED_TOP_FIELDS = ("team_slug", "coach", "announcement_date", "source_url", "players")
REQUIRED_PLAYER_FIELDS = ("pos", "name", "age", "club")
ALLOWED_POSITIONS = {"GK", "DF", "MF", "FW"}
MIN_SQUAD = 23
MAX_SQUAD = 26


def validate_roster(roster, json_path):
    """Raise ValueError on any data integrity issue."""
    for field in REQUIRED_TOP_FIELDS:
        if field not in roster:
            raise ValueError(f"{json_path}: missing top-level field '{field}'")

    if not isinstance(roster["players"], list):
        raise ValueError(f"{json_path}: 'players' must be a list")

    n = len(roster["players"])
    if n < MIN_SQUAD or n > MAX_SQUAD:
        raise ValueError(
            f"{json_path}: squad has {n} players; FIFA requires {MIN_SQUAD}-{MAX_SQUAD}"
        )

    captains = 0
    for i, p in enumerate(roster["players"], 1):
        for field in REQUIRED_PLAYER_FIELDS:
            if field not in p:
                raise ValueError(f"{json_path}: player #{i} missing field '{field}'")
        if p["pos"] not in ALLOWED_POSITIONS:
            raise ValueError(
                f"{json_path}: player #{i} ({p['name']}) has invalid pos '{p['pos']}'; "
                f"must be one of {sorted(ALLOWED_POSITIONS)}"
            )
        # Age may be an integer (15-50) OR the em-dash "—" (Korea Republic
        # scaffold-first pattern, settled 2026-05-26). Integer ages get
        # validated against a plausibility range; em-dash placeholder
        # renders verbatim in the panel cell and is filled in a future
        # PATCH bump when verified DOB data is sourced.
        if isinstance(p["age"], int):
            if not (15 <= p["age"] <= 50):
                raise ValueError(
                    f"{json_path}: player #{i} ({p['name']}) has implausible age {p['age']}"
                )
        elif p["age"] == "—":
            pass  # em-dash placeholder is OK
        else:
            raise ValueError(
                f"{json_path}: player #{i} ({p['name']}) has age {p['age']!r}; "
                f"must be an integer 15-50 or the em-dash placeholder \"—\""
            )
        if p.get("captain"):
            captains += 1

    if captains != 1:
        raise ValueError(
            f"{json_path}: must have exactly one captain (found {captains})"
        )

    # team_slug must map to an existing team page
    page_path = os.path.join(TEAMS_DIR, f"{roster['team_slug']}.html")
    if not os.path.isfile(page_path):
        raise ValueError(
            f"{json_path}: team_slug '{roster['team_slug']}' has no matching "
            f"team page at {page_path}"
        )

    return page_path


# -----------------------------------------------------------------------------
# Squad panel HTML builder
# -----------------------------------------------------------------------------

def build_populated_squad_panel(roster):
    """Build the new Squad panel HTML (replaces the v6.5-pending placeholder).

    Layout per v6.4.4 spec:
        Pos | Player | Age | Club | (divider) | G | A | (subdivider) Y | R

    - Pos / Player / Age / Club: text-align:left, width:1%, white-space:nowrap
      so all four left-side columns hug content width and bunch tight at the
      table's left margin.
    - Divider <th>/<td>: no fixed width, dashed left border on body rows;
      absorbs leftover horizontal stretch.
    - G / A / Y / R: text-align:center, width:2.6rem each. Y carries a
      dashed border-left as the secondary subdivider so G/A read as points
      and Y/R read as cards.
    - Captain marked with "(C)" suffix on the Player cell.
    - Stats columns seed at 0; live tournament numbers populate from ESPN.
    """
    lines = []
    today = date.today().isoformat()
    lines.append(
        f'    <!-- v6.5 squad populated · {roster["team_slug"]} · '
        f'announced {roster["announcement_date"]} · patched {today} -->'
    )
    lines.append('    <!-- Squad (v6.4 merged from former Rosters + Stats; v6.5 populated) -->')
    lines.append('    <section class="tab-panel" data-panel="squad">')
    lines.append('      <div class="panel-head">')
    lines.append('        <h2>Squad</h2>')
    lines.append(
        '        <p class="deck">The 26-man squad named for the 2026 World Cup. '
        'Tournament stats reset to zero pre-kickoff; ESPN-driven updates land '
        'after each match.</p>'
    )
    lines.append('      </div>')
    lines.append('      <div class="wc-standings-wrap" style="margin-top:1.25rem">')
    lines.append('        <table class="wc-standings roster-table">')
    lines.append('          <thead>')
    lines.append('            <tr>')
    lines.append('              <th style="text-align:left;width:1%;white-space:nowrap;padding-left:1.2rem">Pos</th>')
    lines.append('              <th style="text-align:left;width:1%;white-space:nowrap">Player</th>')
    lines.append('              <th style="text-align:left;width:1%;white-space:nowrap">Age</th>')
    lines.append('              <th style="text-align:left;width:1%;white-space:nowrap">Club</th>')
    lines.append('              <th class="col-divider" aria-hidden="true" style="border-bottom:1px solid var(--rule)"></th>')
    lines.append('              <th style="text-align:center;width:2.6rem">G</th>')
    lines.append('              <th style="text-align:center;width:2.6rem">A</th>')
    lines.append('              <th style="text-align:center;width:2.6rem;border-left:1px dashed var(--rule)">Y</th>')
    lines.append('              <th style="text-align:center;width:2.6rem">R</th>')
    lines.append('            </tr>')
    lines.append('          </thead>')
    lines.append('          <tbody>')
    for p in roster["players"]:
        pos = p["pos"]
        name = p["name"]
        age = p["age"]
        club = p["club"]
        captain_suffix = " (C)" if p.get("captain") else ""
        lines.append('            <tr>')
        lines.append(
            f'              <td style="text-align:left;width:1%;white-space:nowrap;'
            f'padding-left:1.2rem;font-weight:700;color:var(--ink-muted);'
            f'font-size:0.78rem">{pos}</td>'
        )
        lines.append(
            f'              <td style="text-align:left;width:1%;white-space:nowrap">'
            f'{name}{captain_suffix}</td>'
        )
        lines.append(
            f'              <td style="text-align:left;width:1%;white-space:nowrap;'
            f'color:var(--ink-muted)">{age}</td>'
        )
        lines.append(
            f'              <td style="text-align:left;width:1%;white-space:nowrap;'
            f'color:var(--ink-soft);font-size:0.86rem">{club}</td>'
        )
        lines.append(
            '              <td class="col-divider" aria-hidden="true" '
            'style="border-left:1px dashed var(--rule)"></td>'
        )
        # G, A (points group)
        lines.append('              <td style="text-align:center;color:var(--ink-muted)">0</td>')
        lines.append('              <td style="text-align:center;color:var(--ink-muted)">0</td>')
        # Y (subdivider), R (cards group)
        lines.append(
            '              <td style="text-align:center;color:var(--ink-muted);'
            'border-left:1px dashed var(--rule)">0</td>'
        )
        lines.append('              <td style="text-align:center;color:var(--ink-muted)">0</td>')
        lines.append('            </tr>')
    lines.append('          </tbody>')
    lines.append('        </table>')
    lines.append('      </div>')
    lines.append(
        '      <p class="tab-footnote" style="margin-top:1rem">'
        'Pos = Position, G = Goals, A = Assists, Y = Yellow cards, R = Red cards. '
        f'Captain marked (C). Coach: {roster["coach"]}. Squad announced '
        f'{roster["announcement_date"]}. Live tournament numbers populate from '
        'ESPN once the team plays its first match.</p>'
    )
    lines.append('    </section>')
    return '\n'.join(lines) + '\n'


# -----------------------------------------------------------------------------
# Panel replacement
# -----------------------------------------------------------------------------

# Matches the full v6.4 Squad panel block in a non-Group-A team page (Case C
# from build_team_pages_v64.py — placeholder card + pre-tournament profile).
# Also matches an already-populated v6.5 Squad panel so re-running cleanly
# overwrites.
SQUAD_PANEL_RE = re.compile(
    r'(?:    <!-- v6\.5 squad populated[^\n]*\n)?'
    r'    <!-- Squad \(v6\.4 merged from former Rosters \+ Stats[^>]*?\) -->\s*\n'
    r'    <section class="tab-panel" data-panel="squad">'
    r'.*?'
    r'</section>',
    re.DOTALL,
)


def patch_team_page(page_path, new_panel, dry_run=False):
    """Replace the Squad panel block in a team page file."""
    with open(page_path, encoding="utf-8") as f:
        src = f.read()

    m = SQUAD_PANEL_RE.search(src)
    if not m:
        return ("FAIL", f"Squad panel regex did not match in {os.path.basename(page_path)}")

    new_src = src[:m.start()] + new_panel.rstrip() + src[m.end():]

    if new_src == src:
        return ("NOCHANGE", f"{os.path.basename(page_path)}: panel content identical, no write")

    if dry_run:
        return ("DRY", f"{os.path.basename(page_path)}: would patch ({len(new_panel)} bytes new)")

    with open(page_path, 'w', encoding='utf-8') as f:
        f.write(new_src)
    return ("OK", f"{os.path.basename(page_path)}: patched ({len(new_panel)} bytes)")


# -----------------------------------------------------------------------------
# CLI
# -----------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(
        description="v6.5 Squad-panel roster fill (idempotent, JSON-driven).",
    )
    ap.add_argument(
        "roster_jsons",
        nargs="+",
        help="One or more roster JSON files (or shell globs). See "
             "scripts/data/v65_TEMPLATE.json for the schema.",
    )
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate JSONs and report what would be patched, but do not write.",
    )
    args = ap.parse_args()

    # Expand globs (in case the shell didn't)
    paths = []
    for p in args.roster_jsons:
        expanded = glob.glob(p)
        if expanded:
            paths.extend(sorted(expanded))
        elif os.path.isfile(p):
            paths.append(p)
        else:
            print(f"  WARN no match for {p}", file=sys.stderr)

    if not paths:
        print("No roster JSONs to process.", file=sys.stderr)
        return 2

    print(f"v6.5 Squad roster fill ({'dry-run' if args.dry_run else 'write'})")
    print(f"Working in: {TEAMS_DIR}\n")

    n_ok = 0
    n_dry = 0
    n_nochange = 0
    n_fail = 0

    for json_path in paths:
        try:
            with open(json_path, encoding="utf-8") as f:
                roster = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            print(f"  FAIL {os.path.basename(json_path):36s}  load error: {e}",
                  file=sys.stderr)
            n_fail += 1
            continue

        try:
            page_path = validate_roster(roster, json_path)
        except ValueError as e:
            print(f"  FAIL {os.path.basename(json_path):36s}  {e}", file=sys.stderr)
            n_fail += 1
            continue

        new_panel = build_populated_squad_panel(roster)
        status, msg = patch_team_page(page_path, new_panel, dry_run=args.dry_run)

        if status == "OK":
            n_ok += 1
            print(f"  OK   {os.path.basename(json_path):36s}  {msg}")
        elif status == "DRY":
            n_dry += 1
            print(f"  DRY  {os.path.basename(json_path):36s}  {msg}")
        elif status == "NOCHANGE":
            n_nochange += 1
            print(f"  ==   {os.path.basename(json_path):36s}  {msg}")
        else:
            n_fail += 1
            print(f"  FAIL {os.path.basename(json_path):36s}  {msg}", file=sys.stderr)

    print(
        f"\nPatched: {n_ok}  Dry: {n_dry}  No-change: {n_nochange}  "
        f"Failed: {n_fail}  (Total: {len(paths)})"
    )
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
