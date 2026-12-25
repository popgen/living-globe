#!/bin/bash
# Sungei Buloh pack: one CPU-lock waiter at a time. Loop: top up downloads, cut one batch, make sheets, final-cut one batch of chosen cutouts. Stops when data/STOP exists.
cd /home/claude/packs/sungei-buloh/work
while [ ! -f data/STOP ]; do
  python3 -I scripts/sb_download.py 12 > data/download.log 2>&1
  MAX_BATCHES=1 python3 -I scripts/sb_cut.py >> data/cut.log 2>&1
  python3 -I scripts/sb_sheet.py >> data/sheet.log 2>&1
  if [ -f data/choices.json ]; then MAX_BATCHES=1 python3 -I scripts/sb_final_cut.py >> data/final_cut.log 2>&1; fi
  if tail -4 data/cut.log | grep -q "^todo 0" && tail -3 data/final_cut.log | grep -q "^todo 0"; then sleep 30; fi
  sleep 3
done
