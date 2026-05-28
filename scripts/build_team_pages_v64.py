#!/usr/bin/env python3
"""
build_team_pages_v64.py - v6.4 team-page tab consolidation across all 48 pages.

Collapses the per-team-profile tab strip from 6 tabs (Group A, post-v6.3)
or 5 tabs (the other 44 teams, still on v6.2.3 layout) down to 4 tabs:

    Schedule  (merge of former Matches + Standings)
    Squad     (merge of former Rosters + Stats, where Rosters existed)
    Articles
    Fun Facts

Backward-compat: old hashes (matches, standings, rosters, stats) redirect to
the new merged equivalent so deep links from articles and search results keep
working.

What gets preserved verbatim (extracted out of the v6.3 HTML and reinserted
into the new layout):

    Standings table + legend          -> top of Schedule panel
    Matches fixture cards             -> bottom of Schedule panel
    Roster table (Group A only)       -> top of Squad panel
    Stats table or pre-tournament     -> Squad body, below the roster (or as
      profile cards                       the only Squad content when no
                                          roster exists yet)
    Articles panel                    -> untouched
    Fun Facts panel                   -> untouched (v6.4 doesn't touch the
                                         non-Group-A funfacts upgrade; that
                                         can roll out alongside v6.5 roster
                                         backfills)

For Korea Republic specifically (the only team with a populated 26-man roster
in v6.3), the Squad panel renders a single wide 10-column table per Chloe's
v6.4 spec: Pos / Player / Age / Club / Caps then G / A / Min / Y / R.

Idempotent: re-running won't double-apply. Marker substring per file.

Usage:
    cd "/Users/danielstephenson/Documents/Claude/Projects/World Cup 2026"
    python3 scripts/build_team_pages_v64.py
"""

import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEAMS_DIR = os.path.join(REPO_ROOT, "teams")

V64_MARKER = "<!-- v6.4 tab consolidation applied -->"
V63_MARKER = "<!-- v6.3 Sprint 2+8 migration applied -->"

# -----------------------------------------------------------------------------
# Tab strip
# -----------------------------------------------------------------------------

# Group A teams have 6 buttons (v6.3 added Rosters); non-Group-A teams have 5.
# We accept either input.

TAB_STRIP_6 = (
    '    <button class="tab-btn is-active" data-tab="matches">Matches</button>\n'
    '    <button class="tab-btn" data-tab="standings">Standings</button>\n'
    '    <button class="tab-btn" data-tab="rosters">Rosters</button>\n'
    '    <button class="tab-btn" data-tab="stats">Stats</button>\n'
    '    <button class="tab-btn" data-tab="articles">Articles</button>\n'
    '    <button class="tab-btn" data-tab="funfacts">Fun Facts</button>'
)

TAB_STRIP_5 = (
    '    <button class="tab-btn is-active" data-tab="matches">Matches</button>\n'
    '    <button class="tab-btn" data-tab="standings">Standings</button>\n'
    '    <button class="tab-btn" data-tab="stats">Stats</button>\n'
    '    <button class="tab-btn" data-tab="articles">Articles</button>\n'
    '    <button class="tab-btn" data-tab="funfacts">Fun Facts</button>'
)

TAB_STRIP_NEW = (
    '    <button class="tab-btn is-active" data-tab="schedule">Schedule</button>\n'
    '    <button class="tab-btn" data-tab="squad">Squad</button>\n'
    '    <button class="tab-btn" data-tab="articles">Articles</button>\n'
    '    <button class="tab-btn" data-tab="funfacts">Fun Facts</button>'
)

# -----------------------------------------------------------------------------
# JS hash list + backward-compat
# -----------------------------------------------------------------------------

JS_HASH_OLD_6 = "['matches','standings','rosters','stats','articles','funfacts']"
JS_HASH_OLD_5 = "['matches','standings','stats','articles','funfacts']"
JS_HASH_NEW = "['schedule','squad','articles','funfacts']"

