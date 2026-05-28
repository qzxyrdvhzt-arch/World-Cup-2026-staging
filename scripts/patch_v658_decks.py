#!/usr/bin/env python3
"""
patch_v658_decks.py — Phase C of the v6.5.8 prediction scrub.

Replaces each team page's hero `<p class="deck">` line with a purely factual
one-liner. The previous deck had two sentences:
  1. Team-specific opener (mostly factual, some predictive)
  2. A group-level prediction leaked from GROUP_BLURBS.{X}.sub (always predictive,
     same line across all 4 teams in the group)

This script writes one curated deck per team. The replacement is the entire
content between `<p class="deck">` and `</p>` so a re-run is a clean no-op
when the new string is already in place.

Idempotent: literal string match — if the deck is already the new value, the
file is unchanged.

Usage:
  python3 scripts/patch_v658_decks.py --dry-run
  python3 scripts/patch_v658_decks.py
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path
from typing import Dict


# Curated per-team factual decks. One short sentence each, no predictive content,
# no references to other teams. Facts are chosen to be broadly verifiable: which
# confederation they qualified through, how recent their last appearance was,
# notable squad-level facts (e.g. a star player's tournament, a notable demographic).
DECKS: Dict[str, str] = {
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


def slug(name: str) -> str:
    nfkd = unicodedata.normalize('NFKD', name)
    no_diacritics = ''.join(c for c in nfkd if not unicodedata.combining(c))
    s = re.sub(r'&', ' and ', no_diacritics.lower())
    s = re.sub(r'[^a-z0-9]+', '-', s)
    return re.sub(r'-+', '-', s).strip('-')


DECK_RE = re.compile(
    r'(<h1>([^<]+)</h1>\s*(?:<p class="team-nickname"[^>]*>[^<]+</p>\s*)?<p class="deck">)([^<]+)(</p>)'
)


def patch_file(path: Path, html: str) -> tuple[str, int]:
    """Patch the hero deck on a single team page. Returns (new_html, did_change_count)."""
    def _sub(m: re.Match) -> str:
        team = m.group(2)
        if team not in DECKS:
            return m.group(0)  # leave unchanged if team not in our map
        new_deck = DECKS[team]
        old_deck = m.group(3).strip()
        if old_deck == new_deck:
            return m.group(0)  # idempotent: already correct
        return m.group(1) + new_deck + m.group(4)
    new_html, n = DECK_RE.subn(_sub, html, count=1)
    # subn returns count of pattern matches, not of actual replacements.
    # Recompute did-change by comparing strings.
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
    print(f'[{mode}] rewriting hero decks across {len(targets)} team pages')
    print()

    changed = 0
    skipped = 0
    for path in targets:
        original = path.read_text(encoding='utf-8')
        new, did_change = patch_file(path, original)
        rel = path.relative_to(root)
        if did_change:
            changed += 1
            # Show before/after for visibility
            m_old = DECK_RE.search(original)
            m_new = DECK_RE.search(new)
            if m_old and m_new:
                print(f'  {rel}')
                print(f'    OLD: {m_old.group(3).strip()[:140]}')
                print(f'    NEW: {m_new.group(3).strip()[:140]}')
            if not args.dry_run:
                path.write_text(new, encoding='utf-8')
        else:
            skipped += 1

    print()
    print(f'[{mode}] changed: {changed} | unchanged: {skipped} | total: {len(targets)}')
    if args.dry_run:
        print('(re-run without --dry-run to apply)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
