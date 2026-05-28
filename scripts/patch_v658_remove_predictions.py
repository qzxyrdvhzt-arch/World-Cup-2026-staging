#!/usr/bin/env python3
"""
patch_v658_remove_predictions.py — strip predictive content from team pages.

Two phases applied to all 48 team pages:

Phase A. Group-tag editorial scrub.
  Every team page carries a small `<span class="group-tag">Group X . {editorial}</span>`
  line in the hero. The editorial half is predictive ("Germany should sail through",
  "Argentina defend the title", "Belgium's golden generation gets one last try", etc.).
  This phase strips the editorial half so the tag reads just `<span class="group-tag">Group X</span>`.

Phase B. Standings table reorganization.
  Pre-tournament the standings table on each team page was hardcoded with a
  predicted rank order (e.g., for Group E, Germany first, Curacao second, Ivory
  Coast third, Ecuador fourth) and the rows carried row classes
  (class="advance" / class="playoff" / class="out") that coloured each team's
  predicted finish in green / gold / grey before any matches had been played.
  This phase rewrites every standings tbody alphabetically (locale-aware so
  Curacao sorts under C and Cote d'Ivoire under C). Rank numbers are dropped.
  Row classes for predicted-finish are dropped. The home-team highlight
  (font-weight:800 + accent-tinted background) is preserved on the row matching
  the team whose profile page is being rendered.

  The standings legend ("Advance to Round of 32", "3rd-place playoff",
  "Eliminated") is replaced with a neutral pre-tournament note. The legend's
  CSS swatches and row classes stay in the stylesheet so they light up once
  ESPN data arrives post-kickoff via a future renderer (Sprint 9).

Phase C (hero deck editorial sweep) is handled by a separate review pass in
the same release and is not part of this script.

Idempotent: after a successful run the predictive markers are gone, so a
re-run finds zero hits.

Usage:
  python3 scripts/patch_v658_remove_predictions.py --dry-run
  python3 scripts/patch_v658_remove_predictions.py
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from pathlib import Path
from typing import Dict, List, Tuple

# Canonical group / team / flag data (matches FLAG_MAP + tournamentData in
# world_cup_v6.5.8.html). Kept hardcoded here to keep the script standalone.
GROUPS: Dict[str, List[Tuple[str, str]]] = {
    'A': [('Mexico', '🇲🇽'), ('South Africa', '🇿🇦'), ('Korea Republic', '🇰🇷'), ('Czechia', '🇨🇿')],
    'B': [('Canada', '🇨🇦'), ('Bosnia and Herzegovina', '🇧🇦'), ('Qatar', '🇶🇦'), ('Switzerland', '🇨🇭')],
    'C': [('Brazil', '🇧🇷'), ('Morocco', '🇲🇦'), ('Haiti', '🇭🇹'), ('Scotland', '🏴󠁧󠁢󠁳󠁣󠁴󠁿')],
    'D': [('United States', '🇺🇸'), ('Paraguay', '🇵🇾'), ('Australia', '🇦🇺'), ('Turkey', '🇹🇷')],
    'E': [('Germany', '🇩🇪'), ('Curaçao', '🇨🇼'), ('Ivory Coast', '🇨🇮'), ('Ecuador', '🇪🇨')],
    'F': [('Netherlands', '🇳🇱'), ('Japan', '🇯🇵'), ('Sweden', '🇸🇪'), ('Tunisia', '🇹🇳')],
    'G': [('Belgium', '🇧🇪'), ('Egypt', '🇪🇬'), ('Iran', '🇮🇷'), ('New Zealand', '🇳🇿')],
    'H': [('Spain', '🇪🇸'), ('Cape Verde', '🇨🇻'), ('Saudi Arabia', '🇸🇦'), ('Uruguay', '🇺🇾')],
    'I': [('France', '🇫🇷'), ('Senegal', '🇸🇳'), ('Iraq', '🇮🇶'), ('Norway', '🇳🇴')],
    'J': [('Argentina', '🇦🇷'), ('Algeria', '🇩🇿'), ('Austria', '🇦🇹'), ('Jordan', '🇯🇴')],
    'K': [('Portugal', '🇵🇹'), ('DR Congo', '🇨🇩'), ('Uzbekistan', '🇺🇿'), ('Colombia', '🇨🇴')],
    'L': [('England', '🏴󠁧󠁢󠁥󠁮󠁧󠁿'), ('Croatia', '🇭🇷'), ('Ghana', '🇬🇭'), ('Panama', '🇵🇦')],
}


def team_slug(name: str) -> str:
    """Match the slugify rule used in main HTML's teamSlug() and on disk filenames."""
    nfkd = unicodedata.normalize('NFKD', name)
    no_diacritics = ''.join(c for c in nfkd if not unicodedata.combining(c))
    # Replace & with 'and', non-alphanum with hyphen, collapse, strip
    s = re.sub(r'&', ' and ', no_diacritics.lower())
    s = re.sub(r'[^a-z0-9]+', '-', s)
    s = re.sub(r'-+', '-', s).strip('-')
    return s


def alpha_sort_key(name: str) -> str:
    """Locale-aware sort key. Strip diacritics so Curacao sorts as Curacao."""
    nfkd = unicodedata.normalize('NFKD', name)
    return ''.join(c for c in nfkd if not unicodedata.combining(c)).lower()


