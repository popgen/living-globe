#!/usr/bin/env python3
"""Write state/plan.json from picks.CUT_CHOICE: round 1 = first two choices of every species, round 2 = the rest. Extra args 'slug:cand,cand' are put first."""
import sys, json
sys.path.insert(0, '/home/claude/packs/boulders-beach/work/scripts')
import picks
W = '/home/claude/packs/boulders-beach/work'
h = json.load(open(W + '/state/harvest.json')); plan = []
for a in sys.argv[1:]:
    s, cs = a.split(':'); plan += [[s, h[s]['candidates'][int(c) - 1]] for c in cs.split(',')]
try: ex = json.load(open(W + '/state/extra.json'))
except Exception: ex = {}
for s, pids in ex.items(): plan += [[s, p] for p in pids]
for lo, hi in [(0, 2), (2, 9)]:
    for s, cs in picks.CUT_CHOICE.items(): plan += [[s, h[s]['candidates'][c - 1]] for c in cs[lo:hi]]
seen = set(); out = []
for s, p in plan:
    if (s, p) not in seen: seen.add((s, p)); out.append([s, p])
done = json.load(open(W + '/state/cutouts.json'))
json.dump(out, open(W + '/state/plan.json', 'w')); print(len(out), 'planned;', sum(1 for s, p in out if str(p) not in done.get(s, {})), 'still to cut')
