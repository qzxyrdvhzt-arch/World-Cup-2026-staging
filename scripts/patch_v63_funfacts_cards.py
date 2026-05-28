#!/usr/bin/env python3
"""
patch_v63_funfacts_cards.py — v6.3 review-pass cosmetic patch.

Replaces the Fun Facts panel on the 4 Group A team profile pages with a
card-grid layout (reusing the existing .team-stats-grid + .stat-card CSS
that already exists in each file). Each team gets 8 cards: 4 derived from
the original trivia bullets + 4 derived from the former Stats cards. Card
labels are short (1-3 words). Em-dashes scrubbed per [[writing-style-no-ai-tells]].

Heading changes from "Four things you didn't know" → "Fun Facts" (no deck).

Idempotent: uses a marker substring to skip files already patched.

Usage:
    cd "/Users/danielstephenson/Documents/Claude/Projects/World Cup 2026"
    python3 scripts/patch_v63_funfacts_cards.py
"""

import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEAMS_DIR = os.path.join(REPO_ROOT, "teams")
MARKER = "<!-- v6.3 funfacts cards layout r2 (basics-first order) -->"

# Each team: 8 (label, value) tuples. v6.3 r2 reorder per Chloe — the four
# "basics" cards (FIFA Ranking, Qualification Path, Most Recent World Cup,
# Player to Watch) lead, then the four historical trivia cards follow.
# Em-dashes scrubbed per [[writing-style-no-ai-tells]].
FACTS = {
    "mexico": [
        # Basics first
        ("FIFA Ranking",          "#16 (April 1, 2026 update)."),
        ("Qualification Path",    "Automatic, as a co-host nation."),
        ("Most Recent World Cup", "Group-stage exit at Qatar 2022. First time El Tri failed to reach the Round of 16 since 1978."),
        ("Player to Watch",       "Santiago Giménez (AC Milan, formerly Feyenoord), El Tri's modern No. 9."),
        # Historical trivia
        ("World Cup History",     "Mexico has appeared at 18 World Cups, more than any other CONCACAF nation."),
        ("Stadium Trivia",        "Estadio Banorte becomes the only stadium ever to host three World Cup opening matches (1970, 1986, 2026)."),
        ("Knockout Streak",       "El Tri reached the Round of 16 at every World Cup from 1994 through 2018, seven cycles in a row."),
        ("Best Finish",           "Mexico's best-ever finish was the quarterfinals on home soil in 1970 and again in 1986."),
    ],
    "korea-republic": [
        # Basics first
        ("FIFA Ranking",          "#25 (April 1, 2026 update)."),
        ("Qualification Path",    "AFC third round, second in Group B behind Iraq, ahead of Jordan."),
        ("Most Recent World Cup", "Round of 16 at Qatar 2022. Lost 4-1 to Brazil after stunning Portugal 2-1 to advance."),
        ("Player to Watch",       "Son Heung-min (LA FC), captain, making his fourth straight World Cup at age 33."),
        # Historical trivia
        ("Best Finish",           "South Korea reached the World Cup semifinals as co-hosts in 2002, still the best-ever finish by an Asian nation."),
        ("Premier League First",  "Son Heung-min became the first Asian player to win the Premier League Golden Boot, sharing it with Mohamed Salah in 2021–22."),
        ("Qualifying Streak",     "Korea Republic has now qualified for 11 straight World Cups dating to 1986, the longest run in Asia."),
        ("Defining Moment",       "Their 2–1 group-stage win over Germany in 2018 eliminated the defending champions in Kazan."),
    ],
    "czechia": [
        # Basics first
        ("FIFA Ranking",          "#41 (April 1, 2026 update)."),
        ("Qualification Path",    "UEFA Group L runner-up behind Croatia, ahead of Albania and the Faroes."),
        ("Most Recent World Cup", "First finals appearance since 2006. Eight cycles without qualifying, the longest drought in Czech / Czechoslovak history."),
        ("Player to Watch",       "Patrik Schick (Bayer Leverkusen), Euro 2020 Golden Boot co-winner, finally on the World Cup stage at age 30."),
        # Historical trivia
        ("Czechoslovak History",  "Czechoslovakia reached two World Cup finals (1934, 1962) before the country split in 1993."),
        ("Schick's Stunner",      "Patrik Schick's halfway-line lob against Scotland at Euro 2020 was officially measured at 49.7 metres, a tournament record."),
        ("First Since 2006",      "This is Czechia's first World Cup since 2006, ending a 20-year drought."),
        ("Czech Ballon d'Or",     "Pavel Nedvěd's 2003 Ballon d'Or remains the only one ever won by a Czech player."),
    ],
    "south-africa": [
        # Basics first
        ("FIFA Ranking",          "#60 (April 1, 2026 update), 11th in CAF."),
        ("Qualification Path",    "CAF Group C winners ahead of Nigeria. South Africa's first qualification since the 2010 home tournament."),
        ("Most Recent World Cup", "2010 group-stage exit on home soil despite a 2-1 win over France in the final match. First host nation to miss the Round of 16."),
        ("Player to Watch",       "Lyle Foster (Burnley), the 25-year-old striker leading Bafana's first World Cup attack in 16 years."),
        # Historical trivia
        ("First Since 2010",      "First World Cup appearance since hosting in 2010, ending a 16-year absence."),
        ("Host Curse",            "Bafana Bafana remain the only host nation in World Cup history to be eliminated in the group stage."),
        ("Mandela Moment",        "South Africa won the 1996 Africa Cup of Nations on home soil. Nelson Mandela handed the trophy to captain Neil Tovey."),
        ("Recent Form",           "Their AFCON 2023 third-place finish in Ivory Coast was their best continental performance in 23 years."),
    ],
}


