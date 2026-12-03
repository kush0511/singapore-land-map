#!/usr/bin/env bash
# Assemble the deployable site: site/ + the renderer's deep-zoom tiles -> build/dist
# Copies manifest.json, projection.json and each era's DZI pyramid (<era>/<era>.dzi + <era>/<era>_files/).
# QA strips, the renderer's raw change files, previews and docs are left out (the site reads data/changes/).
# Incremental: rsync with --delete, so a rerun after a partial tile re-render only rewrites the changed files.
# usage: tools/build_dist.sh <tiles_dir> [out_dir]
set -euo pipefail
TILES="${1:?tiles dir (with manifest.json)}"
OUT="${2:-build/dist}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
test -f "$TILES/manifest.json" || { echo "no manifest.json in $TILES" >&2; exit 1; }
mkdir -p "$OUT/tiles"
# site/ without the local tiles link
rsync -a --delete --exclude /tiles --exclude /.nojekyll "$HERE/site/" "$OUT/"
# the pyramids only: <era>/<era>.dzi and <era>/<era>_files/**
rsync -a --delete --prune-empty-dirs \
  --include '/manifest.json' --include '/projection.json' \
  --include '/*/' --include '/*/*.dzi' --include '/*/*_files/***' \
  --exclude '*' "$TILES/" "$OUT/tiles/"
touch "$OUT/.nojekyll"
du -sh "$OUT"
find "$OUT" -type f -size +50M -print | sed 's/^/LARGE FILE: /'
echo "files: $(find "$OUT" -type f | wc -l | tr -d ' ')"
