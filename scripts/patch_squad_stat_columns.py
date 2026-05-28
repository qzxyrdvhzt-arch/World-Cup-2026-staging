#!/usr/bin/env python3
"""
patch_squad_stat_columns.py — widen the G/A/Y/R stat columns on populated
team-page Squad tables (Sprint 20, idea #3).

Background
----------
The v6.4/v6.5 Squad roster table lays out:

    Pos | Player | Age | Club | (divider) | G | A | Y | R

The four left content columns are width:1% white-space:nowrap (they hug
their content at the left margin). The single `col-divider` cell carries
no width, so it absorbs all leftover horizontal slack on the width:100%
table — which shoves the four stat columns (each width:2.6rem) hard against
the right edge, cramped and visually unbalanced.

Idea #3 (Chloe, 2026-05-28): double the stat-column width and pull the
cluster closer to centre. Because the divider stays the slack-absorber,
widening each stat column from 2.6rem to STAT_WIDTH grows the G/A/Y/R block
leftward toward the table centre while it stays right-anchored — a pure-CSS
change, no structural edits to the rows, no added/removed cells.

This operates on the CURRENT (v7.0.1) Squad markup. It does NOT regenerate
the panel via build_team_pages_v65.py, which is stale relative to v7.0.1
(that script still emits the stripped deck + coach-in-legend and would
revert the v7.0.1 Squad polish). It only rewrites the four stat-header
`width:` values in place, so it composes cleanly with the v7.0.1 state.

Idempotent: re-running finds the widened value already present and reports
no-change. Preliminary (un-populated) team pages have no roster table and
are skipped with a NOMATCH report — not a failure.

Usage
-----
    cd "/Users/danielstephenson/Documents/Claude/Projects/World Cup 2026"

    # dry run across all team pages
    python3 scripts/patch_squad_stat_columns.py --dry-run

    # real run (default width 5.2rem = double the 2.6rem baseline)
    python3 scripts/patch_squad_stat_columns.py

    # retune the width in one place
    python3 scripts/patch_squad_stat_columns.py --width 4rem
"""

import argparse
import glob
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEAMS_DIR = os.path.join(REPO_ROOT, "teams")

OLD_WIDTH = "2.6rem"

# The exact four stat-header cells in the v7.0.1 Squad thead. Each tuple is
# (search fragment, the part after `width:OLD_WIDTH` that disambiguates it).
# We rebuild the full old/new strings from OLD_WIDTH + the new width so the
# script stays a literal, unambiguous find/replace (no regex surprises).
STAT_HEADER_TAILS = (
    '">G</th>',                                      # G
    '">A</th>',                                      # A
    ';border-left:1px dashed var(--rule)">Y</th>',   # Y (carries the subdivider)
    '">R</th>',                                      # R
)
HEADER_PREFIX = '<th style="text-align:center;width:'


def build_pairs(new_width):
    """Return list of (old_string, new_string) literal replacements."""
    pairs = []
    for tail in STAT_HEADER_TAILS:
        old = f"{HEADER_PREFIX}{OLD_WIDTH}{tail}"
        new = f"{HEADER_PREFIX}{new_width}{tail}"
        pairs.append((old, new))
    return pairs


def patch_file(path, pairs, new_width, dry_run):
    with open(path, encoding="utf-8") as f:
        src = f.read()

    # Already widened?
    already = all(
        f"{HEADER_PREFIX}{new_width}{tail}" in src for tail in STAT_HEADER_TAILS
    )
    has_old = any(old in src for old, _ in pairs)

    if not has_old and already:
        return ("DONE", "already widened")
    if not has_old and not already:
        return ("NOMATCH", "no roster stat-header table (preliminary page)")

    out = src
    replaced = 0
    for old, new in pairs:
        cnt = out.count(old)
        if cnt:
            out = out.replace(old, new)
            replaced += cnt

    if replaced != len(pairs):
        # Partial match means the markup drifted — refuse rather than half-write.
        return ("FAIL", f"expected {len(pairs)} stat headers, replaced {replaced}")

    if out == src:
        return ("DONE", "no change")

    if not dry_run:
        with open(path, "w", encoding="utf-8") as f:
            f.write(out)
    return ("OK" if not dry_run else "DRY", f"{replaced} stat columns -> {new_width}")


def main():
    ap = argparse.ArgumentParser(description="Widen Squad stat columns (idea #3).")
    ap.add_argument("--width", default="5.2rem",
                    help="New stat-column width (default 5.2rem = double 2.6rem).")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("files", nargs="*",
                    help="Specific team-page files (default: all teams/*.html).")
    args = ap.parse_args()

    paths = args.files or sorted(glob.glob(os.path.join(TEAMS_DIR, "*.html")))
    pairs = build_pairs(args.width)

    print(f"Squad stat-column widen ({'dry-run' if args.dry_run else 'write'}) "
          f"-> {args.width}\nWorking in: {TEAMS_DIR}\n")

    n = {"OK": 0, "DRY": 0, "DONE": 0, "NOMATCH": 0, "FAIL": 0}
    for p in paths:
        status, msg = patch_file(p, pairs, args.width, args.dry_run)
        n[status] += 1
        tag = {"OK": "OK  ", "DRY": "DRY ", "DONE": "==  ",
               "NOMATCH": "--  ", "FAIL": "FAIL"}[status]
        if status in ("OK", "DRY", "FAIL"):
            print(f"  {tag} {os.path.basename(p):28s} {msg}")

    print(f"\nPatched: {n['OK']}  Dry: {n['DRY']}  Already/none: "
          f"{n['DONE'] + n['NOMATCH']}  Failed: {n['FAIL']}  (Total: {len(paths)})")
    return 1 if n["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