# Inject this small mapping right before the existing hash-allowed check.
# v6.4 maps the four retired hashes to their merged-tab equivalents so older
# deep links still resolve to a real tab.
HASH_REDIRECT_BLOCK = (
    "    var hashAliases = { matches: 'schedule', standings: 'schedule', "
    "rosters: 'squad', stats: 'squad' };\n"
    "    if (hash && hashAliases[hash]) { hash = hashAliases[hash]; }\n"
)

# -----------------------------------------------------------------------------
# Panel extractors
# -----------------------------------------------------------------------------

PANEL_RE = re.compile(
    r'    <!-- (Matches|Standings|Rosters \(v6\.3\)|Stats|Articles|Fun Facts(?: \(v6\.3 card-grid layout\))?) -->\s*\n'
    r'    <section class="tab-panel(?: is-active)?" data-panel="(matches|standings|rosters|stats|articles|funfacts)">'
    r'(.*?)'
    r'</section>',
    re.DOTALL,
)


def extract_panels(src):
    """Returns a dict { panel_name: panel_inner_html } from the team page."""
    out = {}
    for m in PANEL_RE.finditer(src):
        out[m.group(2)] = m.group(3).rstrip()
    return out


def panel_inner_only(html):
    """Strip the leading <div class="panel-head">...</div> and return the rest.

    The Schedule and Squad panels each carry their own new panel-head; the
    sub-content from the source panels should not duplicate it.
    """
    m = re.search(
        r'<div class="panel-head">.*?</div>\s*',
        html,
        re.DOTALL,
    )
    if m:
        return html[m.end():].rstrip()
    return html.rstrip()


# -----------------------------------------------------------------------------
# Roster + Stats merge (Korea Republic only at v6.4 ship time)
# -----------------------------------------------------------------------------

ROSTER_ROW_RE = re.compile(
    r'<tr>\s*'
    r'<td[^>]*>(?P<pos>[A-Z]+)</td>\s*'
    r'<td[^>]*>(?P<player>.*?)</td>\s*'
    r'<td[^>]*>(?P<age>.*?)</td>\s*'
    r'<td[^>]*>(?P<club>.*?)</td>\s*'
    r'<td[^>]*>(?P<caps>.*?)</td>\s*'
    r'</tr>',
    re.DOTALL,
)


def has_populated_roster(roster_html):
    """A populated roster has the `roster-table` class plus 26 <tr> rows.

    Empty placeholders use `<div class="tab-empty">...</div>` instead.
    """
    return 'class="wc-standings roster-table"' in (roster_html or '')


