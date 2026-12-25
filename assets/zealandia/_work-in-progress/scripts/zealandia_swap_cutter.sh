#!/bin/bash
# Restart this site's cutter under its site-specific name at the next batch boundary. Kills only a PID whose cwd is this site's work folder.
cd /home/claude/packs/zealandia/work || exit 1
OLD=32353
n0=$(grep -c '^batch' logs/cut2.log)
for i in $(seq 1 240); do
  [ "$(grep -c '^batch' logs/cut2.log)" -gt "$n0" ] && break
  [ -d /proc/$OLD ] || break
  sleep 2
done
if [ -d /proc/$OLD ] && [ "$(readlink /proc/$OLD/cwd)" = "/home/claude/packs/zealandia/work" ]; then kill $OLD; sleep 1; fi
nohup python3 -I scripts/zealandia_cut.py >> logs/zealandia_cut.log 2>&1 &
echo "swapped at $(date)" >> logs/zealandia_cut.log
