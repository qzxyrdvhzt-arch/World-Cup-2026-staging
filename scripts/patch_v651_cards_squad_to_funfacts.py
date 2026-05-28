#!/usr/bin/env python3
"""
patch_v651_cards_squad_to_funfacts.py — v6.5.1 structural patch.

For each of the 44 non-Group-A team pages, this script:
  1. Removes the "Pre-tournament profile" subhead + 4-card stat grid +
     trailing tab-footnote from the Squad panel. Keeps the Squad panel
     wrapper, panel-head, deck, and tab-empty placeholder unchanged in
     spirit (cleaned up so post-cleanup state mirrors Mexico's v6.4 layout).
  2. Rebuilds the Fun Facts panel as an 8-card grid (basics 4 + trivia 4)
     matching the Group A pages' v6.3 layout. Basics cards come straight
     from the Squad panel's "Pre-tournament profile" block (FIFA Ranking
     Band / Path to 2026 / Most Recent World Cup / Player to Watch).
     Trivia cards come from the existing `<ol class="fun-facts-list">`
     bullets, with derived labels per team. Heading collapses from "Four
     things you didn't know" → just "Fun Facts" (no deck).

Group A teams (mexico, south-africa, korea-republic, czechia) already have
the v6.3 Fun Facts card layout and are skipped.

Idempotent: marker-checked. Re-running against a v6.5.1-patched team page
is a no-op.

Usage:
    cd "/Users/danielstephenson/Documents/Claude/Projects/World Cup 2026"
    python3 scripts/patch_v651_cards_squad_to_funfacts.py [--dry-run]
"""

import argparse
import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEAMS_DIR = os.path.join(REPO_ROOT, "teams")
GROUP_A = {"mexico", "south-africa", "korea-republic", "czechia"}
MARKER = "<!-- v6.5.1 funfacts cards layout (basics + trivia) -->"

