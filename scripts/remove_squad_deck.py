#!/usr/bin/env python3
"""
Remove the <p class="deck"> note that follows <h2>Squad</h2> on every team
page. Both variants in tree as of this run:
  A. "The 26-man squad named for the 2026 World Cup. Tournament stats reset
     to zero pre-kickoff; ESPN-driven updates land after each match."
  B. "Final 26-man squad and tournament statistics. The per-player table
     lands once the federation confirms."

Scope: any team page whose Squad panel-head currently has a deck paragraph
right after the <h2>Squad</h2> tag. Other tab panel-heads (Schedule,
Articles, Fun Facts) are untouched — the regex only fires inside the Squad
panel-head.

Idempotent: re-running on a stripped page finds no match and is a no-op.

Usage:
  python3 scripts/remove_squad_deck.py --dry-run
  python3 scripts/remove_squad_deck.py
"""
import argparse
import re
import sys
from pathlib import Path

# Match: <h2>Squad</h2> (whitespace) <p class="deck">...</p> (trailing whitespace)
# Keep the <h2>Squad</h2> tag; drop the deck paragraph and the blank line.
PATTERN = re.compile(
    r'(<h2>Squad</h2>\s*)<p class="deck">[^<]*</p>\s*',
    re.DOTALL,
)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    teams_dir = repo_root / "teams"
    if not teams_dir.is_dir():
        sys.exit(f"!! missing directory: {teams_dir}")

    files = sorted(teams_dir.glob("*.html"))
    print(f"Targets: {len(files)} team pages\n")

    touched = 0
    untouched = 0
    for f in files:
        html = f.read_text(encoding="utf-8")
        new_html, n = PATTERN.subn(r"\1", html)
        rel = f.relative_to(repo_root)
        if n == 0:
            untouched += 1
            continue
        touched += 1
        tag = "[dry]" if args.dry_run else "[ok ]"
        print(f"  {tag} stripped deck ({n}x)  {rel}")
        if not args.dry_run:
            f.write_text(new_html, encoding="utf-8")

    print()
    print(f"{'DRY RUN' if args.dry_run else 'WROTE'}: "
          f"{touched} files touched, {untouched} unchanged.")


if __name__ == "__main__":
    main()