def build_merged_squad_table(roster_html):
    """Build the merged Squad table from the v6.3 roster table.

    Per v6.4.2 spec (refined from v6.4.1, refined from v6.4):
        Pos | Player | Age | Club | (divider) | G | A | (subdivider) Y | R

    Layout details:
    - Player + Club: `width: 1%; white-space: nowrap` so they shrink to natural
      content width, keeping Pos/Player/Age/Club tight as a left-side group.
    - Age + every stats column: `width: 2.6rem; text-align: center` for tight
      uniform spacing across the numeric columns.
    - Main divider: dedicated empty `<th>`/`<td>` cell, no fixed width, dashed
      `border-left` — absorbs the table's leftover horizontal stretch as the
      gap between player details and stats.
    - Secondary subdivider: `border-left: 1px dashed` on the Y column itself
      (no extra cell) so the stats group reads as G/A "points" on the left
      half and Y/R "cards" on the right half.
    """
    rows = []
    for m in ROSTER_ROW_RE.finditer(roster_html):
        pos = m.group('pos').strip()
        player = m.group('player').strip()
        age = m.group('age').strip()
        club = m.group('club').strip()
        rows.append((pos, player, age, club))

    lines = []
    lines.append('      <div class="wc-standings-wrap" style="margin-top:1.25rem">')
    lines.append('        <table class="wc-standings roster-table">')
    lines.append('          <thead>')
    lines.append('            <tr>')
    lines.append('              <th style="text-align:left;width:1%;white-space:nowrap;padding-left:1.2rem">Pos</th>')
    lines.append('              <th style="text-align:left;width:1%;white-space:nowrap">Player</th>')
    lines.append('              <th style="text-align:left;width:1%;white-space:nowrap">Age</th>')
    lines.append('              <th style="text-align:left;width:1%;white-space:nowrap">Club</th>')
    lines.append('              <th class="col-divider" aria-hidden="true" style="border-bottom:1px solid var(--rule)"></th>')
    lines.append('              <th style="text-align:center;width:2.6rem">G</th>')
    lines.append('              <th style="text-align:center;width:2.6rem">A</th>')
    lines.append('              <th style="text-align:center;width:2.6rem;border-left:1px dashed var(--rule)">Y</th>')
    lines.append('              <th style="text-align:center;width:2.6rem">R</th>')
    lines.append('            </tr>')
    lines.append('          </thead>')
    lines.append('          <tbody>')
    for pos, player, age, club in rows:
        lines.append('            <tr>')
        lines.append(f'              <td style="text-align:left;width:1%;white-space:nowrap;padding-left:1.2rem;font-weight:700;color:var(--ink-muted);font-size:0.78rem">{pos}</td>')
        lines.append(f'              <td style="text-align:left;width:1%;white-space:nowrap">{player}</td>')
        lines.append(f'              <td style="text-align:left;width:1%;white-space:nowrap;color:var(--ink-muted)">{age}</td>')
        lines.append(f'              <td style="text-align:left;width:1%;white-space:nowrap;color:var(--ink-soft);font-size:0.86rem">{club}</td>')
        lines.append('              <td class="col-divider" aria-hidden="true" style="border-left:1px dashed var(--rule)"></td>')
        # G, A (points group), then Y, R (cards group with dashed border-left on Y)
        lines.append('              <td style="text-align:center;color:var(--ink-muted)">0</td>')
        lines.append('              <td style="text-align:center;color:var(--ink-muted)">0</td>')
        lines.append('              <td style="text-align:center;color:var(--ink-muted);border-left:1px dashed var(--rule)">0</td>')
        lines.append('              <td style="text-align:center;color:var(--ink-muted)">0</td>')
        lines.append('            </tr>')
    lines.append('          </tbody>')
    lines.append('        </table>')
    lines.append('      </div>')
    lines.append('      <p class="tab-footnote" style="margin-top:1rem">Pos = Position, G = Goals, A = Assists, Y = Yellow cards, R = Red cards. Captain marked (C). Player ages backfill in v6.5 alongside the full roster sweep. Live tournament numbers populate from ESPN once the team plays its first match.</p>')
    return '\n'.join(lines) + '\n'


# -----------------------------------------------------------------------------
# Panel builders
# -----------------------------------------------------------------------------


def build_schedule_panel(panels):
    """Build the merged Schedule panel.

    Layout:
      panel-head (h2 + deck)
      Standings sub-section (existing standings table + legend)
      Matches sub-section (existing fixture cards)
    """
    standings_html = panel_inner_only(panels.get('standings', ''))
    matches_html = panel_inner_only(panels.get('matches', ''))

    lines = []
    lines.append('    <!-- Schedule (v6.4 merged from former Matches + Standings) -->')
    lines.append('    <section class="tab-panel is-active" data-panel="schedule">')
    lines.append('      <div class="panel-head">')
    lines.append('        <h2>Schedule &amp; Standings</h2>')
    lines.append('        <p class="deck">Group-stage table on top, then all three fixtures. Knockout-round opponents lock after the group stage ends June 27, 2026.</p>')
    lines.append('      </div>')
    lines.append('      <h3 class="panel-subhead" style="font-size:1.05rem;color:var(--ink-soft);margin:0 0 0.9rem;font-family:var(--serif);letter-spacing:0.01em">Standings</h3>')
    lines.append(standings_html)
    lines.append('      <h3 class="panel-subhead" style="font-size:1.05rem;color:var(--ink-soft);margin:2rem 0 0.9rem;font-family:var(--serif);letter-spacing:0.01em">Group-stage matches</h3>')
    lines.append(matches_html)
    lines.append('    </section>')
    return '\n'.join(lines) + '\n'


