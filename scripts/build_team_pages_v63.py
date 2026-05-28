#!/usr/bin/env python3
"""
build_team_pages_v63.py — v6.3 Sprint 2 + Sprint 8 combined migration.

Surgical edits across the 4 Group A team profile pages
(Mexico / Korea Republic / Czechia / South Africa) to:

1. Insert "Rosters" tab between "Standings" and "Stats" in the tab strip.
2. Add 'rosters' to the tab-switcher JS allowed-hash list.
3. Insert a new <section data-panel="rosters"> panel between standings + stats.
   - For Korea Republic: full 26-man squad in a table (name + club; age + caps
     marked TBD until next data backfill pass).
   - For Mexico / Czechia / South Africa: status card with the federation's
     announcement date + "Squad data lands in v6.3.x" footer.
4. Replace the existing <section data-panel="stats"> contents with the new
   player-stats table scaffold (per-player Goals / Assists / Minutes / Y / R,
   all dashes pre-kickoff).
5. Append migrated former-Stats cards (FIFA Ranking, Path, Last WC, Player to
   Watch) as bullets 5-8 in the Fun Facts <ol>. FIFA Ranking line uses real
   numerical rank, not the banded text.

Idempotent: re-running won't double-apply edits (uses a marker substring per
edit and skips if already present).

Usage:
    cd "/Users/danielstephenson/Documents/Claude/Projects/World Cup 2026"
    python3 scripts/build_team_pages_v63.py
"""

import os
import re
import sys
import textwrap

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEAMS_DIR = os.path.join(REPO_ROOT, "teams")

# -----------------------------------------------------------------------------
# Per-team configuration. FIFA ranks are April 1, 2026 official update.
# Squad announcement dates per federation press releases as of 2026-05-26.
# Korea Republic = only Group A team with final squad confirmed; others ship as
# placeholder cards in v6.3 and get full roster backfill in v6.3.1+.
# -----------------------------------------------------------------------------

