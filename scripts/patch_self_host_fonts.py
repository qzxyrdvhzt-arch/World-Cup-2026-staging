#!/usr/bin/env python3
"""
patch_self_host_fonts.py — swap the Google Fonts <link> for the self-hosted
assets/fonts/fonts.css across all live surfaces. (Sprint 20 font self-host,
step 2 of 2 — run AFTER scripts/fetch_self_host_fonts.sh has produced
assets/fonts/fonts.css + the woff2 files.)

For each surface it:
  - removes the two <link rel="preconnect" …fonts.googleapis/gstatic…> lines,
  - replaces the <link …fonts.googleapis.com/css2…> stylesheet with
    <link rel="stylesheet" href="{PREFIX}assets/fonts/fonts.css" />,
  where PREFIX is the correct number of ../ for that file's depth so the
  relative path resolves under file:// review AND on the served domain.

Frozen-baseline-safe: it patches index.html + all sub-pages and ONLY the one
working version HTML you pass with --main. It never touches the other
world_cup_v*.html frozen baselines. Idempotent: a file with no
fonts.googleapis.com reference is skipped.

Usage:
    cd "/Users/danielstephenson/Documents/Claude/Projects/World Cup 2026"
    python3 scripts/patch_self_host_fonts.py --main world_cup_v7.2.html --dry-run
    python3 scripts/patch_self_host_fonts.py --main world_cup_v7.2.html
"""

import argparse
import glob
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PRECONNECT_RE = re.compile(
    r'[ \t]*<link\b[^>]*fonts\.g(?:oogleapis|static)\.com[^>]*\brel="preconnect"[^>]*>\s*\n'
    r'|[ \t]*<link\b[^>]*\brel="preconnect"[^>]*fonts\.g(?:oogleapis|static)\.com[^>]*>\s*\n'
)
CSS2_RE = re.compile(r'<link\b[^>]*fonts\.googleapis\.com/css2[^>]*>')


def prefix_for(rel_path):
    """Number of ../ for a file at rel_path (relative to repo root)."""
    depth = rel_path.replace(os.sep, "/").count("/")
    return "../" * depth


def patch(path, dry):
    rel = os.path.relpath(path, REPO)
    with open(path, encoding="utf-8") as f:
        src = f.read()
    if "fonts.googleapis.com" not in src:
        return ("SKIP", "no Google Fonts link")
    prefix = prefix_for(rel)
    local = '<link rel="stylesheet" href="%sassets/fonts/fonts.css" />' % prefix
    out = PRECONNECT_RE.sub("", src)
    n = len(CSS2_RE.findall(out))
    out = CSS2_RE.sub(local, out)
    if n == 0:
        return ("FAIL", "preconnect found but no css2 stylesheet link")
    if out == src:
        return ("SKIP", "no change")
    if not dry:
        with open(path, "w", encoding="utf-8") as f:
            f.write(out)
    return ("OK" if not dry else "DRY", f"{prefix or './'} (css2 x{n})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--main", required=True,
                    help="The working version HTML to patch (e.g. world_cup_v7.2.html). "
                         "Other world_cup_v*.html frozen baselines are never touched.")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    main_path = os.path.join(REPO, args.main)
    if not os.path.isfile(main_path):
        sys.exit(f"--main file not found: {args.main}")

    targets = [main_path, os.path.join(REPO, "index.html")]
    for pat in ("teams/*.html", "stadiums/*.html", "articles/*.html",
                "library/articles/*.html", "legal/*.html"):
        targets += sorted(glob.glob(os.path.join(REPO, pat)))

    print(f"Font self-host swap ({'dry-run' if args.dry_run else 'write'})  "
          f"main={args.main}\n")
    n = {"OK": 0, "DRY": 0, "SKIP": 0, "FAIL": 0}
    for p in targets:
        status, msg = patch(p, args.dry_run)
        n[status] += 1
        if status in ("OK", "DRY", "FAIL"):
            print(f"  {status:4s} {os.path.relpath(p, REPO):34s} {msg}")
    print(f"\nPatched: {n['OK']}  Dry: {n['DRY']}  Skipped: {n['SKIP']}  Failed: {n['FAIL']}")
    return 1 if n["FAIL"] else 0


if __name__ == "__main__":
    sys.exit(main())