# Trivia-card labels, derived per team from the existing 4 bullets in each
# team's <ol class="fun-facts-list">. Order matches the source bullet order.
# Labels are 1-3 words, headline-cased, and classify the bullet content.
TRIVIA_LABELS = {
    "algeria": [
        "AFCON 2019 Title", "Best Finish", "Drought Ended", "Iconic Upset",
    ],
    "argentina": [
        "Defending Champions", "Messi's Sixth", "Title Count", "All-Time Record",
    ],
    "australia": [
        "AFC Era Run", "First WC Win", "Cahill's Goals", "Jedinak's Hat-Trick",
    ],
    "austria": [
        "Drought Ended", "Two Semifinals", "Alaba's Trophies", "Euro 2024 Run",
    ],
    "belgium": [
        "Best Finish", "Ranking Streak", "Top Scorer", "Brazil Upset",
    ],
    "bosnia-and-herzegovina": [
        "Second Tournament", "Top Scorer", "Champions League Pedigree", "Young Federation",
    ],
    "brazil": [
        "Perfect Attendance", "Title Count", "Mexico Record", "Pelé's Trophies",
    ],
    "canada": [
        "Tournament History", "Davies' Story", "Nations League", "BC Place Host",
    ],
    "cape-verde": [
        "Tournament Debut", "Smallest Ever", "Continental Best", "Diaspora Squad",
    ],
    "colombia": [
        "Copa 2024 Final", "Golden Boot", "Iconic Squad", "Tragedy of '94",
    ],
    "croatia": [
        "Recent Finals", "Ballon d'Or", "Population Note", "Independence Debut",
    ],
    "curacao": [
        "Smallest Nation", "Federation Age", "Diaspora Squad", "Continental Title",
    ],
    "dr-congo": [
        "1974 Memory", "Drought Ended", "AFCON 2024 Semi", "Les Léopards",
    ],
    "ecuador": [
        "Best Finish", "Record Transfer", "Altitude Edge", "Top Scorer",
    ],
    "egypt": [
        "Tournament History", "Salah's Record", "AFCON Kings", "2018 Backstory",
    ],
    "england": [
        "1966 Title", "Tuchel Era", "Kane's Golden Boot", "60-Year Drought",
    ],
    "france": [
        "Back-to-Back Finals", "Mbappé's Hat-Trick", "Title Count", "Mbappé Watch",
    ],
    "germany": [
        "Title Count", "Finals Record", "7-1 Mineirazo", "Klose's Record",
    ],
    "ghana": [
        "Heartbreak 2010", "Recent Run", "Kudus Move", "African Goal Leader",
    ],
    "haiti": [
        "1974 Memory", "Sanon's Goal", "Caribbean First", "Drought Ended",
    ],
    "iran": [
        "Group-Stage Wall", "2022 Win", "Iran vs USA '98", "Taremi's Form",
    ],
    "iraq": [
        "Drought Ended", "2007 Asian Cup", "1986 Memory", "Neutral Venues",
    ],
    "ivory-coast": [
        "AFCON 2023 Title", "AFCON Timing", "Drogba's Legacy", "Golden Generation",
    ],
    "japan": [
        "2022 Upsets", "Recent Run", "R16 Ceiling", "J-League Era",
    ],
    "jordan": [
        "Tournament Debut", "2024 Asian Cup", "Past Near-Miss", "Coaching Lineage",
    ],
    "morocco": [
        "African Semifinal", "Defensive Wall", "Hakimi's Story", "Spain Shootout",
    ],
    "netherlands": [
        "Three Finals", "Total Football", "Van Persie's Header", "Bergkamp's Volley",
    ],
    "new-zealand": [
        "Undefeated 2010", "Tournament History", "OFC Path", "Wood's Milestone",
    ],
    "norway": [
        "Drought Ended", "Haaland Debut", "Brazil Record", "Ødegaard's Debut",
    ],
    "panama": [
        "2018 Debut", "Gold Cup Final", "National Holiday", "Tournament History",
    ],
    "paraguay": [
        "Best Finish", "CONMEBOL Note", "Drought Ended", "Chilavert's Goals",
    ],
    "portugal": [
        "Ronaldo's Age", "Ronaldo's Record", "Euro 2016 Title", "Best Finish",
    ],
    "qatar": [
        "Asian Cup Champs", "2022 Hosts", "Afif's Hat-Trick", "Lusail Stadium",
    ],
    "saudi-arabia": [
        "Argentina Upset", "Al-Dawsari's Goal", "Tournament History", "2034 Hosts",
    ],
    "scotland": [
        "Group-Stage Wall", "Drought Ended", "Hampden Park", "Gemmill's Goal",
    ],
    "senegal": [
        "AFCON 2022 Title", "2002 Upset", "Mané's Awards", "Best Finish",
    ],
    "spain": [
        "Euro 2024 Title", "Yamal Record", "2010 Title", "Triple Crown",
    ],
    "sweden": [
        "1958 Final", "Post-Zlatan Era", "Isak's Debut", "Drought Ended",
    ],
    "switzerland": [
        "R16 Streak", "1954 Goal Fest", "Xhaka Brothers", "Home Fortress",
    ],
    "tunisia": [
        "Group-Stage Wall", "France Upset", "African First", "Mejbri's Story",
    ],
    "turkey": [
        "Best Finish", "Fastest WC Goal", "Drought Ended", "Güler's Rise",
    ],
    "united-states": [
        "1994 Hosts", "Final at MetLife", "Best Finish", "Pulisic's Record",
    ],
    "uruguay": [
        "Two Titles", "Maracanazo", "Population Note", "Valverde Milestone",
    ],
    "uzbekistan": [
        "Tournament Debut", "Near-Miss History", "Best Continental", "Shomurodov's Goal",
    ],
}


# -----------------------------------------------------------------------------
# Regexes
# -----------------------------------------------------------------------------