TEAMS = {
    "mexico": {
        "name": "Mexico",
        "fifa_rank": 16,
        "squad_status": {
            "headline": "Final 26-man squad announcement: June 1, 2026",
            "deck": (
                "Mexico submitted a 55-man preliminary list on May 12, cut to "
                "51 on May 23. Manager Javier Aguirre names the final 26 on "
                "June 1 after the Australia (May 29) and Serbia (June 4) "
                "friendlies."
            ),
        },
        "fun_facts_appendix": [
            "FIFA ranking: #16 in the world (April 1, 2026 update).",
            "Qualification path: automatic, as a co-host nation.",
            "Most recent World Cup: group-stage exit at Qatar 2022 — first time El Tri failed to reach the Round of 16 since 1978.",
            "Player to watch: Santiago Giménez (AC Milan / formerly Feyenoord), El Tri's modern No. 9.",
        ],
    },
    "korea-republic": {
        "name": "Korea Republic",
        "fifa_rank": 25,
        "squad_status": {
            "headline": "Final 26-man squad confirmed: May 16, 2026",
            "deck": (
                "Head coach Hong Myung-bo named the final 26 ten days before "
                "the FIFA submission deadline. Son Heung-min (LA FC) named "
                "captain; Kim Min-jae (Bayern Munich) leads the back line. "
                "Full table below."
            ),
        },
        # Korea Republic 26-man final squad announced May 16, 2026 by Hong
        # Myung-bo. Name + club verified via beIN SPORTS + Goal.com + Olympics.com.
        # Age + caps will be backfilled in v6.3.1 once a single verified source
        # (Wikipedia squads page) has the per-player data parsed cleanly.
        "roster": [
            # Goalkeepers
            {"pos": "GK", "name": "Kim Seung-gyu",   "club": "FC Tokyo (JPN)"},
            {"pos": "GK", "name": "Jo Hyeon-woo",    "club": "Ulsan HD (KOR)"},
            {"pos": "GK", "name": "Song Bum-keun",   "club": "Jeonbuk Hyundai Motors (KOR)"},
            # Defenders
            {"pos": "DF", "name": "Kim Min-jae",     "club": "Bayern Munich (GER)"},
            {"pos": "DF", "name": "Kim Moon-hwan",   "club": "Daejeon Hana Citizen (KOR)"},
            {"pos": "DF", "name": "Seol Young-woo",  "club": "Red Star Belgrade (SRB)"},
            {"pos": "DF", "name": "Cho Yu-min",      "club": "Sharjah (UAE)"},
            {"pos": "DF", "name": "Lee Tae-seok",    "club": "Austria Wien (AUT)"},
            {"pos": "DF", "name": "Park Jin-seob",   "club": "Zhejiang FC (CHN)"},
            {"pos": "DF", "name": "Kim Tae-hyeon",   "club": "Kashima Antlers (JPN)"},
            {"pos": "DF", "name": "Lee Han-beom",    "club": "Midtjylland (DEN)"},
            {"pos": "DF", "name": "Jens Castrop",    "club": "Borussia Mönchengladbach (GER)"},
            {"pos": "DF", "name": "Lee Ki-hyuk",     "club": "Gangwon FC (KOR)"},
            # Midfielders
            {"pos": "MF", "name": "Lee Jae-sung",    "club": "Mainz 05 (GER)"},
            {"pos": "MF", "name": "Hwang Hee-chan",  "club": "Wolverhampton Wanderers (ENG)"},
            {"pos": "MF", "name": "Hwang In-beom",   "club": "Feyenoord (NED)"},
            {"pos": "MF", "name": "Lee Kang-in",     "club": "Paris Saint-Germain (FRA)"},
            {"pos": "MF", "name": "Paik Seung-ho",   "club": "Birmingham City (ENG)"},
            {"pos": "MF", "name": "Kim Jin-gyu",     "club": "Jeonbuk Hyundai Motors (KOR)"},
            {"pos": "MF", "name": "Lee Dong-gyeong", "club": "Ulsan HD (KOR)"},
            {"pos": "MF", "name": "Bae Jun-ho",      "club": "Stoke City (ENG)"},
            {"pos": "MF", "name": "Eom Ji-sung",     "club": "Swansea City (WAL)"},
            {"pos": "MF", "name": "Yang Hyun-jun",   "club": "Celtic (SCO)"},
            # Forwards
            {"pos": "FW", "name": "Son Heung-min",   "club": "LA FC (USA)", "captain": True},
            {"pos": "FW", "name": "Cho Gue-sung",    "club": "Midtjylland (DEN)"},
            {"pos": "FW", "name": "Oh Hyeon-gyu",    "club": "Beşiktaş (TUR)"},
        ],
        "fun_facts_appendix": [
            "FIFA ranking: #25 in the world (April 1, 2026 update).",
            "Qualification path: AFC third round, second in Group B behind Iraq, ahead of Jordan.",
            "Most recent World Cup: Round of 16 at Qatar 2022 — lost 4-1 to Brazil after stunning Portugal 2-1 to advance.",
            "Player to watch: Son Heung-min (LA FC) — captain, making his fourth straight World Cup at age 33.",
        ],
    },
    "czechia": {
        "name": "Czechia",
        "fifa_rank": 41,
        "squad_status": {
            "headline": "Final 26-man squad announcement: May 31, 2026",
            "deck": (
                "Czechia submitted a 54-man preliminary list on May 12, cut "
                "to 29 on May 21. Head coach Miroslav Koubek names the final "
                "26 on May 31, immediately before the squad gathers for camp."
            ),
        },
        "fun_facts_appendix": [
            "FIFA ranking: #41 in the world (April 1, 2026 update).",
            "Qualification path: UEFA Group L runner-up behind Croatia, ahead of Albania and the Faroes.",
            "Most recent World Cup: first finals appearance since 2006 — eight cycles without qualifying, the longest drought in Czech / Czechoslovak history.",
            "Player to watch: Patrik Schick (Bayer Leverkusen) — Euro 2020 Golden Boot co-winner, finally on the World Cup stage at age 30.",
        ],
    },
    "south-africa": {
        "name": "South Africa",
        "fifa_rank": 60,
        "squad_status": {
            "headline": "Final 26-man squad announcement: May 27, 2026",
            "deck": (
                "Bafana coach Hugo Broos submitted a 32-man preliminary on "
                "May 21. The final 26 is unveiled May 27 in Pretoria at the "
                "Sefako Makgatho Presidential Guest House. Send-off friendly "
                "vs. Nicaragua at Orlando Stadium, May 29."
            ),
        },
        "fun_facts_appendix": [
            "FIFA ranking: #60 in the world (April 1, 2026 update) — 11th in CAF.",
            "Qualification path: CAF Group C winners ahead of Nigeria — South Africa's first qualification since the 2010 home tournament.",
            "Most recent World Cup: 2010 group-stage exit on home soil despite a 2-1 win over France in the final match — first host nation to miss the Round of 16.",
            "Player to watch: Lyle Foster (Burnley) — the 25-year-old striker leading Bafana's first World Cup attack in 16 years.",
        ],
    },
}