def build_squad_panel(panels):
    """Build the merged Squad panel.

    Three cases based on what existed in v6.3 / v6.2.3:

    Case A: Group A team WITH populated roster (Korea Republic) -
      Single 10-col table merging roster columns + stats columns.

    Case B: Group A team WITHOUT populated roster (Mexico, Czechia, RSA) -
      Squad placeholder card (existing v6.3 roster panel body, which is a
      tab-empty card with the federation announcement context).

    Case C: Non-Group-A team (no Rosters panel ever existed) -
      Generic squad-pending placeholder card + the existing 4-card
      pre-tournament profile from the old Stats panel.
    """
    roster_html = panels.get('rosters')
    stats_html = panel_inner_only(panels.get('stats', ''))

    lines = []
    lines.append('    <!-- Squad (v6.4 merged from former Rosters + Stats) -->')
    lines.append('    <section class="tab-panel" data-panel="squad">')

    if roster_html and has_populated_roster(roster_html):
        # Case A: Korea Republic with populated 26-man squad
        lines.append('      <div class="panel-head">')
        lines.append('        <h2>Squad</h2>')
        lines.append('        <p class="deck">The 26-man squad named for the 2026 World Cup. Tournament stats reset to zero pre-kickoff; ESPN-driven updates land after each match.</p>')
        lines.append('      </div>')
        lines.append(build_merged_squad_table(roster_html))
    elif roster_html:
        # Case B: Group A team with placeholder (Mexico, Czechia, RSA)
        # Extract the existing placeholder card content from rosters panel
        roster_inner = panel_inner_only(roster_html)
        lines.append('      <div class="panel-head">')
        lines.append('        <h2>Squad</h2>')
        lines.append('        <p class="deck">Final 26-man squad and tournament statistics. The per-player table lands once the federation confirms.</p>')
        lines.append('      </div>')
        lines.append(roster_inner)
    else:
        # Case C: Non-Group-A team. No Rosters panel ever existed.
        # Drop in a generic placeholder above the existing 4-card profile.
        lines.append('      <div class="panel-head">')
        lines.append('        <h2>Squad</h2>')
        lines.append('        <p class="deck">Pre-tournament profile below. Final 26-man squad lands in v6.5 once the federation confirms.</p>')
        lines.append('      </div>')
        lines.append('      <div class="tab-empty" style="margin-bottom:1.5rem">')
        lines.append('        Squad list arrives in v6.5 once the federation confirms the final 26. FIFA submission deadline: June 1, 2026.')
        lines.append('      </div>')
        lines.append('      <h3 class="panel-subhead" style="font-size:1.05rem;color:var(--ink-soft);margin:0 0 0.9rem;font-family:var(--serif);letter-spacing:0.01em">Pre-tournament profile</h3>')
        lines.append(stats_html)

    lines.append('    </section>')
    return '\n'.join(lines) + '\n'


# -----------------------------------------------------------------------------
# Migration runner
# -----------------------------------------------------------------------------