# Match the full Squad panel block (comment + section) so we can rebuild it.
# This is the same pattern build_team_pages_v65.py uses.
SQUAD_PANEL_RE = re.compile(
    r'(?:    <!-- v6\.5 squad populated[^\n]*\n)?'
    r'    <!-- Squad \(v6\.4 merged from former Rosters \+ Stats[^>]*?\) -->\s*\n'
    r'    <section class="tab-panel" data-panel="squad">'
    r'.*?'
    r'</section>',
    re.DOTALL,
)

# Match the existing Fun Facts panel (pre-v6.5.1 = <ol> layout).
FUNFACTS_PANEL_RE = re.compile(
    r'    <!-- Fun Facts -->\s*\n'
    r'    <section class="tab-panel" data-panel="funfacts">'
    r'.*?'
    r'</section>',
    re.DOTALL,
)

# Extract the 4 Pre-tournament profile cards (label + value) out of the
# current Squad panel so we can re-emit them inside Fun Facts.
PROFILE_CARDS_RE = re.compile(
    r'<div class="stat-card">\s*'
    r'<div class="stat-label">(?P<label>.*?)</div>\s*'
    r'<div class="stat-value">(?P<value>.*?)</div>\s*'
    r'</div>',
    re.DOTALL,
)

# Extract the 4 trivia bullets out of the current Fun Facts <ol>.
BULLET_RE = re.compile(r'<li>(?P<text>.*?)</li>', re.DOTALL)


# -----------------------------------------------------------------------------
# Builders
# -----------------------------------------------------------------------------

def build_cleaned_squad_panel():
    """Return the v6.5.1 Squad panel HTML: wrapper + placeholder only."""
    return (
        '    <!-- Squad (v6.4 merged from former Rosters + Stats; v6.5.1 profile cards moved to Fun Facts) -->\n'
        '    <section class="tab-panel" data-panel="squad">\n'
        '      <div class="panel-head">\n'
        '        <h2>Squad</h2>\n'
        '        <p class="deck">Final 26-man squad and tournament statistics. '
        'The per-player table lands once the federation confirms.</p>\n'
        '      </div>\n'
        '      <div class="tab-empty" style="margin-top:1.25rem">\n'
        '        Squad list arrives in v6.5.x once the federation confirms '
        'the final 26. FIFA submission deadline: June 1, 2026.\n'
        '      </div>\n'
        '    </section>'
    )


def build_funfacts_panel(basics, trivia, slug):
    """Build the v6.5.1 Fun Facts panel: 8-card grid (basics + trivia)."""
    if len(basics) != 4:
        raise ValueError(f"{slug}: expected 4 basics cards, got {len(basics)}")
    if len(trivia) != 4:
        raise ValueError(f"{slug}: expected 4 trivia bullets, got {len(trivia)}")
    labels = TRIVIA_LABELS.get(slug)
    if not labels or len(labels) != 4:
        raise ValueError(f"{slug}: missing 4 trivia labels in TRIVIA_LABELS")

    lines = []
    lines.append('    <!-- Fun Facts (v6.5.1 card-grid layout) -->')
    lines.append(f'    {MARKER}')
    lines.append('    <section class="tab-panel" data-panel="funfacts">')
    lines.append('      <div class="panel-head">')
    lines.append('        <h2>Fun Facts</h2>')
    lines.append('      </div>')
    lines.append('        <div class="team-stats-grid">')
    # Basics first (4 cards, untouched labels)
    for label, value in basics:
        lines.append('          <div class="stat-card">')
        lines.append(f'            <div class="stat-label">{label}</div>')
        lines.append(f'            <div class="stat-value">{value}</div>')
        lines.append('          </div>')
    # Trivia next (4 cards, derived labels)
    for label, text in zip(labels, trivia):
        lines.append('          <div class="stat-card">')
        lines.append(f'            <div class="stat-label">{label}</div>')
        lines.append(f'            <div class="stat-value">{text}</div>')
        lines.append('          </div>')
    lines.append('        </div></section>')
    return '\n'.join(lines)


# -----------------------------------------------------------------------------
# Per-team patch
# -----------------------------------------------------------------------------

