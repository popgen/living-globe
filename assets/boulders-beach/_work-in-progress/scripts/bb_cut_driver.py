#!/usr/bin/env python3
"""Driver for background removal. Light process; each batch (<=60 images) runs in a subprocess while holding the shared heavy_cpu lock.
Order: first 8 candidates of every species, then extra penguin candidates, then the remaining candidates."""
import sys, json, os, time, subprocess
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import heavy_cpu
W = '/home/claude/packs/boulders-beach/work'
STATE = W + '/state/harvest.json'; OUT = W + '/state/cutouts.json'; EXTRA = W + '/state/extra.json'; STOP = W + '/state/STOP_PASS2'
CG = '/sys/fs/cgroup/memory/process_api/01a2ab18-176f-7606-ae69-a98089b5f3f2/claude-code-bash'
BATCH = 60; FIRST = 6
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
    h = load(STATE, {}); out = load(OUT, {}); ex = load(EXTRA, {}); a = []; b = []; c = []
    for slug, v in h.items():
        if not v.get('animal'): continue
        for i, pid in enumerate(v['candidates']):
            if str(pid) in out.get(slug, {}): continue
            (a if i < FIRST else c).append({'slug': slug, 'pid': pid})
    for slug, pids in ex.items():
        for pid in pids:
            if str(pid) not in out.get(slug, {}): b.append({'slug': slug, 'pid': pid})
    if os.path.exists(STOP): c = []
    return b + a + c, len(h) >= 92 and all(v.get('complete') for v in h.values())
idle = 0
while True:
    t, complete = todo()
    if not t:
        if complete: idle += 1
        if idle > 120: break            # an hour with nothing to do
        time.sleep(30); continue
    idle = 0; batch = t[:BATCH]; t0 = time.time()
    with heavy_cpu():
        t1 = time.time()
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
    print(f'batch {len(batch)} ({batch[0]["slug"]}..{batch[-1]["slug"]}) waited {t1 - t0:.0f}s ran {time.time() - t1:.0f}s; left {len(t) - len(batch)}; {ran}', flush=True)
    time.sleep(2)
print('DONE', flush=True)
