#!/usr/bin/env python3
"""
patch_v657_title_colon.py - swap brand/descriptor comma to colon in title-context tags.

The v6.5.6 em-dash scrub replaced the original " - " title separator with ", "
(comma-space). For the title family of tags (<title>, og:title, twitter:title)
and the masthead aria-label, a colon reads cleaner than comma-comma-comma-comma.

Five literal swaps:
  1. "2026 FIFA World Cup, Live Coverage" -> "2026 FIFA World Cup: Live Coverage"
     (main HTML <title> + og:title + twitter:title, 3 hits)
  2. "at the 2026 FIFA World Cup, Squad" -> "at the 2026 FIFA World Cup: Squad"
     (48 team pages, 3 hits each = 144)
  3. "Privacy Policy, Copa 2026" -> "Privacy Policy: Copa 2026"
     (legal/privacy.html, 3 hits)
  4. "Cookie Notice, Copa 2026" -> "Cookie Notice: Copa 2026"
     (legal/cookies.html, 3 hits)
  5. 'aria-label="Copa 2026, Home"' -> 'aria-label="Copa 2026: Home"'
     (every page with the brand link: 1 + 48 + 16 + 1 + 61 + 2 = 129)

Stadium pages are SKIPPED for the title swap because they already use the
midpoint dot separator: "MetLife Stadium . 2026 World Cup Host Venue". They
DO carry the aria-label, so swap 5 still applies.

Library article titles are SKIPPED for the title swap because they are full
editorial sentences (commas inside prose, not brand/descriptor separators).
They DO carry the aria-label, so swap 5 still applies.

Idempotent: after replacement the original comma pattern is gone, so re-running
finds zero hits.

Usage:
  python3 scripts/patch_v657_title_colon.py --dry-run
  python3 scripts/patch_v657_title_colon.py
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import List, Tuple

# (description, find, replace, applies-everywhere?)
SWAPS: List[Tuple[str, str, str]] = [
    ("main-title",     "2026 FIFA World Cup, Live Coverage",   "2026 FIFA World Cup: Live Coverage"),
    ("team-title",     "at the 2026 FIFA World Cup, Squad",    "at the 2026 FIFA World Cup: Squad"),
    ("legal-privacy",  "Privacy Policy, Copa 2026",            "Privacy Policy: Copa 2026"),
    ("legal-cookies",  "Cookie Notice, Copa 2026",             "Cookie Notice: Copa 2026"),
    ("aria-home",      'aria-label="Copa 2026, Home"',         'aria-label="Copa 2026: Home"'),
]


def collect_targets(root: Path) -> List[Path]:
    targets: List[Path] = []
    main = root / "world_cup_v6.5.7.html"
    if main.exists():
        targets.append(main)
    for pattern in (
        "teams/*.html",
        "stadiums/*.html",
        "articles/*.html",
        "library/articles/*.html",
        "legal/privacy.html",
        "legal/cookies.html",
    ):
        for p in sorted(root.glob(pattern)):
            targets.append(p)
    return targets


def patch_file(text: str) -> Tuple[str, dict]:
    """Apply all swaps. Return (new_text, {swap_id: count})."""
    counts = {sid: 0 for sid, _, _ in SWAPS}
    for sid, find, repl in SWAPS:
        c = text.count(find)
        if c:
            text = text.replace(find, repl)
            counts[sid] += c
    return text, counts


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--root", default=".")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    targets = collect_targets(root)
    mode = "DRY-RUN" if args.dry_run else "WRITE"
    print(f"[{mode}] title-colon swap across {len(targets)} files under {root}")
    print()

    grand = {sid: 0 for sid, _, _ in SWAPS}
    files_touched = 0
    for path in targets:
        original = path.read_text(encoding="utf-8")
        new, counts = patch_file(original)
        total_for_file = sum(counts.values())
        if total_for_file == 0:
            continue
        files_touched += 1
        for sid, c in counts.items():
            grand[sid] += c
        rel = path.relative_to(root)
        detail = " ".join(f"{sid}={c}" for sid, c in counts.items() if c)
        print(f"  {total_for_file:>3} swap(s) in {rel}  ({detail})")
        if not args.dry_run:
            path.write_text(new, encoding="utf-8")

    print()
    print(f"[{mode}] per-swap totals:")
    for sid, _, _ in SWAPS:
        print(f"  {sid}: {grand[sid]}")
    print(f"[{mode}] grand total: {sum(grand.values())} swaps across {files_touched} file(s)")
    if args.dry_run:
        print("(re-run without --dry-run to apply)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
