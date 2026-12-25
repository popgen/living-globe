#!/usr/bin/env python3
"""Download large-size photos for extra candidates listed in state/extra.json."""
import sys, json, os
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import inat_photo
W = '/home/claude/packs/boulders-beach/work'
h = json.load(open(W + '/state/harvest.json')); ex = json.load(open(W + '/state/extra.json'))
for slug, pids in ex.items():
    pool = {p['photo_id']: p for p in h[slug]['pool']}; os.makedirs(f'{W}/dl/{slug}', exist_ok=True)
    for pid in pids:
        fn = f'{W}/dl/{slug}/{pid}.jpg'
        if os.path.exists(fn): continue
        try: open(fn, 'wb').write(inat_photo(pool[pid]['url_square'].replace('/square.', '/large.')))
        except Exception as e: print('fail', slug, pid, repr(e)[:80])
print('extra downloaded')
