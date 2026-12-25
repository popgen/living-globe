#!/bin/bash
# After driver2 finishes its next batch, replace it with driver3. Kills only a PID whose cwd is this site's work folder.
ME=/home/claude/packs/boulders-beach/work; cd "$ME"
n0=$(grep -c " batch " logs/cut.log)
while [ "$(grep -c " batch " logs/cut.log)" = "$n0" ]; do sleep 5; done
for p in $(pgrep -f "bb_cut_driver2\.py"); do
  [ "$(readlink /proc/$p/cwd)" = "$ME" ] && kill "$p" && echo "stopped driver2 $p"
done
sleep 1
nohup python3 -I scripts/bb_cut_driver3.py >> logs/cut.log 2>&1 &
echo "started driver3"
