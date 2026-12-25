#!/usr/bin/env python3
"""Boulders Beach background-removal driver (v3). Like v2, plus high-resolution re-cuts: plan items [slug, photo_id, "hi"] are cut from the iNaturalist original in dl_orig/."""
import sys, json, os, time, subprocess
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import heavy_cpu
W = '/home/claude/packs/boulders-beach/work'
OUT = W + '/state/cutouts.json'; PLAN = W + '/state/plan.json'
def _cg():
    try:
        for l in open('/proc/self/cgroup'):
            if ':memory:' in l: return '/sys/fs/cgroup/memory' + l.strip().split(':', 2)[2]
    except Exception: pass
    return ''
CG = _cg()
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
    out = load(OUT, {}); t = []
    for it in load(PLAN, []):
        s, p = it[0], it[1]; hi = len(it) > 2 and it[2] == 'hi'
        src = f'{W}/dl_orig/{s}/{p}.jpg' if hi else f'{W}/dl/{s}/{p}.jpg'
        if str(p) + ('-hi' if hi else '') in out.get(s, {}) or not os.path.exists(src): continue
        t.append({'slug': s, 'pid': p, **({'tag': '-hi', 'src': src} if hi else {})})
    return t
idle = 0
while not os.path.exists(W + '/state/CUT_STOP'):
    if not todo():
        idle += 1
        if idle > 240: break
        time.sleep(30); continue
    idle = 0; t0 = time.time()
    with heavy_cpu():
        t1 = time.time(); batch = todo()[:BATCH]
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