def html_escape(s):
    return (s
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;"))


def render_funfacts_panel(team_key):
    facts = FACTS[team_key]
    lines = []
    lines.append('    <!-- Fun Facts (v6.3 card-grid layout) -->')
    lines.append('    <section class="tab-panel" data-panel="funfacts">')
    lines.append('      <div class="panel-head">')
    lines.append('        <h2>Fun Facts</h2>')
    lines.append('      </div>')
    lines.append('        <div class="team-stats-grid">')
    for label, value in facts:
        lines.append('          <div class="stat-card">')
        lines.append(f'            <div class="stat-label">{html_escape(label)}</div>')
        lines.append(f'            <div class="stat-value">{html_escape(value)}</div>')
        lines.append('          </div>')
    lines.append('        </div>')
    lines.append('    </section>')
    return "\n".join(lines) + "\n"


# Pattern that matches the v6.3-cards funfacts panel (the one already on
# disk after the r1 patch). Anchored to the v6.3 card-grid comment.
FUNFACTS_RE = re.compile(
    r'    <!-- Fun Facts(?: \(v6\.3 card-grid layout\))? -->\s*\n'
    r'\s*<section class="tab-panel" data-panel="funfacts">.*?</section>\s*\n',
    re.DOTALL,
)
OLD_R1_MARKER = "<!-- v6.3 funfacts cards layout -->"


def patch_file(team_key):
    path = os.path.join(TEAMS_DIR, f"{team_key}.html")
    with open(path, encoding="utf-8") as f:
        src = f.read()

    if MARKER in src:
        print(f"  SKIP {team_key}.html (already patched)")
        return False

    m = FUNFACTS_RE.search(src)
    if not m:
        print(f"  FAIL {team_key}.html: current funfacts panel pattern not matched")
        return False

    new_panel = render_funfacts_panel(team_key)
    src = src[:m.start()] + new_panel + src[m.end():]

    # If the r1 marker is present (it should be, since we built on r1), upgrade
    # it to the r2 marker in place. Otherwise insert a fresh r2 marker after
    # the Sprint 2+8 migration marker.
    if OLD_R1_MARKER in src:
        src = src.replace(OLD_R1_MARKER, MARKER, 1)
    else:
        src = src.replace(
            "<!-- v6.3 Sprint 2+8 migration applied -->",
            f"<!-- v6.3 Sprint 2+8 migration applied -->\n{MARKER}",
            1,
        )

    with open(path, "w", encoding="utf-8") as f:
        f.write(src)
    n = len(FACTS[team_key])
    print(f"  OK   {team_key}.html ({n} cards)")
    return True


def main():
    print("v6.3 review-pass — Fun Facts cards layout")
    print(f"Working in: {TEAMS_DIR}\n")
    n_ok = 0
    for team_key in ["mexico", "korea-republic", "czechia", "south-africa"]:
        if patch_file(team_key):
            n_ok += 1
    print(f"\nPatched {n_ok}/4 team pages.")
    return 0 if n_ok == 4 else 1


if __name__ == "__main__":
    sys.exit(main())
