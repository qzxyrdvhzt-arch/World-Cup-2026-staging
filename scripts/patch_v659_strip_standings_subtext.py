#!/usr/bin/env python3
"""
patch_v659_strip_standings_subtext.py
Strip operational subtext from the Schedule & Standings panel on all 48 team
pages. Two removals per page:

  (1) Panel-head deck. The line under "Schedule & Standings" that reads
      "Group-stage table on top, then all three fixtures. Knockout-round
      opponents lock after the group stage ends June 27, 2026." Operator
      commentary, not something a reader needs.

  (2) Standings legend block. The italic "Pre-tournament view: standings
      begin level, alphabetical order..." paragraph that v6.5.8 placed below
      the standings table. Same category of operator commentary.

Idempotent: a re-run on a patched file finds neither the deck nor the legend
block and reports zero changes.

The Squad / Articles tab panel-head decks are left intact, per the narrow
scope of Chloe's directive ("the standings sections sub commentary").

Usage:
  python3 scripts/patch_v659_strip_standings_subtext.py --dry-run
  python3 scripts/patch_v659_strip_standings_subtext.py
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


# Strip the panel-head deck only when it appears inside the Schedule panel.
# Anchor on the Schedule h2 to avoid touching Squad/Articles panel decks.
SCHEDULE_DECK_RE = re.compile(
    r'(<section class="tab-panel[^"]*" data-panel="schedule">\s*'
    r'<div class="panel-head">\s*'
    r'<h2>[^<]+</h2>\s*)'
    r'<p class="deck">[^<]*</p>\s*'
)


# Strip the entire <div class="wc-standings-legend">...</div> block (and its
# trailing whitespace up to the next element).
LEGEND_RE = re.compile(
    r'<div class="wc-standings-legend">\s*'
    r'<span class="wc-standings-pretournament-note"[^>]*>[^<]*</span>\s*'
    r'</div>\s*'
)


def patch_file(html: str) -> tuple[str, dict]:
    counts = {'panel_deck': 0, 'legend': 0}

    # (1) Schedule panel-head deck.
    new_html, n = SCHEDULE_DECK_RE.subn(lambda m: m.group(1), html, count=1)
    counts['panel_deck'] = n
    html = new_html

    # (2) Standings legend block.
    new_html, n = LEGEND_RE.subn('', html, count=1)
    counts['legend'] = n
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
    print(f'[{mode}] stripping standings subtext across {len(targets)} team pages')
    print()

    grand = {'panel_deck': 0, 'legend': 0}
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
    print(f'[{mode}] totals: panel_deck={grand["panel_deck"]}  legend={grand["legend"]}')
    print(f'[{mode}] files changed: {changed} | unchanged: {len(targets) - changed}')
    if args.dry_run:
        print('(re-run without --dry-run to apply)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
