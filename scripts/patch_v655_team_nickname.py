#!/usr/bin/env python3
"""
patch_v655_team_nickname.py — Add a team nickname below the h1 in each team
page's hero. Closes Sprint 17 last open task.

Render only if a widely-used nickname exists. Teams without an established
international nickname (Czechia, Norway, Switzerland, Austria, Sweden, Scotland,
Uzbekistan, Curaçao, US — borderline) are skipped — the hero falls back to the
existing h1-only layout, same way the FIFA rank chip falls back to no-show.

Inserts a single line between the existing <h1> and <p class="deck">:
    <p class="team-nickname">El Tri</p>

Idempotent + marker-checked. Re-running against a patched page is a no-op.
Re-running against a page in NICKNAMES_SKIP also no-ops (it never inserts).
"""

import argparse, os, re, sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEAMS_DIR = os.path.join(REPO_ROOT, "teams")

# slug → widely-used international nickname. Skipped if absent.
# Sources: federation press releases, English-language sports media, Wikipedia
# country team articles. Spanish / French / etc. names kept in their native form
# where that's how the nickname is most commonly used internationally.
NICKNAMES = {
    "mexico": "El Tri",
    "south-africa": "Bafana Bafana",
    "korea-republic": "Taegeuk Warriors",
    # czechia: no widely-used international nickname — SKIP
    "canada": "Les Rouges",
    "bosnia-and-herzegovina": "Zmajevi (The Dragons)",
    "qatar": "Annabi (The Maroon)",
    # switzerland: "Nati" is an abbreviation more than a nickname — SKIP
    "brazil": "Seleção",
    "morocco": "Atlas Lions",
    "haiti": "Les Grenadiers",
    # scotland: no widely-used team nickname (Tartan Army is the fans) — SKIP
    "united-states": "USMNT",
    "paraguay": "La Albirroja",
    "australia": "Socceroos",
    "turkey": "Ay-Yıldızlılar (Crescent-Stars)",
    "germany": "Die Mannschaft",
    # curacao: no widely-used international nickname — SKIP
    "ivory-coast": "Les Éléphants",
    "ecuador": "La Tri",
    "netherlands": "Oranje",
    "japan": "Samurai Blue",
    # sweden: "Blågult" not widely used in English — SKIP
    "tunisia": "Eagles of Carthage",
    "belgium": "Red Devils",
    "egypt": "The Pharaohs",
    "iran": "Team Melli",
    "new-zealand": "All Whites",
    "spain": "La Roja",
    "cape-verde": "Blue Sharks",
    "saudi-arabia": "Green Falcons",
    "uruguay": "La Celeste",
    "france": "Les Bleus",
    "senegal": "Lions of Teranga",
    "iraq": "Lions of Mesopotamia",
    # norway: no widely-used international nickname — SKIP
    "argentina": "La Albiceleste",
    "algeria": "Desert Foxes",
    # austria: no widely-used international nickname — SKIP
    "jordan": "Al-Nashama",
    "portugal": "A Seleção",
    "dr-congo": "Léopards",
    # uzbekistan: no widely-used international nickname — SKIP
    "colombia": "Los Cafeteros",
    "england": "Three Lions",
    "croatia": "Vatreni",
    "ghana": "Black Stars",
    "panama": "Los Canaleros",
}

ALL_SLUGS = [
    "algeria","argentina","australia","austria","belgium","bosnia-and-herzegovina",
    "brazil","canada","cape-verde","colombia","croatia","curacao","czechia",
    "dr-congo","ecuador","egypt","england","france","germany","ghana","haiti",
    "iran","iraq","ivory-coast","japan","jordan","korea-republic","mexico",
    "morocco","netherlands","new-zealand","norway","panama","paraguay","portugal",
    "qatar","saudi-arabia","scotland","senegal","south-africa","spain","sweden",
    "switzerland","tunisia","turkey","united-states","uruguay","uzbekistan",
]

# Match the team-page hero block:
#   <h1>{team}</h1>
#   <p class="deck">…</p>
# We insert <p class="team-nickname" style="font-family: var(--serif); font-style: italic; font-size: 1.1rem; color: var(--gold); margin: 0.15rem 0 0.5rem; letter-spacing: 0.01em;">{nickname}</p> between them.
HERO_RE = re.compile(
    r'(<h1>[^<]+</h1>)\s*(<p class="deck">)',
    re.DOTALL,
)

# Existing-nickname marker so re-runs are idempotent
EXISTING_NICKNAME_RE = re.compile(
    r'<h1>[^<]+</h1>\s*<p class="team-nickname"[^>]*>[^<]*</p>\s*<p class="deck">',
    re.DOTALL,
)


