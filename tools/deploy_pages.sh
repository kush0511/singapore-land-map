#!/usr/bin/env bash
# Publish build/dist to the gh-pages branch as a single orphan commit (force-pushed), so large image pyramids
# never accumulate in the repository history. GitHub Pages serves gh-pages from its root.
# usage: tools/deploy_pages.sh [dist_dir]
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
DIST="$(cd "${1:-$HERE/build/dist}" && pwd)"
REMOTE="$(git -C "$HERE" remote get-url origin)"
SRC="$(git -C "$HERE" rev-parse --short HEAD)"
test -f "$DIST/index.html" && test -f "$DIST/tiles/manifest.json" || { echo "build/dist incomplete" >&2; exit 1; }
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
cp -R "$DIST/." "$WORK/"
touch "$WORK/.nojekyll"
cd "$WORK"
git init -q -b gh-pages
git add -A
git commit -q -m "Deploy site from main@$SRC

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git push -q -f "$REMOTE" gh-pages
echo "deployed main@$SRC to gh-pages ($(du -sh "$WORK" | cut -f1))"