def build_tbody(group_letter: str, home_team: str) -> str:
    """Return the new tbody contents for the standings table on home_team's page."""
    teams = sorted(GROUPS[group_letter], key=lambda t: alpha_sort_key(t[0]))
    rows: List[str] = []
    for name, flag in teams:
        is_home = name == home_team
        attr = ' style="font-weight:800;background:rgba(176,18,47,0.04)"' if is_home else ''
        # No row class (advance/playoff/out) pre-tournament; no rank number.
        rows.append(
            f'        <tr{attr}>\n'
            f'          <td><span class="team-cell"><span class="flag">{flag}</span>{name}</span></td>\n'
            f'          <td>0</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td><td>0</td><td class="pts">0</td>\n'
            f'        </tr>'
        )
    return '\n'.join(rows)


# Regex: matches the entire standings tbody contents on a team page.
TBODY_RE = re.compile(
    r'(<table class="wc-standings">.*?<tbody>\s*\n)(.*?)(\n?\s*</tbody>)',
    re.DOTALL,
)

# Regex: matches the existing standings legend.
LEGEND_RE = re.compile(
    r'(<div class="wc-standings-legend">)(.*?)(</div>)',
    re.DOTALL,
)

# Regex: matches `<span class="group-tag">Group X . {editorial}</span>`.
# The middot is U+00B7 (.), but the project also uses U+2027 sometimes. Both handled.
GROUP_TAG_RE = re.compile(
    r'<span class="group-tag">Group ([A-L])\s*[·•]\s*[^<]*?</span>'
)


# Reverse mapping: team-name (string-equal) -> group letter
TEAM_GROUP: Dict[str, str] = {}
for letter, teams in GROUPS.items():
    for name, _flag in teams:
        TEAM_GROUP[name] = letter

# slug -> (team-name, group-letter)
SLUG_LOOKUP: Dict[str, Tuple[str, str]] = {}
for name, letter in TEAM_GROUP.items():
    SLUG_LOOKUP[team_slug(name)] = (name, letter)


NEUTRAL_LEGEND = (
    'Pre-tournament view: standings begin level, alphabetical order.'
    ' Once group play opens June 11, rows re-rank by points and colour-code by'
    ' position (top two advance, third may play off, fourth is out).'
)


def patch_file(path: Path, html: str) -> Tuple[str, Dict[str, int]]:
    """Apply phases A + B to a single team page. Returns (new_html, counts)."""
    counts = {'group_tag': 0, 'standings': 0, 'legend': 0}

    slug = path.stem
    if slug not in SLUG_LOOKUP:
        # Not a recognized team-page slug; skip silently.
        return html, counts
    home_team, group_letter = SLUG_LOOKUP[slug]

    # Phase A: scrub group-tag editorial.
    new_html, n = GROUP_TAG_RE.subn(f'<span class="group-tag">Group {group_letter}</span>', html)
    counts['group_tag'] = n
    html = new_html

    # Phase B: regenerate standings tbody alphabetically.
    new_tbody = build_tbody(group_letter, home_team)
    def _sub_tbody(m: re.Match) -> str:
        return m.group(1) + new_tbody + m.group(3)
    new_html, n = TBODY_RE.subn(_sub_tbody, html, count=1)
    counts['standings'] = n
    html = new_html

    # Phase B (legend swap): replace predictive legend with neutral note.
    new_legend_inner = (
        '\n        <span class="wc-standings-pretournament-note" style="font-style: italic; color: var(--ink-muted); font-size: 0.78rem;">'
        + NEUTRAL_LEGEND +
        '</span>\n      '
    )
    new_html, n = LEGEND_RE.subn(
        lambda m: m.group(1) + new_legend_inner + m.group(3),
        html,
        count=1,
    )
    # Idempotency: if the legend already contains the neutral note string verbatim, skip.
    if NEUTRAL_LEGEND in html and n == 0:
        counts['legend'] = 0
    else:
        counts['legend'] = n
    html = new_html

    return html, counts


def collect_targets(root: Path) -> List[Path]:
    return sorted((root / 'teams').glob('*.html'))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--root', default='.')
    args = ap.parse_args()

    root = Path(args.root).resolve()
    targets = collect_targets(root)
    mode = 'DRY-RUN' if args.dry_run else 'WRITE'
    print(f'[{mode}] removing predictive content from {len(targets)} team pages')
    print()

    grand = {'group_tag': 0, 'standings': 0, 'legend': 0}
    files_touched = 0
    for path in targets:
        original = path.read_text(encoding='utf-8')
        new, counts = patch_file(path, original)
        total = sum(counts.values())
        if total == 0 and new == original:
            continue
        if new != original:
            files_touched += 1
            for k, v in counts.items():
                grand[k] += v
            rel = path.relative_to(root)
            detail = ' '.join(f'{k}={v}' for k, v in counts.items() if v)
            print(f'  {total:>2} change(s) in {rel}  ({detail})')
            if not args.dry_run:
                path.write_text(new, encoding='utf-8')

    print()
    print(f'[{mode}] totals: group_tag={grand["group_tag"]}  standings={grand["standings"]}  legend={grand["legend"]}')
    print(f'[{mode}] files touched: {files_touched}')
    if args.dry_run:
        print('(re-run without --dry-run to apply)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
