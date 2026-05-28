#!/usr/bin/env python3
"""
scripts/v66_apply_yellow_hero.py

Sprint 3 / v6.6 — apply the "yellow" hero treatment to all 16 production stadium
detail pages. Removes the flag-mark span from the hero and adds a Wikimedia Commons
photo on the right inside the dark hero band, paired with the venue identity stack
on the left in a two-column grid layout. Stacks at <=900px.

Idempotent (marker-checked). Supports --dry-run.

Usage:
    python3 scripts/v66_apply_yellow_hero.py            # patch
    python3 scripts/v66_apply_yellow_hero.py --dry-run  # preview
"""

import sys
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STADIUMS_DIR = ROOT / "stadiums"
MARKER = "v6.6 yellow-hero applied"

# slug | photo filename (in assets/photos/stadiums/) | alt text | photographer | license | commons file page filename
VENUES = [
    ("metlife-stadium",        "metlife-stadium.jpg",        "MetLife Stadium aerial view, East Rutherford, New Jersey", "Anthony Quintano",                "CC BY 2.0",      "Metlife_stadium_(Aerial_view).jpg"),
    ("sofi-stadium",           "sofi-stadium.jpg",           "SoFi Stadium, Inglewood, California",                       "Troutfarm27",                     "CC BY-SA 4.0",   "SoFi_Stadium_2023.jpg"),
    ("att-stadium",            "att-stadium.jpg",            "AT&T Stadium, Arlington, Texas",                            "Michael Barera",                  "CC BY-SA 4.0",   "Arlington_June_2020_4_(AT%26T_Stadium).jpg"),
    ("mercedes-benz-stadium",  "mercedes-benz-stadium.jpg",  "Mercedes-Benz Stadium, Atlanta, Georgia",                   "Atlanta Falcons",                 "CC BY 3.0",      "Mercedes_Benz_Stadium_time_lapse_capture_2017-08-13.jpg"),
    ("hard-rock-stadium",      "hard-rock-stadium.jpg",      "Hard Rock Stadium exterior at Super Bowl LIV, Miami Gardens, Florida", "elisfkc2",             "CC BY-SA 2.0",   "Hard_Rock_Stadium_for_Super_Bowl_LIV_(49606710103).jpg"),
    ("gillette-stadium",       "gillette-stadium.jpg",       "Gillette Stadium top view, Foxborough, Massachusetts",      "Art N.",                          "CC BY 2.0",      "Gillette_Stadium_(Top_View).jpg"),
    ("lincoln-financial-field","lincoln-financial-field.jpg","Lincoln Financial Field aerial view, Philadelphia, Pennsylvania", "Ron Reiring",               "CC BY 2.0",      "Lincoln_Financial_Field_(Aerial_view).jpg"),
    ("levis-stadium",          "levis-stadium.jpg",          "Levi's Stadium prior to Super Bowl 50, Santa Clara, California", "U.S. Customs and Border Protection", "Public domain", "Levi%27s_Stadium_in_February_2016_prior_to_Super_Bowl_50_(24398261729).jpg"),
    ("lumen-field",            "lumen-field.jpg",            "Lumen Field north view, Seattle, Washington",               "Smart Destinations",              "CC BY-SA 2.0",   "Qwest_Field_North.jpg"),
    ("nrg-stadium",            "nrg-stadium.jpg",            "NRG Stadium, Houston, Texas",                               "Carlos.dkfi",                     "CC0",            "Nrg_stadium.jpg"),
    ("geha-field-arrowhead",   "geha-field-arrowhead.jpg",   "Aerial view of GEHA Field at Arrowhead Stadium, Kansas City, Missouri", "Ichabod",            "CC BY-SA 3.0",   "Aerial_view_of_Arrowhead_Stadium_08-31-2013.jpg"),
    ("estadio-banorte",        "estadio-banorte.jpg",        "Aerial view of Estadio Banorte (Estadio Azteca), Mexico City", "ProtoplasmaKid",               "CC BY 4.0",      "Vista_a%C3%A9rea_del_Estadio_Azteca_-_2026_-_02.jpg"),
    ("estadio-akron",          "estadio-akron.jpg",          "Estadio Akron south stand, Zapopan, Mexico",                "Alejan98",                        "CC0",            "Estadio_Akron_02-07-2022_cabecera_sur_lado_derecho_(3).jpg"),
    ("estadio-bbva",           "estadio-bbva.jpg",           "Estadio BBVA, Monterrey, Mexico",                           "Arne Müseler",                    "CC BY-SA 3.0 de","Mexico_Guadalupe_Monterrey_Estadio_BBVA_Bancomer_fifa_world_cup_2026_6.JPG"),
    ("bc-place",               "bc-place.jpg",               "BC Place during the 2015 Women's FIFA World Cup, Vancouver, British Columbia", "GoToVan",      "CC BY 2.0",      "BC_Place_2015_Women%27s_FIFA_World_Cup.jpg"),
    ("bmo-field",              "bmo-field.jpg",              "BMO Field, Toronto, Ontario",                               "H4stings",                        "CC BY-SA 4.0",   "Toronto_BMO_Field_in_2024.jpg"),
]

