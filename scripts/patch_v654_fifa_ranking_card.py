#!/usr/bin/env python3
"""
patch_v654_fifa_ranking_card.py — Replace banded FIFA Ranking on all 48 team-page
Fun Facts panels with the specific numerical world rank.

Two cases on disk:

  (1) 44 non-Group-A pages — v6.5.1 layout:
        <div class="stat-card">
          <div class="stat-label">FIFA Ranking Band</div>
          <div class="stat-value">Top 5</div>
        </div>

  (2) 4 Group A pages — v6.3 layout (already numerical, but with a stale "as of"
      suffix that Chloe wants stripped):
        <div class="stat-card">
          <div class="stat-label">FIFA Ranking</div>
          <div class="stat-value">#16 (April 1, 2026 update).</div>
        </div>

After this script (v6.5.4):
  <div class="stat-card">
    <div class="stat-label">FIFA Ranking</div>
    <div class="stat-value">#15</div>
  </div>

World rank source: fifa.com/fifa-world-ranking/men, captured May 26, 2026
(latest published ranking before the May 31 – June 10 update window).

Idempotent + marker-checked. Re-running against a v6.5.4-patched page is a no-op.
"""

import argparse, os, re, sys
from datetime import date

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEAMS_DIR = os.path.join(REPO_ROOT, "teams")

# slug → FIFA Men's World Ranking (live source, captured 2026-05-26)
WORLD_RANK = {
    "algeria": 28,
    "argentina": 3,
    "australia": 27,
    "austria": 24,
    "belgium": 9,
    "bosnia-and-herzegovina": 65,
    "brazil": 6,
    "canada": 30,
    "cape-verde": 69,
    "colombia": 13,
    "croatia": 11,
    "curacao": 82,
    "czechia": 41,
    "dr-congo": 46,
    "ecuador": 23,
    "egypt": 29,
    "england": 4,
    "france": 1,
    "germany": 10,
    "ghana": 74,
    "haiti": 83,
    "iran": 21,
    "iraq": 57,
    "ivory-coast": 34,
    "japan": 18,
    "jordan": 63,
    "korea-republic": 25,
    "mexico": 15,
    "morocco": 8,
    "netherlands": 7,
    "new-zealand": 85,
    "norway": 31,
    "panama": 33,
    "paraguay": 40,
    "portugal": 5,
    "qatar": 55,
    "saudi-arabia": 61,
    "scotland": 43,
    "senegal": 14,
    "south-africa": 60,
    "spain": 2,
    "sweden": 38,
    "switzerland": 19,
    "tunisia": 44,
    "turkey": 22,
    "united-states": 16,
    "uruguay": 17,
    "uzbekistan": 50,
}

# Regex that matches the FIFA Ranking card in BOTH layouts:
#   - label is either "FIFA Ranking Band" or "FIFA Ranking"
#   - value is anything inside <div class="stat-value">...</div>
# The card itself is the smallest <div class="stat-card">…</div> enclosing the label.
CARD_RE = re.compile(
    r'<div class="stat-card">\s*'
    r'<div class="stat-label">FIFA Ranking(?: Band)?</div>\s*'
    r'<div class="stat-value">[^<]*</div>\s*'
    r'</div>',
    re.DOTALL,
)


def build_new_card(world_rank):
    """Single-line stat-card matching the existing whitespace style."""
    return (
        '<div class="stat-card">\n'
        '          <div class="stat-label">FIFA Ranking</div>\n'
        '          <div class="stat-value">#' + str(world_rank) + '</div>\n'
        '        </div>'
    )


def patch_page(slug, dry_run=False):
    page_path = os.path.join(TEAMS_DIR, f"{slug}.html")
    if not os.path.isfile(page_path):
        return ("FAIL", f"{slug}: page not found")
    if slug not in WORLD_RANK:
        return ("FAIL", f"{slug}: no world rank in data table")

    with open(page_path, encoding="utf-8") as f:
        src = f.read()

    match = CARD_RE.search(src)
    if not match:
        return ("FAIL", f"{slug}: FIFA Ranking card regex did not match")

    new_card = build_new_card(WORLD_RANK[slug])

    # Idempotency check: if the new card is identical, no-op
    if match.group(0).strip() == new_card.strip():
        return ("NOCHANGE", f"{slug}: card already up to date")

    new_src = src[:match.start()] + new_card + src[match.end():]
    if dry_run:
        return ("DRY", f"{slug}: would patch (#{WORLD_RANK[slug]})")

    with open(page_path, 'w', encoding='utf-8') as f:
        f.write(new_src)
    return ("OK", f"{slug}: patched (#{WORLD_RANK[slug]})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("slugs", nargs="*", help="Specific slugs to patch; default = all 48")
    args = ap.parse_args()

    slugs = args.slugs if args.slugs else sorted(WORLD_RANK.keys())

    print(f"v6.5.4 Fun Facts FIFA Ranking patch ({'dry-run' if args.dry_run else 'write'})")
    print(f"Working in: {TEAMS_DIR}\n")

    counts = {"OK": 0, "DRY": 0, "NOCHANGE": 0, "FAIL": 0}
    for slug in slugs:
        status, msg = patch_page(slug, dry_run=args.dry_run)
        counts[status] = counts.get(status, 0) + 1
        if status == "FAIL":
            print(f"  FAIL {slug:32s}  {msg}", file=sys.stderr)
        elif status == "DRY":
            print(f"  DRY  {slug:32s}  {msg}")
        elif status == "NOCHANGE":
            print(f"  ==   {slug:32s}  {msg}")
        else:
            print(f"  OK   {slug:32s}  {msg}")

    print(f"\nPatched: {counts['OK']}  Dry: {counts['DRY']}  No-change: {counts['NOCHANGE']}  Failed: {counts['FAIL']}  (Total: {len(slugs)})")
    return 0 if counts["FAIL"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
