#!/usr/bin/env bash
# scripts/v66_download_stadium_photos.sh
#
# Downloads all 16 venue photos from Wikimedia Commons into assets/photos/stadiums/
# with slug-matched filenames. Idempotent: re-runs overwrite the existing files.
#
# Photos sourced via the en.wikipedia.org pageimages API (current infobox images
# as of v6.6 build, 2026-05-27). If a photo gets renamed on Commons in the future,
# re-run the API query, update this script, and re-run.
#
# Usage: bash scripts/v66_download_stadium_photos.sh
# Run from the project root (cd to "World Cup 2026" first).

set -euo pipefail

OUT_DIR="assets/photos/stadiums"
mkdir -p "$OUT_DIR"

UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15"
BASE="https://upload.wikimedia.org/wikipedia/commons"

# Slug | Wikipedia URL path | Photographer | License
DOWNLOADS=(
  "metlife-stadium|0/04/Metlife_stadium_%28Aerial_view%29.jpg|Anthony Quintano|CC BY 2.0"
  "sofi-stadium|b/b3/SoFi_Stadium_2023.jpg|Troutfarm27|CC BY-SA 4.0"
  "att-stadium|1/11/Arlington_June_2020_4_%28AT%26T_Stadium%29.jpg|Michael Barera|CC BY-SA 4.0"
  "mercedes-benz-stadium|1/10/Mercedes_Benz_Stadium_time_lapse_capture_2017-08-13.jpg|Atlanta Falcons|CC BY 3.0"
  "hard-rock-stadium|c/ce/Hard_Rock_Stadium_for_Super_Bowl_LIV_%2849606710103%29.jpg|elisfkc2|CC BY-SA 2.0"
  "gillette-stadium|d/db/Gillette_Stadium_%28Top_View%29.jpg|Art N.|CC BY 2.0"
  "lincoln-financial-field|a/a1/Lincoln_Financial_Field_%28Aerial_view%29.jpg|Ron Reiring|CC BY 2.0"
  "levis-stadium|a/a6/Levi%27s_Stadium_in_February_2016_prior_to_Super_Bowl_50_%2824398261729%29.jpg|U.S. Customs and Border Protection|Public domain"
  "lumen-field|5/53/Qwest_Field_North.jpg|Smart Destinations|CC BY-SA 2.0"
  "nrg-stadium|3/3e/Nrg_stadium.jpg|Carlos.dkfi|CC0"
  "geha-field-arrowhead|a/ac/Aerial_view_of_Arrowhead_Stadium_08-31-2013.jpg|Ichabod|CC BY-SA 3.0"
  "estadio-banorte|0/07/Vista_a%C3%A9rea_del_Estadio_Azteca_-_2026_-_02.jpg|ProtoplasmaKid|CC BY 4.0"
  "estadio-akron|1/10/Estadio_Akron_02-07-2022_cabecera_sur_lado_derecho_%283%29.jpg|Alejan98|CC0"
  "estadio-bbva|5/57/Mexico_Guadalupe_Monterrey_Estadio_BBVA_Bancomer_fifa_world_cup_2026_6.JPG|Arne Müseler|CC BY-SA 3.0 de"
  "bc-place|f/ff/BC_Place_2015_Women%27s_FIFA_World_Cup.jpg|GoToVan|CC BY 2.0"
  "bmo-field|9/91/Toronto_BMO_Field_in_2024.jpg|H4stings|CC BY-SA 4.0"
)

# Pick the right extension off the URL (mostly .jpg, BBVA is .JPG)
for entry in "${DOWNLOADS[@]}"; do
  IFS='|' read -r slug url_path photographer license <<< "$entry"
  ext="${url_path##*.}"
  ext_lc=$(echo "$ext" | tr '[:upper:]' '[:lower:]')
  dest="$OUT_DIR/${slug}.${ext_lc}"
  url="${BASE}/${url_path}"
  printf "→ %s  (by %s, %s)\n" "$slug" "$photographer" "$license"
  curl -fsSL -A "$UA" -o "$dest" "$url"
done

echo
echo "Done. Downloaded into $OUT_DIR:"
ls -lh "$OUT_DIR" | tail -n +2

echo
echo "Total size:"
du -sh "$OUT_DIR"