def patch_team_page(page_path, dry_run=False):
    slug = os.path.basename(page_path)[:-5]
    with open(page_path, encoding="utf-8") as f:
        src = f.read()

    if MARKER in src:
        return ("SKIP", f"{slug}: already patched (marker present)")

    sq = SQUAD_PANEL_RE.search(src)
    if not sq:
        return ("FAIL", f"{slug}: Squad panel regex did not match")
    ff = FUNFACTS_PANEL_RE.search(src)
    if not ff:
        return ("FAIL", f"{slug}: Fun Facts panel regex did not match")

    basics = [
        (m.group("label").strip(), m.group("value").strip())
        for m in PROFILE_CARDS_RE.finditer(sq.group(0))
    ]
    trivia = [m.group("text").strip() for m in BULLET_RE.finditer(ff.group(0))]

    if len(basics) != 4:
        return ("FAIL", f"{slug}: expected 4 profile cards in Squad, got {len(basics)}")
    if len(trivia) != 4:
        return ("FAIL", f"{slug}: expected 4 bullets in Fun Facts, got {len(trivia)}")

    new_squad = build_cleaned_squad_panel()
    try:
        new_funfacts = build_funfacts_panel(basics, trivia, slug)
    except ValueError as e:
        return ("FAIL", str(e))

    # Substitute in order. Do the later one (funfacts) first so the indexes
    # of the earlier one (squad) stay valid.
    if ff.start() > sq.start():
        new_src = (
            src[: ff.start()] + new_funfacts + src[ff.end():]
        )
        sq2 = SQUAD_PANEL_RE.search(new_src)  # re-scan in case offsets shifted
        if not sq2:
            return ("FAIL", f"{slug}: lost Squad match after Fun Facts swap")
        new_src = new_src[: sq2.start()] + new_squad + new_src[sq2.end():]
    else:
        new_src = src[: sq.start()] + new_squad + src[sq.end():]
        ff2 = FUNFACTS_PANEL_RE.search(new_src)
        if not ff2:
            return ("FAIL", f"{slug}: lost Fun Facts match after Squad swap")
        new_src = new_src[: ff2.start()] + new_funfacts + new_src[ff2.end():]

    if dry_run:
        return ("DRY", f"{slug}: would patch")

    with open(page_path, 'w', encoding='utf-8') as f:
        f.write(new_src)
    return ("OK", f"{slug}: patched")


# -----------------------------------------------------------------------------
# Driver
# -----------------------------------------------------------------------------

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--only", nargs="*", help="Run only the given team slugs")
    args = p.parse_args()

    if not os.path.isdir(TEAMS_DIR):
        print(f"teams/ not found at {TEAMS_DIR}", file=sys.stderr)
        sys.exit(2)

    targets = sorted(
        f[:-5] for f in os.listdir(TEAMS_DIR)
        if f.endswith(".html") and f[:-5] not in GROUP_A
    )
    if args.only:
        targets = [s for s in targets if s in set(args.only)]

    if not targets:
        print("No target team pages found", file=sys.stderr)
        sys.exit(2)

    print(f"Patching {len(targets)} team pages (dry_run={args.dry_run})")
    results = {"OK": 0, "DRY": 0, "SKIP": 0, "FAIL": 0}
    failures = []
    for slug in targets:
        path = os.path.join(TEAMS_DIR, slug + ".html")
        status, msg = patch_team_page(path, dry_run=args.dry_run)
        results[status] = results.get(status, 0) + 1
        marker = {"OK": "✓", "DRY": "·", "SKIP": "↷", "FAIL": "✗"}.get(status, "?")
        print(f"  {marker} {msg}")
        if status == "FAIL":
            failures.append(msg)

    print()
    print(f"Summary: OK={results.get('OK', 0)} DRY={results.get('DRY', 0)} "
          f"SKIP={results.get('SKIP', 0)} FAIL={results.get('FAIL', 0)}")
    if failures:
        print("Failures:")
        for f in failures:
            print(f"  - {f}")
        sys.exit(1)


if __name__ == "__main__":
    main()
