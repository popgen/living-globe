#!/usr/bin/env python3
"""Boulders Beach background-removal driver (v2). Light process; each batch (<=60 images) runs in a subprocess while holding the shared heavy_cpu lock.
Work order comes from state/plan.json ([[slug, photo_id], ...]) which is re-read before every batch, so priorities can change without a restart."""
import sys, json, os, time, subprocess
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import heavy_cpu
W = '/home/claude/packs/boulders-beach/work'
OUT = W + '/state/cutouts.json'; PLAN = W + '/state/plan.json'
CG = '/sys/fs/cgroup/memory/process_api/01a2ab18-176f-7606-ae69-a98089b5f3f2/claude-code-bash'
BATCH = 60
def headroom_mb():
    try:
        lim = int(open(CG + '/memory.limit_in_bytes').read()); rss = 0
        for l in open(CG + '/memory.stat'):
            if l.startswith('total_rss '): rss = int(l.split()[1])
        return (lim - rss) // 2**20
    except Exception: return 9999
def load(p, d):
    try: return json.load(open(p))
    except Exception: return d
def todo():
    out = load(OUT, {}); plan = load(PLAN, [])
    return [{'slug': s, 'pid': p} for s, p in plan if str(p) not in out.get(s, {}) and os.path.exists(f'{W}/dl/{s}/{p}.jpg')]
idle = 0
while not os.path.exists(W + '/state/CUT_STOP'):
    t = todo()
    if not t:
        idle += 1
        if idle > 240: break
        time.sleep(30); continue
    idle = 0; t0 = time.time()
    with heavy_cpu():
        t1 = time.time(); batch = todo()[:BATCH]           # re-read the plan at the moment the lock is ours
        if not batch: continue
        if headroom_mb() < 1500:
            print(f'low memory headroom {headroom_mb()} MB, backing off', flush=True); ran = None
        else:
            json.dump(batch, open(W + '/state/batch_in.json', 'w'))
            if os.path.exists(W + '/state/batch_out.json'): os.remove(W + '/state/batch_out.json')
            r = subprocess.run([sys.executable, '-I', W + '/scripts/bb_cut_batch.py', W + '/state/batch_in.json', W + '/state/batch_out.json'], capture_output=True, text=True)
            res = load(W + '/state/batch_out.json', {}); out = load(OUT, {})
            for slug, d in res.items(): out.setdefault(slug, {}).update(d)
            json.dump(out, open(OUT + '.tmp', 'w'), indent=1); os.replace(OUT + '.tmp', OUT)
            ran = (r.stdout.strip()[-80:], r.stderr.strip()[-200:] if r.returncode else '')
    if ran is None: time.sleep(45); continue
    print(f'{time.strftime("%H:%M:%S")} batch {len(batch)} ({batch[0]["slug"]}..{batch[-1]["slug"]}) waited {t1 - t0:.0f}s ran {time.time() - t1:.0f}s; left {len(todo())}; {ran}', flush=True)
print('DONE', flush=True)