# The old hero CSS block (single column, no photo) — full match required for replacement
OLD_HERO_CSS = """  /* Hero — solid ink gradient (no photo) */
  .ws-hero {
    background: linear-gradient(135deg, var(--ink) 0%, #1f2530 60%, #2a3140 100%);
    color: #fff;
    padding: 3rem 0 2.25rem;
    border-bottom: 4px solid var(--gold);
  }
  .ws-hero-inner { max-width: var(--container); margin: 0 auto; padding: 0 var(--gutter); }
  .ws-hero .flag-mark { font-size: 2.4rem; line-height: 1; display: block; margin-bottom: 0.4rem; }
  .ws-hero .eyebrow {
    font-family: var(--sans); font-size: 0.78rem; font-weight: 700;
    letter-spacing: 0.16em; text-transform: uppercase; color: var(--gold);
    margin-bottom: 0.55rem; display: inline-block;
  }
  .ws-hero h1 {
    font-family: var(--serif); font-size: clamp(2rem, 4vw, 3rem); font-weight: 900;
    line-height: 1.05; margin: 0 0 0.5rem;
  }
  .ws-hero .ws-hero-city { font-family: var(--serif); font-size: 1.1rem; font-style: italic; opacity: 0.9; margin: 0; }"""

# New hero CSS block (yellow variant — two-column grid with photo on the right)
NEW_HERO_CSS = """  /* Hero — v6.6 yellow variant: ink gradient + photo on the right inside the hero */
  .ws-hero {
    background: linear-gradient(135deg, var(--ink) 0%, #1f2530 60%, #2a3140 100%);
    color: #fff;
    padding: 2.75rem 0 2.5rem;
    border-bottom: 4px solid var(--gold);
  }
  .ws-hero-inner {
    max-width: var(--container); margin: 0 auto; padding: 0 var(--gutter);
    display: grid;
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    gap: 2.5rem;
    align-items: center;
  }
  .ws-hero-text { min-width: 0; }
  .ws-hero .eyebrow {
    font-family: var(--sans); font-size: 0.78rem; font-weight: 700;
    letter-spacing: 0.16em; text-transform: uppercase; color: var(--gold);
    margin-bottom: 0.55rem; display: inline-block;
  }
  .ws-hero h1 {
    font-family: var(--serif); font-size: clamp(2rem, 4vw, 3rem); font-weight: 900;
    line-height: 1.05; margin: 0 0 0.5rem;
  }
  .ws-hero .ws-hero-city { font-family: var(--serif); font-size: 1.1rem; font-style: italic; opacity: 0.9; margin: 0; }
  .ws-hero-photo {
    margin: 0; min-width: 0;
    display: flex; flex-direction: column; gap: 0.5rem;
  }
  .ws-hero-photo-frame {
    aspect-ratio: 16 / 9;
    width: 100%;
    border-radius: 6px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.12);
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35);
    background-size: cover;
    background-position: center;
  }
  .ws-hero-photo-credit {
    font-family: var(--sans); font-size: 0.7rem; letter-spacing: 0.08em;
    text-transform: uppercase; color: rgba(255, 255, 255, 0.55);
    text-align: right;
  }
  .ws-hero-photo-credit a { color: inherit; text-decoration: underline; text-underline-offset: 2px; }
  @media (max-width: 900px) {
    .ws-hero-inner { grid-template-columns: 1fr; gap: 1.5rem; }
    .ws-hero-photo-credit { text-align: left; }
  }"""

