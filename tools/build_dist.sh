#!/usr/bin/env bash
# Assemble the deployable site: site/ + an image-pyramid folder (tiles/ with manifest.json) -> build/dist
# usage: tools/build_dist.sh <tiles_dir> [out_dir]
set -euo pipefail
TILES="${1:?tiles dir (with manifest.json)}"
OUT="${2:-build/dist}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
test -f "$TILES/manifest.json" || { echo "no manifest.json in $TILES" >&2; exit 1; }
rm -rf "$OUT"
mkdir -p "$OUT"
cp -R "$HERE/site/." "$OUT/"
mkdir -p "$OUT/tiles"
cp -R "$TILES/." "$OUT/tiles/"
touch "$OUT/.nojekyll"
du -sh "$OUT"