# -----------------------------------------------------------------------------
# Edit templates
# -----------------------------------------------------------------------------

# Marker substring inside the file that tells us the v6.3 migration already ran.
MIGRATION_MARKER = "<!-- v6.3 Sprint 2+8 migration applied -->"

# Edit 1: tab strip — insert Rosters button between Standings + Stats
TAB_STRIP_OLD = '''    <button class="tab-btn" data-tab="standings">Standings</button>
    <button class="tab-btn" data-tab="stats">Stats</button>'''
TAB_STRIP_NEW = '''    <button class="tab-btn" data-tab="standings">Standings</button>
    <button class="tab-btn" data-tab="rosters">Rosters</button>
    <button class="tab-btn" data-tab="stats">Stats</button>'''

# Edit 2: tab-switcher JS allowed-hash list — add 'rosters'
JS_HASH_OLD = "['matches','standings','stats','articles','funfacts']"
JS_HASH_NEW = "['matches','standings','rosters','stats','articles','funfacts']"


def render_roster_panel(team_key, team_cfg):
    """Build the new <section data-panel="rosters"> HTML for a single team."""
    name = team_cfg["name"]
    status = team_cfg["squad_status"]
    has_roster = "roster" in team_cfg

    body = []
    body.append('    <!-- Rosters (v6.3) -->')
    body.append('    <section class="tab-panel" data-panel="rosters">')
    body.append('      <div class="panel-head">')
    body.append(f'        <h2>{name}\'s 26-man squad</h2>')
    body.append(f'        <p class="deck">{status["headline"]}.</p>')
    body.append('      </div>')

    body.append(f'      <p class="tab-footnote">{status["deck"]}</p>')

    if has_roster:
        # Render full Name + Club table; Age + Caps marked "—" pending v6.3.1
        body.append('      <div class="wc-standings-wrap" style="margin-top:1.25rem">')
        body.append('        <table class="wc-standings roster-table">')
        body.append('          <thead>')
        body.append('            <tr>')
        body.append('              <th style="text-align:left;padding-left:1.2rem">Pos</th>')
        body.append('              <th style="text-align:left">Player</th>')
        body.append('              <th>Age</th>')
        body.append('              <th style="text-align:left">Club</th>')
        body.append('              <th>Caps</th>')
        body.append('            </tr>')
        body.append('          </thead>')
        body.append('          <tbody>')
        for p in team_cfg["roster"]:
            captain_tag = ' <span style="color:var(--accent);font-weight:800" title="Captain">(C)</span>' if p.get("captain") else ''
            body.append('            <tr>')
            body.append(f'              <td style="text-align:left;padding-left:1.2rem;font-weight:700;color:var(--ink-muted);font-size:0.78rem">{p["pos"]}</td>')
            body.append(f'              <td style="text-align:left">{p["name"]}{captain_tag}</td>')
            body.append('              <td style="color:var(--ink-muted)">—</td>')
            body.append(f'              <td style="text-align:left;color:var(--ink-soft);font-size:0.86rem">{p["club"]}</td>')
            body.append('              <td style="color:var(--ink-muted)">—</td>')
            body.append('            </tr>')
        body.append('          </tbody>')
        body.append('        </table>')
        body.append('      </div>')
        body.append('      <p class="tab-footnote" style="margin-top:1rem">Player ages and senior international caps backfill in v6.3.1 from FIFA\'s verified squad table. Captain marked (C).</p>')
    else:
        # Placeholder card for teams whose final squad hasn\'t dropped yet
        body.append('      <div class="tab-empty" style="margin-top:1.25rem">')
        body.append(f'        Squad data lands in v6.3.x once the federation confirms the final 26.')
        body.append('      </div>')

    body.append('    </section>')
    return '\n'.join(body) + '\n'