# Pattern matching the current hero markup. The flag emoji varies (🇺🇸 / 🇲🇽 / 🇨🇦),
# the eyebrow text varies, the h1 text varies, the city text varies — so we match
# the structural skeleton with regex and substitute the contents.
HERO_MARKUP_RE = re.compile(
    r'(<section class="ws-hero">\s*<div class="ws-hero-inner">)\s*'
    r'<span class="flag-mark">[^<]+</span>\s*'
    r'(<span class="eyebrow">[^<]+</span>)\s*'
    r'(<h1>[^<]+</h1>)\s*'
    r'(<p class="ws-hero-city">[^<]+</p>)\s*'
    r'(</div>\s*</section>)',
    re.DOTALL,
)

def render_new_hero(eyebrow_html, h1_html, city_html, venue):
    slug, photo_file, alt, photographer, license_label, commons_file = venue
    return (
        '<section class="ws-hero">\n'
        '  <div class="ws-hero-inner">\n'
        '    <div class="ws-hero-text">\n'
        f'      {eyebrow_html}\n'
        f'      {h1_html}\n'
        f'      {city_html}\n'
        '    </div>\n'
        '    <figure class="ws-hero-photo">\n'
        f'      <div class="ws-hero-photo-frame" style="background-image: url(\'../assets/photos/stadiums/{photo_file}\');" role="img" aria-label="{alt}"></div>\n'
        f'      <figcaption class="ws-hero-photo-credit">Photo: {photographer} · {license_label} · <a href="https://commons.wikimedia.org/wiki/File:{commons_file}" target="_blank" rel="noopener">Wikimedia Commons</a></figcaption>\n'
        '    </figure>\n'
        '  </div>\n'
        '</section>'
    )

def patch_one(venue, dry_run):
    slug = venue[0]
    path = STADIUMS_DIR / f"{slug}.html"
    if not path.exists():
        print(f"  ✗ {slug}: file not found at {path}")
        return False, False
    text = path.read_text(encoding="utf-8")
    if MARKER in text:
        print(f"  - {slug}: already patched, skipping")
        return True, False

    if OLD_HERO_CSS not in text:
        print(f"  ✗ {slug}: old hero CSS block not found (file may already be modified or out of sync)")
        return False, False

    m = HERO_MARKUP_RE.search(text)
    if not m:
        print(f"  ✗ {slug}: hero markup pattern not found")
        return False, False

    eyebrow_html = m.group(2)
    h1_html = m.group(3)
    city_html = m.group(4)

    new_hero = render_new_hero(eyebrow_html, h1_html, city_html, venue)
    new_text = text.replace(OLD_HERO_CSS, NEW_HERO_CSS)
    new_text = HERO_MARKUP_RE.sub(new_hero, new_text)

    # Update file-header comment to mark v6.6
    new_text = re.sub(
        r'<!-- /stadiums/[^>]+\.html — Stadium detail page\. v[0-9.]+ \([^)]+\)\. -->',
        f'<!-- /stadiums/{slug}.html — Stadium detail page. v6.6 ({MARKER}). -->',
        new_text,
        count=1,
    )

    if dry_run:
        delta = len(new_text) - len(text)
        print(f"  → {slug}: would patch (Δ {delta:+d} bytes)")
        return True, True

    path.write_text(new_text, encoding="utf-8")
    print(f"  ✓ {slug}: patched")
    return True, True


def main():
    dry_run = "--dry-run" in sys.argv
    print(f"v6.6 yellow-hero {'DRY RUN' if dry_run else 'APPLY'}\n")
    ok = 0
    changed = 0
    failed = 0
    for v in VENUES:
        success, did_change = patch_one(v, dry_run)
        if success:
            ok += 1
            if did_change:
                changed += 1
        else:
            failed += 1
    print(f"\nResult: {ok}/{len(VENUES)} succeeded ({changed} would-change), {failed} failed")
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
