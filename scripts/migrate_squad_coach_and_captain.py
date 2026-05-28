#!/usr/bin/env python3
"""
Sprint 20 / squad presentation polish:

Across all 48 team pages, do four edits in one pass:

  1. Add CSS for .squad-coach and .captain-marker into the inline <style>
     block of every team page. These styles are harmless on pages with no
     coach line or no captain row.

  2. For pages with a Squad legend matching the current pattern, strip:
       - "Coach: NAME." segment (NAME is captured, see #3)
       - "Squad announced YYYY-MM-DD." segment
       - "Live tournament numbers populate from ESPN once the team plays
         its first match." segment
     Keep only:
       "Pos = Position, G = Goals, A = Assists, Y = Yellow cards,
        R = Red cards. Captain marked (C)."

  3. Insert <p class="squad-coach">Coach: NAME</p> directly under the
     <h2>Squad</h2> tag (above the roster table). Gold typography, player
     size, serif.

  4. Wrap " (C)" text in player-name <td> cells with
     <span class="captain-marker">(C)</span> for gold styling. Each
     populated roster has exactly one captain.

Pages with no legend (the 19 preliminary pages without rosters) skip steps
2-4 and only receive the CSS injection.

Idempotent: re-running detects already-migrated pages and is a no-op.
A marker comment "<!-- squad-coach-v1 -->" is appended right after the
<style> block on each successful migration so the dedupe is reliable.

Usage:
  python3 scripts/migrate_squad_coach_and_captain.py --dry-run
  python3 scripts/migrate_squad_coach_and_captain.py
"""
import argparse
import re
import sys
from pathlib import Path

MARKER = "<!-- squad-coach-v1 -->"

CSS_BLOCK = """
  /* Sprint 20: Squad panel polish — coach line + gold captain marker */
  .squad-coach {
    font-family: var(--serif);
    font-size: 1.05rem;
    font-weight: 600;
    color: var(--gold);
    margin: 0.4rem 0 1rem;
    letter-spacing: 0.005em;
  }
  .captain-marker {
    color: var(--gold);
    font-weight: 700;
    margin-left: 0.15em;
  }
"""

LEGEND_RE = re.compile(
    r'(<p class="tab-footnote"[^>]*>)'
    r'Pos = Position, G = Goals, A = Assists, Y = Yellow cards, R = Red cards\. '
    r'Captain marked \(C\)\. '
    r'Coach: ([^.]+?)\. '
    r'Squad announced \d{4}-\d{2}-\d{2}\. '
    r'Live tournament numbers populate from ESPN once the team plays its first match\.'
    r'(</p>)',
)

# Insert the Coach paragraph immediately after <h2>Squad</h2></div>.
# After remove_squad_deck.py ran, the panel-head closes on the line right
# after the h2 with "        </div>".
SQUAD_HEAD_RE = re.compile(
    r'(<div class="panel-head">\s*<h2>Squad</h2>\s*</div>)',
)

# Captain marker: convert " (C)" inside any Player <td>.
# Pattern matches the player-name cell and the trailing (C).
# The player-name cell on populated pages has a distinctive class fingerprint,
# but using the simpler "Name (C)" within the populated rows pattern is enough.
CAPTAIN_TD_RE = re.compile(
    r'(<td[^>]*style="text-align:left;width:1%;white-space:nowrap"[^>]*>)'
    r'([^<]+?) \(C\)'
    r'(</td>)',
)

# Insertion point for CSS — at the end of the inline <style>...</style> block.
# Match the LAST </style> on the page (team pages have one style block).
STYLE_CLOSE_RE = re.compile(r'</style>')


def inject_css(html: str) -> tuple[str, bool]:
    """Add CSS rules to the <style> block. Return (new_html, changed)."""
    if MARKER in html:
        return html, False  # already migrated
    # Append CSS before the last </style>.
    # We want to insert into the LAST style block to be safe.
    closes = list(STYLE_CLOSE_RE.finditer(html))
    if not closes:
        return html, False
    last = closes[-1]
    new_html = html[:last.start()] + CSS_BLOCK + html[last.start():]
    # Also drop the marker after </style> so we can detect already-migrated.
    last2 = list(STYLE_CLOSE_RE.finditer(new_html))[-1]
    insert_after = last2.end()
    new_html = new_html[:insert_after] + "\n" + MARKER + new_html[insert_after:]
    return new_html, True


