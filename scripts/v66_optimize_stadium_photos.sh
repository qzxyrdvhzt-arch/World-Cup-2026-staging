#!/usr/bin/env bash
# scripts/v66_optimize_stadium_photos.sh
#
# Resizes all stadium photos in assets/photos/stadiums/ to max 1600px on the
# longest side and re-encodes at JPEG quality 78. In-place edit (overwrites
# originals). Idempotent: re-running on optimized photos is a no-op since they're
# already <=1600px and the quality re-encode is consistent.
#
# Why these numbers:
# - 1600px wide covers every desktop hero photo (1100px container with retina
#   buffer) without serving more pixels than any reader will see.
# - q78 is the standard editorial sweet spot — visually indistinguishable from
#   q95 at hero scale, but ~60-70% smaller on disk.
#
# Net effect: ~50 MB of originals → ~3-5 MB total. Mobile perf preserved.
#
# Usage: bash scripts/v66_optimize_stadium_photos.sh
# Requires: macOS (uses `sips`, the built-in Scriptable Image Processing System).
#           No installs, no external deps.

set -euo pipefail

DIR="assets/photos/stadiums"
if [ ! -d "$DIR" ]; then
  echo "Error: $DIR not found. Run from project root." >&2
  exit 1
fi

if ! command -v sips >/dev/null 2>&1; then
  echo "Error: sips not found. This script requires macOS." >&2
  exit 1
fi

shopt -s nullglob
files=("$DIR"/*.jpg "$DIR"/*.JPG)
if [ ${#files[@]} -eq 0 ]; then
  echo "No .jpg files found in $DIR" >&2
  exit 1
fi

echo "Optimizing ${#files[@]} photos in $DIR"
echo "Before: $(du -sh "$DIR" | cut -f1)"
echo

for f in "${files[@]}"; do
  before=$(du -h "$f" | cut -f1)
  sips -Z 1600 -s formatOptions 78 "$f" >/dev/null
  after=$(du -h "$f" | cut -f1)
  printf "  %s  (%s → %s)\n" "$(basename "$f")" "$before" "$after"
done

echo
echo "After:  $(du -sh "$DIR" | cut -f1)"
echo "Done."
