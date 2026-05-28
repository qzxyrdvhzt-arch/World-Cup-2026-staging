#!/usr/bin/env python3
"""
patch_v656_emdash_scrub.py — sitewide em-dash scrub (v6.5.6).

Replaces prose em-dashes (U+2014 surrounded by ASCII spaces on both sides)
with comma-space across HTML body text. Skips em-dashes inside:
  - HTML comments  (<!-- ... -->)
  - <script> blocks
  - <style> blocks

Standalone em-dashes (no surrounding spaces, e.g. <span class="name">—</span>
placeholders in the scorebug or bracket UI) are preserved by design — they
are typographic placeholders meaning "no data yet", not prose punctuation.

En-dashes (U+2013, used in score ranges like 4–1) are preserved.

Rationale: [[writing-style-no-ai-tells]] flags em-dashes as an AI tell.
Queued from v6.5.1 changelog: "Em-dashes carried over from the source as-is
— a sitewide em-dash scrub per [[writing-style-no-ai-tells]] is queued as a
separate PATCH follow-up."

Idempotent: re-running on a scrubbed file produces zero changes, because
the replaced text no longer matches the " — " pattern.

Targets (collected at runtime, no hardcoded list):
  - world_cup_v6.5.6.html (main HTML)
  - teams/*.html          (48 team pages)
  - stadiums/*.html       (16 stadium detail pages)
  - articles/*.html       (live articles — currently just group-a-preview)
  - library/articles/*.html (61 parked articles)
  - legal/privacy.html, legal/cookies.html

Usage:
  python3 scripts/patch_v656_emdash_scrub.py --dry-run    # preview counts
  python3 scripts/patch_v656_emdash_scrub.py              # write changes
"""

from __future__ import annotations

import argparse
import glob
import os
import re
import sys
from pathlib import Path
from typing import List, Tuple

EMDASH = "—"  # —
ENDASH = "–"  # –  (kept untouched, here for documentation)

# Match space-emdash-space (ASCII spaces only). Replaced with ", ".
PROSE_PATTERN = re.compile(r" — ")
PROSE_REPLACEMENT = ", "


def scrub_text_segment(segment: str) -> Tuple[str, int]:
    """Replace ' — ' with ', ' in a body-text segment. Returns (new, count)."""
    new, n = PROSE_PATTERN.subn(PROSE_REPLACEMENT, segment)
    return new, n


def scrub_html(html: str) -> Tuple[str, int]:
    """Walk the HTML, scrubbing prose em-dashes outside protected regions.

    Protected regions: <!-- ... -->, <script>...</script>, <style>...</style>.
    Returns (new_html, replacement_count).
    """
    out: List[str] = []
    total = 0
    i = 0
    n = len(html)

    while i < n:
        # Find the next protected-region opener (whichever comes first).
        candidates = []
        # HTML comment opener
        c = html.find("<!--", i)
        if c != -1:
            candidates.append((c, "comment"))
        # <script>...</script>  (any attributes)
        m = re.search(r"<script\b[^>]*>", html[i:], flags=re.IGNORECASE)
        if m:
            candidates.append((i + m.start(), "script", m.end() - m.start()))
        # <style>...</style>
        m = re.search(r"<style\b[^>]*>", html[i:], flags=re.IGNORECASE)
        if m:
            candidates.append((i + m.start(), "style", m.end() - m.start()))

        if not candidates:
            # No more protected regions — scrub remainder and bail.
            scrubbed, k = scrub_text_segment(html[i:])
            out.append(scrubbed)
            total += k
            break

        # Pick the earliest opener.
        candidates.sort(key=lambda t: t[0])
        first = candidates[0]
        pos = first[0]
        kind = first[1]

        # Scrub the text segment from i up to pos.
        if pos > i:
            scrubbed, k = scrub_text_segment(html[i:pos])
            out.append(scrubbed)
            total += k

        # Append the protected region untouched and advance past it.
        if kind == "comment":
            close = html.find("-->", pos + 4)
            if close == -1:
                # Unterminated comment — append rest as-is and stop.
                out.append(html[pos:])
                break
            out.append(html[pos:close + 3])
            i = close + 3
        elif kind == "script":
            open_len = first[2]
            close_m = re.search(r"</script\s*>", html[pos + open_len:], flags=re.IGNORECASE)
            if not close_m:
                out.append(html[pos:])
                break
            end = pos + open_len + close_m.end()
            out.append(html[pos:end])
            i = end
        elif kind == "style":
            open_len = first[2]
            close_m = re.search(r"</style\s*>", html[pos + open_len:], flags=re.IGNORECASE)
            if not close_m:
                out.append(html[pos:])
                break
            end = pos + open_len + close_m.end()
            out.append(html[pos:end])
            i = end

    return "".join(out), total


def collect_targets(root: Path) -> List[Path]:
    """Return the ordered list of HTML files in scope."""
    targets: List[Path] = []
    main = root / "world_cup_v6.5.6.html"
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


def main() -> int:
    parser = argparse.ArgumentParser(description="Scrub prose em-dashes from HTML body text.")
    parser.add_argument("--dry-run", action="store_true", help="Report changes without writing.")
    parser.add_argument("--root", default=".", help="Repo root (default: cwd).")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    targets = collect_targets(root)
    if not targets:
        print(f"No target HTML files found under {root}", file=sys.stderr)
        return 1

    mode = "DRY-RUN" if args.dry_run else "WRITE"
    print(f"[{mode}] scrubbing prose em-dashes across {len(targets)} files under {root}")
    print()

    grand_total = 0
    files_touched = 0
    for path in targets:
        try:
            original = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            print(f"  SKIP (non-utf8): {path.relative_to(root)}")
            continue
        new, count = scrub_html(original)
        if count == 0:
            continue
        files_touched += 1
        grand_total += count
        rel = path.relative_to(root)
        print(f"  {count:>4} replacement(s) in {rel}")
        if not args.dry_run:
            path.write_text(new, encoding="utf-8")

    print()
    print(f"[{mode}] total: {grand_total} replacements across {files_touched} file(s)")
    if args.dry_run:
        print("(re-run without --dry-run to apply)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
