#!/usr/bin/env python3
"""
patch_v658_remove_decks.py — Phase E of the v6.5.8 prediction scrub.

Removes the hero `<p class="deck">...</p>` line entirely from each team page.
Per Chloe's directive: "Remove the commentary beneath the team name for all
teams." The hero now reads as just flag + group-chip + h1 + nickname, with no
descriptive sentence underneath.

Also strips the redundant deck sentence from the three description meta tags
on each team page (meta description, og:description, twitter:description) so
the template collapses to `{Team} ({flag} Group X) at the 2026 World Cup.
Match schedule, group standings, pre-tournament stats, and the four things
you didn't know about {Team}.`

Idempotent: a re-run finds no <p class="deck"> in the hero and no two-sentence
meta description, so it makes zero changes.

Usage:
  python3 scripts/patch_v658_remove_decks.py --dry-run
  python3 scripts/patch_v658_remove_decks.py
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


# Match a `<p class="deck">...</p>` line ONLY when it appears inside the team
# hero (anchored to the h1 + optional team-nickname line). This avoids matching
# the factual tab-panel decks ("Group-stage table on top, then all three
# fixtures...", "Final 26-man squad and tournament statistics...", etc.) that
# describe what each tab contains.
DECK_RE = re.compile(
    r'(<h1>[^<]+</h1>\s*(?:<p class="team-nickname"[^>]*>[^<]+</p>\s*)?)'
    r'<p class="deck">[^<]*</p>\s*'
)


# Meta description template. Collapse `{prefix}. {anything}. Match schedule, ...`
# down to `{prefix}. Match schedule, ...` by removing the deck sentence.
META_RE = re.compile(
    r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content="'
    r'[^"(]+ \([^)]+\) at the 2026 World Cup\.) '
    r'[^"]+?'
    r' (Match schedule, group standings, pre-tournament stats, and the four things you didn\'t know about [^."]+\.)'
    r'("[^>]*/>)',
)


def patch_file(html: str) -> tuple[str, dict]:
    counts = {'deck_removed': 0, 'meta_simplified': 0}

    # Phase E.1 — strip hero deck (only the one anchored to the h1 + nickname,
    # never the factual tab-panel decks).
    new_html, n = DECK_RE.subn(lambda m: m.group(1), html, count=1)
    counts['deck_removed'] = n
    html = new_html

    # Phase E.2 — collapse meta descriptions
    def _meta_sub(m: re.Match) -> str:
        return m.group(1) + ' ' + m.group(2) + m.group(3)
    new_html, n = META_RE.subn(_meta_sub, html)
    counts['meta_simplified'] = n
    html = new_html

    return html, counts


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--root', default='.')
    args = ap.parse_args()
    root = Path(args.root).resolve()

    targets = sorted((root / 'teams').glob('*.html'))
    mode = 'DRY-RUN' if args.dry_run else 'WRITE'
    print(f'[{mode}] removing hero decks from {len(targets)} team pages')
    print()

    grand = {'deck_removed': 0, 'meta_simplified': 0}
    changed = 0
    for path in targets:
        original = path.read_text(encoding='utf-8')
        new, counts = patch_file(original)
        if new != original:
            changed += 1
            for k, v in counts.items():
                grand[k] += v
            rel = path.relative_to(root)
            detail = ' '.join(f'{k}={v}' for k, v in counts.items() if v)
            print(f'  {rel}  ({detail})')
            if not args.dry_run:
                path.write_text(new, encoding='utf-8')

    print()
    print(f'[{mode}] totals: deck_removed={grand["deck_removed"]}  meta_simplified={grand["meta_simplified"]}')
    print(f'[{mode}] files changed: {changed} | unchanged: {len(targets) - changed}')
    if args.dry_run:
        print('(re-run without --dry-run to apply)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
