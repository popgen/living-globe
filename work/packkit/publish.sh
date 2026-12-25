#!/bin/bash
# Usage: publish.sh <site>   Publishes /home/claude/packs/<site>/pack as assets/<site>/ on branch <site>-assets. Serialised across agents.
set -euo pipefail
SITE="$1"; SRC="/home/claude/packs/$SITE/pack"; WT="/home/claude/packs/$SITE/wt"; BR="$SITE-assets"
[ -f "$SRC/manifest.json" ] || { echo "no manifest.json in $SRC"; exit 1; }
[ -f "$SRC/README.md" ] || { echo "no README.md in $SRC"; exit 1; }
exec 9>/home/claude/packkit/locks/git.lock; flock 9
cd /home/claude/globe
for i in 1 2 3; do git fetch -q origin main && break || sleep 20; done
if [ -d "$WT" ]; then git worktree remove --force "$WT" || rm -rf "$WT"; git worktree prune; fi
git branch -D "$BR" 2>/dev/null || true
git worktree add -q --no-checkout "$WT" -b "$BR" origin/main
cd "$WT"
git sparse-checkout init --no-cone
git sparse-checkout set "/assets/$SITE/"
git read-tree -mu HEAD
mkdir -p "assets/$SITE"; rm -rf "assets/$SITE"; mkdir -p "assets/$SITE"
cp -r "$SRC/." "assets/$SITE/"
git add --sparse "assets/$SITE"
git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit -q -m "Add $SITE research and asset pack under assets/$SITE [skip netlify]"
OUT=$(git diff --name-only origin/main..HEAD | grep -v "^assets/$SITE/" || true)
[ -z "$OUT" ] || { echo "ABORT: files outside assets/$SITE changed: $OUT"; exit 1; }
for i in 1 2 3 4; do git push -u origin "$BR" 2>&1 | tail -2 && break || sleep 30; done
echo "published $BR at $(git rev-parse --short HEAD), $(git diff --name-only origin/main..HEAD | wc -l) files"
