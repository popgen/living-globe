#!/bin/bash
# Keep fetching Commons file pages and thumbnails for whatever is in commons/titles.json until work/data/commons.stop exists.
cd /home/claude/packs/zealandia/work || exit 1
while [ ! -f data/commons.stop ]; do
  MAXN=5 python3 -I scripts/zealandia_commons_meta.py >> logs/zealandia_commons_meta.log 2>&1
  python3 -I scripts/zealandia_commons_img.py >> logs/zealandia_commons_img.log 2>&1
  sleep 20
done
