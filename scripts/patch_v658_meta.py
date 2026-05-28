#!/usr/bin/env python3
"""
patch_v658_meta.py — Phase D of the v6.5.8 prediction scrub.

Rewrites the three description meta tags on each team page (meta name="description",
meta property="og:description", meta name="twitter:description") to match the
new Phase C clean decks. Four meta descriptions still contained explicit
predictive language (Austria "Surprising dark horse from Europe", Colombia
"Most undervalued team in the draw", Japan "Quietly the favorite to win Group F",
Netherlands "Always dangerous in knockout football"); the other 44 had
factual-but-stale openers that didn't match the new Phase C decks.

Template: `{Team} ({flag} Group X) at the 2026 World Cup. {clean_deck}. Match
schedule, group standings, pre-tournament stats, and the four things you didn't
know about {Team}.`

Idempotent: literal string replace, so a re-run on already-patched pages is
a no-op.

Usage:
  python3 scripts/patch_v658_meta.py --dry-run
  python3 scripts/patch_v658_meta.py
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# Re-use Phase C deck table by importing — but keep this script standalone too.
DECKS = {
    'Algeria': "Returning to the World Cup after a long absence.",
    'Argentina': "Reigning champions. Messi's farewell tournament.",
    'Australia': "Asian-confederation regular; fifth straight World Cup finals.",
    'Austria': "European qualifier; first World Cup finals since 1998.",
    'Belgium': "European qualifier; final tournament cycle for the golden generation.",
    'Bosnia and Herzegovina': "Second-ever World Cup appearance.",
    'Brazil': "Five-time World Cup champions.",
    'Canada': "Co-host, debuting at home for the second straight cycle.",
    'Cape Verde': "Tournament debut for the island nation.",
    'Colombia': "South American qualifier with a deep squad.",
    'Croatia': "Veteran core from the 2018 final and the 2022 semifinal run.",
    'Curaçao': "Smallest nation in the field by population.",
    'Czechia': "Returning to the World Cup after a long absence.",
    'DR Congo': "Returning African qualifier with talent at every position.",
    'Ecuador': "Returning South American qualifier.",
    'Egypt': "African qualifier led by Mohamed Salah.",
    'England': "European qualifier under Thomas Tuchel.",
    'France': "European qualifier; back-to-back finalists in 2018 and 2022.",
    'Germany': "Returning European power; bowing out of the 2022 group stage.",
    'Ghana': "Returning African qualifier.",
    'Haiti': "Returning to the World Cup after a long absence.",
    'Iran': "Asian qualifier with a settled, experienced squad.",
    'Iraq': "First World Cup appearance.",
    'Ivory Coast': "African Cup of Nations champions in 2023.",
    'Japan': "Returning East Asian qualifier.",
    'Jordan': "Tournament debut for the Middle Eastern side.",
    'Korea Republic': "Son Heung-min's probable final World Cup.",
    'Mexico': "Host nation. Opening night at Estadio Banorte in Mexico City.",
    'Morocco': "Africa's 2022 semifinalist, squad mostly intact.",
    'Netherlands': "European qualifier; reached the 2022 quarterfinals.",
    'New Zealand': "Oceania's qualifier; first World Cup since 2010.",
    'Norway': "Haaland's first World Cup appearance.",
    'Panama': "Second World Cup appearance.",
    'Paraguay': "Returning South American qualifier.",
    'Portugal': "European qualifier; Ronaldo's probable final tournament.",
    'Qatar': "2022 hosts back as participants.",
    'Saudi Arabia': "Returning Asian qualifier after the 2022 group-stage exit.",
    'Scotland': "First World Cup since 1998.",
    'Senegal': "African champions in 2022.",
    'South Africa': "Back at the World Cup since 2010.",
    'Spain': "Reigning European champions.",
    'Sweden': "European qualifier; returning after missing 2022.",
    'Switzerland': "European qualifier; fifth straight World Cup finals.",
    'Tunisia': "African qualifier; sixth World Cup appearance.",
    'Turkey': "European qualifier via the intercontinental playoff.",
    'United States': "Co-host. Home opener at MetLife Stadium.",
    'Uruguay': "South American mainstay returning to the World Cup.",
    'Uzbekistan': "Tournament debut for Central Asia.",
}


# Match the existing meta description format: "{Team} ({flag} Group X) at the
# 2026 World Cup. {anything}. Match schedule, group standings, pre-tournament
# stats, and the four things you didn't know about {Team}."
META_RE = re.compile(
    r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")'
    r'([^"(]+) \(([^)]+)\) at the 2026 World Cup\. '
    r'([^"]+?)'
    r' Match schedule, group standings, pre-tournament stats, and the four things you didn\'t know about ([^."]+)\.'
    r'("[^>]*/>)',
)


def patch_file(html: str) -> tuple[str, int]:
    """Patch all three meta descriptions on a team page."""
    def _sub(m: re.Match) -> str:
        prefix = m.group(1)
        team = m.group(2).strip()
        flag_group = m.group(3)  # e.g. "🇩🇿 Group J"
        # ignore old body (m.group(4))
        suffix = m.group(6)
        clean_deck = DECKS.get(team)
        if clean_deck is None:
            return m.group(0)
        new_body = (
            f'{team} ({flag_group}) at the 2026 World Cup. {clean_deck} '
            f'Match schedule, group standings, pre-tournament stats, '
            f'and the four things you didn\'t know about {team}.'
        )
        return prefix + new_body + suffix
    new_html, n = META_RE.subn(_sub, html)
    did_change = 1 if new_html != html else 0
    return new_html, did_change


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--root', default='.')
    args = ap.parse_args()
    root = Path(args.root).resolve()

    targets = sorted((root / 'teams').glob('*.html'))
    mode = 'DRY-RUN' if args.dry_run else 'WRITE'
    print(f'[{mode}] rewriting meta descriptions across {len(targets)} team pages')
    print()

    changed = 0
    for path in targets:
        original = path.read_text(encoding='utf-8')
        new, did_change = patch_file(original)
        if did_change:
            changed += 1
            rel = path.relative_to(root)
            print(f'  {rel}')
            if not args.dry_run:
                path.write_text(new, encoding='utf-8')

    print()
    print(f'[{mode}] changed: {changed} | unchanged: {len(targets) - changed} | total: {len(targets)}')
    if args.dry_run:
        print('(re-run without --dry-run to apply)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