def render_stats_panel(team_key, team_cfg):
    """Build the replacement <section data-panel="stats"> contents.

    The old 4-card "Pre-tournament profile" is gone (moved into Fun Facts).
    The new Stats tab is a per-player table scaffold (Goals / Assists / Minutes
    / Yellows / Reds, all dashes pre-kickoff).
    """
    name = team_cfg["name"]
    has_roster = "roster" in team_cfg

    lines = []
    lines.append('      <div class="panel-head">')
    lines.append('        <h2>Tournament statistics</h2>')
    lines.append(f'        <p class="deck">Per-player tournament numbers for {name}. Resets to zero before kickoff on June 11, 2026; ESPN-driven updates land after each {name} match.</p>')
    lines.append('      </div>')

    if has_roster:
        lines.append('        <div class="wc-standings-wrap">')
        lines.append('          <table class="wc-standings">')
        lines.append('            <thead>')
        lines.append('              <tr>')
        lines.append('                <th style="text-align:left;padding-left:1.2rem">Player</th>')
        lines.append('                <th>G</th>')
        lines.append('                <th>A</th>')
        lines.append('                <th>Min</th>')
        lines.append('                <th>Y</th>')
        lines.append('                <th>R</th>')
        lines.append('              </tr>')
        lines.append('            </thead>')
        lines.append('            <tbody>')
        for p in team_cfg["roster"]:
            lines.append('              <tr>')
            lines.append(f'                <td style="text-align:left;padding-left:1.2rem">{p["name"]}</td>')
            for _ in range(5):
                lines.append('                <td style="color:var(--ink-muted)">0</td>')
            lines.append('              </tr>')
        lines.append('            </tbody>')
        lines.append('          </table>')
        lines.append('        </div>')
        lines.append('        <p class="tab-footnote">G = Goals · A = Assists · Min = Minutes played · Y = Yellow cards · R = Red cards. Live numbers from ESPN drop once Korea Republic plays their first match (vs. Czechia, June 11).</p>')
    else:
        # No roster yet → empty scaffold with explainer
        lines.append('        <div class="tab-empty">')
        lines.append('          Per-player statistics table seeds at the same time the final squad is confirmed. Scoreboard goes live at kickoff on June 11, 2026.')
        lines.append('        </div>')

    return '\n'.join(lines) + '\n'


def render_fun_facts_appendix(team_cfg):
    """4 new <li> rows to append inside the existing <ol class="fun-facts-list">."""
    out = []
    for fact in team_cfg["fun_facts_appendix"]:
        out.append(f'          <li>{fact}</li>')
    return '\n'.join(out)


# -----------------------------------------------------------------------------
# File rewriter
# -----------------------------------------------------------------------------

