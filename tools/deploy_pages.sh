#!/usr/bin/env bash
# Publish build/dist to the gh-pages branch. GitHub Pages serves gh-pages from its root.
#
# The branch always holds a single parentless commit (force-pushed), so old image pyramids never pile up in the
# repository history. Deploys are incremental: a local checkout of gh-pages is kept in build/pages, the dist is
# synced into it by checksum, and git only uploads the blobs the remote does not already have. Re-rendered tiles
# therefore cost only their own bytes, whether you sync everything or name the changed paths.
#
# usage: tools/deploy_pages.sh [--dist DIR] [--only PATH]... [--dry-run]
#   --dist DIR   built site (default build/dist; make it with tools/build_dist.sh)
#   --only PATH  sync just this path (relative to the dist root, e.g. tiles/2025/2025_files/9); repeatable.
#                Files outside the named paths stay as deployed. Without --only the whole dist is mirrored.
#   --dry-run    list what would change, push nothing
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
DIST="$HERE/build/dist"; ONLY=(); DRY=0
while [ $# -gt 0 ]; do
  case "$1" in
    --dist) DIST="$2"; shift 2 ;;
    --only) ONLY+=("${2%/}"); shift 2 ;;
    --dry-run) DRY=1; shift ;;
    -h|--help) sed -n '2,15p' "$0"; exit 0 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done
DIST="$(cd "$DIST" && pwd)"
REMOTE="$(git -C "$HERE" remote get-url origin)"
SRC="$(git -C "$HERE" rev-parse --short HEAD)"
PAGES="$HERE/build/pages"
test -f "$DIST/index.html" && test -f "$DIST/tiles/manifest.json" || { echo "dist incomplete: $DIST" >&2; exit 1; }

# local checkout of the deployed branch
if [ ! -d "$PAGES/.git" ]; then
  rm -rf "$PAGES"; mkdir -p "$PAGES"; git -C "$PAGES" init -q -b gh-pages
  git -C "$PAGES" remote add origin "$REMOTE"
fi
git -C "$PAGES" remote set-url origin "$REMOTE"
if git -C "$PAGES" fetch -q --depth 1 origin gh-pages 2>/dev/null; then
  git -C "$PAGES" reset -q --hard FETCH_HEAD
  BASE="$(git -C "$PAGES" rev-parse HEAD)"
else
  BASE=""; [ ${#ONLY[@]} -eq 0 ] || { echo "--only needs an existing gh-pages branch" >&2; exit 1; }
fi

# sync by content, so unchanged files keep their stat data and git does not rehash them
if [ ${#ONLY[@]} -eq 0 ]; then
  rsync -a --checksum --delete --exclude /.git "$DIST/" "$PAGES/"
else
  for p in "${ONLY[@]}"; do
    test -e "$DIST/$p" || { echo "not in dist: $p" >&2; exit 1; }
    rsync -a --checksum --delete -R "$DIST/./$p" "$PAGES/"
  done
fi
touch "$PAGES/.nojekyll"
git -C "$PAGES" add -A
ST="$(git -C "$PAGES" status --porcelain)"
CHANGED="$(printf '%s' "$ST" | grep -c . || true)"
printf '%s\n' "$ST" | awk 'NF {print $1}' | sort | uniq -c | sed 's/^/  /'
printf '%s\n' "$ST" | awk 'NR <= 20' | sed 's/^/  /'
if [ "$CHANGED" = 0 ]; then echo "nothing changed; gh-pages left as is"; exit 0; fi
if [ "$DRY" = 1 ]; then echo "dry run: $CHANGED paths would change"; git -C "$PAGES" reset -q; exit 0; fi

# one parentless commit, so the branch history never grows
TREE="$(git -C "$PAGES" write-tree)"
MSG="Deploy site from main@$SRC

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
COMMIT="$(git -C "$PAGES" commit-tree "$TREE" -m "$MSG")"
git -C "$PAGES" reset -q --soft "$COMMIT"
git -C "$PAGES" push -q -f origin HEAD:gh-pages
echo "deployed main@$SRC to gh-pages: $CHANGED paths changed (site $(du -sh "$DIST" | cut -f1))"
