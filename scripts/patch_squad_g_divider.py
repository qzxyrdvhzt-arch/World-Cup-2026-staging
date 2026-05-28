#!/usr/bin/env python3
"""
patch_squad_g_divider.py — add a dashed divider before the G column on the
populated team-page Squad tables (v7.1 review follow-up).

The Squad stat block is Pos|Player|Age|Club | (col-divider) | G A | Y R, where
the Y column already carries `border-left:1px dashed var(--rule)` to split the
"points" (G/A) from the "cards" (Y/R). Chloe asked for a matching dashed line
immediately before G so the whole stats block has a symmetric leading divider.

Two edits per populated page:
  1. Header G <th>: append border-left dashed to its inline style.
  2. Body G <td> (one per player row): the G stat cell is byte-identical to the
     A and R cells, so it can't be matched by its own string. It is targeted
     positionally as the first stat <td> immediately after the col-divider
     <td>, then border-left dashed is inserted into its style.

Idempotent: after the edit the G cell carries border-left, so the no-border
pattern no longer matches and a re-run is a clean no-op. Preliminary pages have
no roster table and are skipped (NOMATCH, not a failure).

Usage:
    cd "/Users/danielstephenson/Documents/Claude/Projects/World Cup 2026"
    python3 scripts/patch_squad_g_divider.py --dry-run
    python3 scripts/patch_squad_g_divider.py
"""

import argparse
import glob
import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEAMS_DIR = os.path.join(REPO_ROOT, "teams")

DASH = "border-left:1px dashed var(--rule)"

# Header G cell (after the v7.1 width widen it reads width:5.2rem">G</th>).
HDR_OLD = '<th style="text-align:center;width:5.2rem">G</th>'
HDR_NEW = '<th style="text-align:center;width:5.2rem;' + DASH + '">G</th>'

# Body G cell = the first stat <td> immediately after the col-divider <td>.
BODY_RE = re.compile(
    r'(<td class="col-divider"[^>]*></td>\s*)'
    r'<td style="text-align:center;color:var\(--ink-muted\)">0</td>'
)
BODY_REPL = (
    r'\1<td style="text-align:center;color:var(--ink-muted);' + DASH + r'">0</td>'
)


def patch_file(path, dry_run):
    with open(path, encoding="utf-8") as f:
        src = f.read()

    # Already done? (header already has the divider)
    header_done = HDR_NEW in src
    has_header = HDR_OLD in src
    body_hits = len(BODY_RE.findall(src))

    if not has_header and not body_hits:
        if header_done:
            return ("DONE", "already has G divider")
        return ("NOMATCH", "no roster stat-header table (preliminary page)")

    out = src.replace(HDR_OLD, HDR_NEW)
    out = BODY_RE.sub(BODY_REPL, out)

    if out == src:
        return ("DONE", "no change")
    if not dry_run:
        with open(path, "w", encoding="utf-8") as f:
            f.write(out)
    n_hdr = 1 if has_header else 0
    return ("OK" if not dry_run else "DRY", f"header x{n_hdr}, body x{body_hits}")


def main():
    ap = argparse.ArgumentParser(description="Add dashed divider before G column.")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("files", nargs="*")
    args = ap.parse_args()

    paths = args.files or sorted(glob.glob(os.path.join(TEAMS_DIR, "*.html")))
    print(f"Squad G-divider ({'dry-run' if args.dry_run else 'write'})\n"
          f"Working in: {TEAMS_DIR}\n")

    n = {"OK": 0, "DRY": 0, "DONE": 0, "NOMATCH": 0}
    for p in paths:
        status, msg = patch_file(p, args.dry_run)
        n[status] = n.get(status, 0) + 1
        if status in ("OK", "DRY"):
            print(f"  {status:4s} {os.path.basename(p):28s} {msg}")

    print(f"\nPatched: {n['OK']}  Dry: {n['DRY']}  Already/none: "
          f"{n['DONE'] + n['NOMATCH']}  (Total: {len(paths)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
