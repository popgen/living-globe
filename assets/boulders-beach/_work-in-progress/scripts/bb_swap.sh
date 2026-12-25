#!/bin/bash
# After the old driver finishes its next batch, replace it with the plan-driven driver. Kills only a PID whose cwd is this site's work folder.
ME=/home/claude/packs/boulders-beach/work; cd "$ME"
n0=$(grep -c "^batch\|batch " logs/cut.log)
while [ "$(grep -c "^batch\|batch " logs/cut.log)" = "$n0" ]; do sleep 5; done
for p in $(pgrep -f "bb_cut_driver\.py"); do
  [ "$(readlink /proc/$p/cwd)" = "$ME" ] && kill "$p" && echo "stopped old driver $p"
done
sleep 1
nohup python3 -I scripts/bb_cut_driver2.py >> logs/cut.log 2>&1 &
echo "started driver2"