def strip_legend_and_capture_coach(html: str) -> tuple[str, str | None]:
    """Strip the long legend down to the short version, return coach name."""
    match = LEGEND_RE.search(html)
    if not match:
        return html, None
    coach = match.group(2).strip()
    open_tag, _, close_tag = match.group(1), match.group(2), match.group(3)
    new_paragraph = (
        f"{open_tag}"
        f"Pos = Position, G = Goals, A = Assists, Y = Yellow cards, R = Red cards. "
        f"Captain marked (C)."
        f"{close_tag}"
    )
    new_html = html[:match.start()] + new_paragraph + html[match.end():]
    return new_html, coach


def insert_coach_paragraph(html: str, coach: str) -> tuple[str, bool]:
    match = SQUAD_HEAD_RE.search(html)
    if not match:
        return html, False
    block = match.group(1)
    # Don't insert twice if a squad-coach paragraph already exists right after.
    after = html[match.end():match.end()+200]
    if 'class="squad-coach"' in after:
        return html, False
    inject = f'{block}\n      <p class="squad-coach">Coach: {coach}</p>'
    new_html = html[:match.start()] + inject + html[match.end():]
    return new_html, True


def wrap_captain_markers(html: str) -> tuple[str, int]:
    def replace(m):
        return f'{m.group(1)}{m.group(2)} <span class="captain-marker">(C)</span>{m.group(3)}'
    new_html, n = CAPTAIN_TD_RE.subn(replace, html)
    return new_html, n


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    teams_dir = repo_root / "teams"
    files = sorted(teams_dir.glob("*.html"))
    print(f"Targets: {len(files)} team pages\n")

    counts = {
        "already": 0,
        "css-only": 0,
        "full": 0,
        "captain-warn": 0,
        "no-legend-warn": 0,
    }

    for f in files:
        html = f.read_text(encoding="utf-8")
        rel = f.relative_to(repo_root)

        if MARKER in html:
            counts["already"] += 1
            continue

        # CSS first.
        html, css_changed = inject_css(html)
        if not css_changed:
            print(f"  !! could not inject CSS into {rel}", file=sys.stderr)
            continue

        # Legend + coach.
        html, coach = strip_legend_and_capture_coach(html)

        if coach is None:
            counts["no-legend-warn"] += 1
            # No legend on this page (the 19 preliminary pages).
            # Still write the CSS so future Wave-2 rosters inherit cleanly.
            print(f"  [CSS only] {rel}  (no legend; preliminary page)")
            counts["css-only"] += 1
        else:
            # Insert coach paragraph under <h2>Squad</h2>.
            html, ok = insert_coach_paragraph(html, coach)
            if not ok:
                print(f"  !! could not insert coach paragraph into {rel} "
                      f"(coach={coach!r})", file=sys.stderr)
                continue
            # Wrap captain markers.
            html, n_capt = wrap_captain_markers(html)
            if n_capt == 0:
                counts["captain-warn"] += 1
                print(f"  [no captain in roster] {rel}", file=sys.stderr)
            print(f"  [full]     {rel}  (coach={coach!r}, captains_wrapped={n_capt})")
            counts["full"] += 1

        if not args.dry_run:
            f.write_text(html, encoding="utf-8")

    print()
    print(f"{'DRY RUN' if args.dry_run else 'WROTE'}: "
          f"{counts['full']} full + {counts['css-only']} CSS-only + "
          f"{counts['already']} already-migrated (no-op)")
    if counts["captain-warn"]:
        print(f"!! Warning: {counts['captain-warn']} populated pages had no captain "
              f"row matched. Verify those rosters manually.")


if __name__ == "__main__":
    main()
