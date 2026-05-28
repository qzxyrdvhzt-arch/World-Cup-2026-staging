#!/usr/bin/env python3
"""
Replace the internal-language Squad empty-state placeholder on preliminary
team pages with reader-facing copy. The original two variants are:

  A. "Squad list arrives in v6.5.x once the federation confirms the final 26.
     FIFA submission deadline: June 1, 2026."  (17 files)
  B. "Squad data lands in v6.3.x once the federation confirms the final 26."
     (2 files)

Both reference internal version numbers and federation/FIFA process. Replace
each with the same external-facing sentence:

  "Final squad pending. The 26-man selection will appear here once announced."

Idempotent: re-running detects pages already carrying the new copy and is a
no-op. Doesn't touch any of the 29 populated team pages (their Squad tab
shows the roster table, not the empty-state placeholder).

Usage:
  python3 scripts/replace_squad_placeholder_copy.py --dry-run
  python3 scripts/replace_squad_placeholder_copy.py
"""
import argparse
import sys
from pathlib import Path

NEW_COPY = "Final squad pending. The 26-man selection will appear here once announced."

VARIANTS = [
    "Squad list arrives in v6.5.x once the federation confirms the final 26. "
    "FIFA submission deadline: June 1, 2026.",
    "Squad data lands in v6.3.x once the federation confirms the final 26.",
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    teams_dir = repo_root / "teams"
    if not teams_dir.is_dir():
        sys.exit(f"!! missing {teams_dir}")

    files = sorted(teams_dir.glob("*.html"))
    print(f"Scanning {len(files)} team pages.\n")

    touched = 0
    already = 0
    untouched = 0

    for f in files:
        html = f.read_text(encoding="utf-8")
        original = html

        for old in VARIANTS:
            if old in html:
                html = html.replace(old, NEW_COPY)

        if html == original:
            # Either already migrated (has NEW_COPY) or not preliminary.
            if NEW_COPY in html:
                already += 1
            else:
                untouched += 1
            continue

        touched += 1
        rel = f.relative_to(repo_root)
        tag = "[dry]" if args.dry_run else "[ok ]"
        print(f"  {tag} {rel}")
        if not args.dry_run:
            f.write_text(html, encoding="utf-8")

    print()
    print(f"{'DRY RUN' if args.dry_run else 'WROTE'}: "
          f"{touched} files touched, {already} already-migrated, "
          f"{untouched} unaffected (populated teams).")


if __name__ == "__main__":
    main()