def migrate_one(path):
    with open(path, encoding="utf-8") as f:
        src = f.read()

    fname = os.path.basename(path)

    if V64_MARKER in src:
        return ("SKIP", fname, "v6.4 marker already present")

    # Decide which tab-strip layout we're starting from
    if TAB_STRIP_6 in src:
        start_layout = 6
    elif TAB_STRIP_5 in src:
        start_layout = 5
    else:
        return ("FAIL", fname, "tab-strip pattern (neither 6 nor 5 buttons) not found")

    # Extract source panels
    panels = extract_panels(src)
    needed = ['matches', 'standings', 'stats', 'articles', 'funfacts']
    if start_layout == 6:
        needed.insert(2, 'rosters')
    for key in needed:
        if key not in panels:
            return ("FAIL", fname, f"missing panel '{key}' (source structure looks corrupted)")

    # Build new tab strip
    if start_layout == 6:
        src = src.replace(TAB_STRIP_6, TAB_STRIP_NEW, 1)
    else:
        src = src.replace(TAB_STRIP_5, TAB_STRIP_NEW, 1)

    # Build new panels block
    new_schedule = build_schedule_panel(panels)
    new_squad = build_squad_panel(panels)

    # We need to find the entire panels region and replace it. The region
    # spans from "    <!-- Matches -->" through the closing of the funfacts
    # panel. The Articles and Fun Facts panels are preserved untouched.
    articles_panel_full = '    <!-- Articles -->\n    <section class="tab-panel" data-panel="articles">' + panels['articles'] + '</section>'

    # Pick the right Fun Facts comment marker (Group A teams have a v6.3 marker)
    funfacts_comment = '    <!-- Fun Facts (v6.3 card-grid layout) -->' if start_layout == 6 else '    <!-- Fun Facts -->'
    funfacts_panel_full = funfacts_comment + '\n    <section class="tab-panel" data-panel="funfacts">' + panels['funfacts'] + '</section>'

    new_panels_block = new_schedule + '\n' + new_squad + '\n' + articles_panel_full + '\n\n' + funfacts_panel_full + '\n'

    # Anchor: from "    <!-- Matches -->" through the last "</section>" of funfacts
    panels_region_re = re.compile(
        r'    <!-- Matches -->.*?<!-- Fun Facts(?: \(v6\.3 card-grid layout\))? -->.*?</section>\n',
        re.DOTALL,
    )
    m = panels_region_re.search(src)
    if not m:
        return ("FAIL", fname, "could not locate panels region for replacement")
    src = src[:m.start()] + new_panels_block + src[m.end():]

    # Update JS hash list (handle both layouts)
    if start_layout == 6:
        if JS_HASH_OLD_6 not in src:
            return ("FAIL", fname, "JS hash-list pattern (6-tab) not found")
        src = src.replace(JS_HASH_OLD_6, JS_HASH_NEW, 1)
    else:
        if JS_HASH_OLD_5 not in src:
            return ("FAIL", fname, "JS hash-list pattern (5-tab) not found")
        src = src.replace(JS_HASH_OLD_5, JS_HASH_NEW, 1)

    # Inject backward-compat hash redirect right before the hash-validity check.
    # Anchor on the line that reads the hash. After v6.4 the hash variable
    # is always the new merged name.
    hash_anchor = "    var hash = (location.hash || '').replace('#', '');"
    if hash_anchor not in src:
        return ("FAIL", fname, "hash-read anchor not found in tab switcher JS")
    src = src.replace(
        hash_anchor,
        hash_anchor + '\n' + HASH_REDIRECT_BLOCK.rstrip('\n'),
        1,
    )

    # Add v6.4 marker. Place it after v6.3 marker if present, otherwise after <html>.
    if V63_MARKER in src:
        src = src.replace(V63_MARKER, V63_MARKER + '\n' + V64_MARKER, 1)
    else:
        src = src.replace(
            '<html lang="en">',
            '<html lang="en">\n' + V64_MARKER,
            1,
        )

    with open(path, 'w', encoding='utf-8') as f:
        f.write(src)

    return ("OK", fname, f"started from {start_layout}-tab layout, ended on 4-tab")


def main():
    print("v6.4 tab consolidation - 48 team pages")
    print(f"Working in: {TEAMS_DIR}\n")
    files = sorted(f for f in os.listdir(TEAMS_DIR) if f.endswith('.html'))
    n_ok = 0
    n_skip = 0
    n_fail = 0
    for fname in files:
        path = os.path.join(TEAMS_DIR, fname)
        status, name, msg = migrate_one(path)
        if status == "OK":
            n_ok += 1
            print(f"  OK   {name:36s}  {msg}")
        elif status == "SKIP":
            n_skip += 1
            print(f"  SKIP {name:36s}  {msg}")
        else:
            n_fail += 1
            print(f"  FAIL {name:36s}  {msg}", file=sys.stderr)
    print(f"\nMigrated: {n_ok}  Skipped: {n_skip}  Failed: {n_fail}  (Total: {len(files)})")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