def patch_page(slug, dry_run=False):
    page_path = os.path.join(TEAMS_DIR, f"{slug}.html")
    if not os.path.isfile(page_path):
        return ("FAIL", f"{slug}: page not found")

    with open(page_path, encoding="utf-8") as f:
        src = f.read()

    # Idempotency: if the page already has a team-nickname element after h1,
    # treat as no-change (regardless of nickname presence in our map).
    if EXISTING_NICKNAME_RE.search(src):
        # If our intent is now to REMOVE it (slug not in NICKNAMES), strip it.
        if slug not in NICKNAMES:
            new_src = re.sub(
                r'(<h1>[^<]+</h1>)\s*<p class="team-nickname"[^>]*>[^<]*</p>\s*(<p class="deck">)',
                r'\1\n      \2',
                src,
            )
            if new_src == src:
                return ("NOCHANGE", f"{slug}: already absent")
            if dry_run:
                return ("DRY", f"{slug}: would strip existing nickname (slug in skip-list)")
            with open(page_path, "w", encoding="utf-8") as f:
                f.write(new_src)
            return ("OK", f"{slug}: stripped existing nickname")
        # If the existing nickname matches our intended STYLED value, no-op.
        intended = NICKNAMES[slug]
        styled_intended = f'<p class="team-nickname" style="font-family: var(--serif); font-style: italic; font-size: 1.1rem; color: var(--gold); margin: 0.15rem 0 0.5rem; letter-spacing: 0.01em;">{intended}</p>'
        if styled_intended in src:
            return ("NOCHANGE", f"{slug}: nickname already up to date ({intended})")
        # Otherwise replace with the styled version
        new_src = re.sub(
            r'<p class="team-nickname"[^>]*>[^<]*</p>',
            styled_intended,
            src,
        )
        if dry_run:
            return ("DRY", f"{slug}: would replace nickname → {intended}")
        with open(page_path, "w", encoding="utf-8") as f:
            f.write(new_src)
        return ("OK", f"{slug}: replaced nickname → {intended}")

    # No existing nickname element. If slug is in the skip-list, no-op.
    if slug not in NICKNAMES:
        return ("NOCHANGE", f"{slug}: no nickname (skip-list)")

    # Insert nickname after h1, before deck
    nickname = NICKNAMES[slug]
    match = HERO_RE.search(src)
    if not match:
        return ("FAIL", f"{slug}: hero h1+deck pattern not found")

    insertion = f'\n      <p class="team-nickname" style="font-family: var(--serif); font-style: italic; font-size: 1.1rem; color: var(--gold); margin: 0.15rem 0 0.5rem; letter-spacing: 0.01em;">{nickname}</p>\n      '
    new_src = src[:match.start(2)] + insertion + match.group(2) + src[match.end(2):]

    # Above regex actually replaces ending of group 1 → need to reconstruct properly
    new_src = HERO_RE.sub(
        lambda m: m.group(1) + f'\n      <p class="team-nickname" style="font-family: var(--serif); font-style: italic; font-size: 1.1rem; color: var(--gold); margin: 0.15rem 0 0.5rem; letter-spacing: 0.01em;">{nickname}</p>\n      ' + m.group(2),
        src,
        count=1,
    )

    if dry_run:
        return ("DRY", f"{slug}: would insert nickname → {nickname}")
    with open(page_path, "w", encoding="utf-8") as f:
        f.write(new_src)
    return ("OK", f"{slug}: inserted nickname → {nickname}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("slugs", nargs="*", help="Specific slugs; default = all 48")
    args = ap.parse_args()

    slugs = args.slugs if args.slugs else ALL_SLUGS

    print(f"v6.5.5 Team nickname patch ({'dry-run' if args.dry_run else 'write'})")
    print(f"Working in: {TEAMS_DIR}")
    print(f"With nickname: {len(NICKNAMES)} teams; skip-list: {len(ALL_SLUGS) - len(NICKNAMES)} teams\n")

    counts = {"OK": 0, "DRY": 0, "NOCHANGE": 0, "FAIL": 0}
    for slug in slugs:
        status, msg = patch_page(slug, dry_run=args.dry_run)
        counts[status] = counts.get(status, 0) + 1
        prefix = {"OK": "OK  ", "DRY": "DRY ", "NOCHANGE": "==  ", "FAIL": "FAIL"}[status]
        stream = sys.stderr if status == "FAIL" else sys.stdout
        print(f"  {prefix} {slug:32s}  {msg}", file=stream)

    print(f"\nPatched: {counts['OK']}  Dry: {counts['DRY']}  No-change: {counts['NOCHANGE']}  Failed: {counts['FAIL']}  (Total: {len(slugs)})")
    return 0 if counts["FAIL"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
