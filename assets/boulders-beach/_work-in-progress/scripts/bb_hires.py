#!/usr/bin/env python3
"""Queue high-resolution re-cuts for chosen cutouts whose subject is small in the 1024 px photo: download the iNaturalist original and append [slug, photo_id, 'hi'] to state/plan.json.
Usage: bb_hires.py [max_items]"""
import sys, json, os
sys.path.insert(0, '/home/claude/packkit'); sys.path.insert(0, '/home/claude/packs/boulders-beach/work/scripts')
from ratelimit import inat_photo
import picks
W = '/home/claude/packs/boulders-beach/work'
H = json.load(open(W + '/state/harvest.json')); C = json.load(open(W + '/state/cutouts.json')); plan = json.load(open(W + '/state/plan.json'))
lim = int(sys.argv[1]) if len(sys.argv) > 1 else 60; cand = []
for slug, specs in picks.CUTOUTS.items():
    v = H[slug]; pool = {p['photo_id']: p for p in v['pool']}
    for ref, variant, pose, faces, note in specs:
        pid = v['pool'][int(ref[1:])]['photo_id'] if str(ref).startswith('e') else v['candidates'][int(ref) - 1]
        r = C[slug].get(str(pid)); p = pool[pid]
        if not r or str(pid) + '-hi' in C[slug]: continue
        dims = (r['group']['w'], r['group']['h']) if variant == 'group' else (r['w'], r['h'])
        scale = max(p.get('w') or 0, p.get('h') or 0) / 1024.0
        if max(dims) < 520 and scale >= 1.4: cand.append((max(dims) , slug, pid, p, round(scale, 2)))
cand.sort(key=lambda c: (c[1] != 'african-penguin', c[0]))
have = {(a[0], a[1]) for a in plan if len(a) > 2}
n = 0
for size, slug, pid, p, scale in cand[:lim]:
    os.makedirs(f'{W}/dl_orig/{slug}', exist_ok=True); fn = f'{W}/dl_orig/{slug}/{pid}.jpg'
    if not os.path.exists(fn):
        try: open(fn, 'wb').write(inat_photo(p['url_original']))
        except Exception as e: print('fail', slug, pid, repr(e)[:60]); continue
    if (slug, pid) not in have: plan.append([slug, pid, 'hi']); n += 1
    print(f'{slug} {pid} cut {size}px x{scale}')
json.dump(plan, open(W + '/state/plan.json.tmp', 'w')); os.replace(W + '/state/plan.json.tmp', W + '/state/plan.json')
print(len(cand), 'small cutouts;', n, 'queued')