def migrate_file(team_key, team_cfg):
    """Apply all v6.3 edits to a single /teams/{slug}.html file in place."""
    path = os.path.join(TEAMS_DIR, f"{team_key}.html")
    if not os.path.exists(path):
        print(f"  SKIP {team_key}.html (not found at {path})", file=sys.stderr)
        return False

    with open(path, "r", encoding="utf-8") as fh:
        src = fh.read()

    if MIGRATION_MARKER in src:
        print(f"  SKIP {team_key}.html (v6.3 marker already present)")
        return False

    # --- Edit 1: tab strip
    if TAB_STRIP_OLD not in src:
        print(f"  FAIL {team_key}.html — tab strip pattern not found", file=sys.stderr)
        return False
    src = src.replace(TAB_STRIP_OLD, TAB_STRIP_NEW, 1)

    # --- Edit 2: JS hash allowed-list
    if JS_HASH_OLD not in src:
        print(f"  FAIL {team_key}.html — JS hash list pattern not found", file=sys.stderr)
        return False
    src = src.replace(JS_HASH_OLD, JS_HASH_NEW, 1)

    # --- Edit 3: insert Rosters panel between standings panel close and stats panel open
    # Anchor: '<!-- Stats -->\n    <section class="tab-panel" data-panel="stats">'
    stats_anchor = '    <!-- Stats -->\n    <section class="tab-panel" data-panel="stats">'
    if stats_anchor not in src:
        print(f"  FAIL {team_key}.html — stats anchor not found", file=sys.stderr)
        return False
    roster_panel_html = render_roster_panel(team_key, team_cfg)
    src = src.replace(stats_anchor, roster_panel_html + stats_anchor, 1)

    # --- Edit 4: replace Stats panel body
    # The Stats panel pattern is:
    #   <section class="tab-panel" data-panel="stats">
    #     <div class="panel-head"> ... </div>
    #     <div class="team-stats-grid"> ... </div>
    #     <p class="tab-footnote"> ... </p>
    #   </section>
    # We replace from <section ...> through </section> with our scaffold.
    stats_pattern = re.compile(
        r'(<section class="tab-panel" data-panel="stats">)\s*'
        r'.*?'
        r'(\s*</section>)',
        re.DOTALL,
    )
    if not stats_pattern.search(src):
        print(f"  FAIL {team_key}.html — stats panel pattern not matchable", file=sys.stderr)
        return False
    new_stats_body = render_stats_panel(team_key, team_cfg)
    src = stats_pattern.sub(
        lambda m: m.group(1) + '\n' + new_stats_body + m.group(2),
        src,
        count=1,
    )

    # --- Edit 5: append migrated cards as bullets inside Fun Facts <ol>
    # Actual file pattern uses 4-space indent on </section> and 8 on </ol>
    funfacts_close = '        </ol>\n    </section>'
    if funfacts_close not in src:
        print(f"  FAIL {team_key}.html — fun facts close pattern not found", file=sys.stderr)
        return False
    appendix = render_fun_facts_appendix(team_cfg)
    src = src.replace(
        funfacts_close,
        appendix + '\n        </ol>\n    </section>',
        1,
    )

    # --- Add migration marker right after the opening <html> tag
    src = src.replace(
        '<html lang="en">',
        '<html lang="en">\n' + MIGRATION_MARKER,
        1,
    )

    with open(path, "w", encoding="utf-8") as fh:
        fh.write(src)
    print(f"  OK   {team_key}.html  ({'roster populated' if 'roster' in team_cfg else 'roster placeholder'})")
    return True


def main():
    print(f"v6.3 Sprint 2+8 migration — Group A pilot")
    print(f"Working in: {TEAMS_DIR}")
    print(f"")
    n_ok = 0
    for team_key in ["mexico", "korea-republic", "czechia", "south-africa"]:
        if migrate_file(team_key, TEAMS[team_key]):
            n_ok += 1
    print(f"")
    print(f"Migrated {n_ok}/4 team pages.")
    return 0 if n_ok == 4 else 1


if __name__ == "__main__":
    sys.exit(main())
