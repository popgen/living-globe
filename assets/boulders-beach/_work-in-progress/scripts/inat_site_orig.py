#!/usr/bin/env python3
"""Download the original-size files (up to 2048 px) of the iNaturalist site photos listed in picks.INAT_SITE."""
import sys, json, os
sys.path.insert(0, '/home/claude/packkit'); sys.path.insert(0, '/home/claude/packs/boulders-beach/work/scripts')
from ratelimit import inat_photo
import picks
W = '/home/claude/packs/boulders-beach/work'; v = json.load(open(W + '/state/harvest.json'))['african-penguin']
for i, topic, cap, note in picks.INAT_SITE:
    p = v['pool'][i]; fn = f'{W}/inat_site/orig_{p["photo_id"]}.jpg'
    if os.path.exists(fn): continue
    try: open(fn, 'wb').write(inat_photo(p['url_original']))
    except Exception as e: print('fail', i, repr(e)[:80])
print('done', len(os.listdir(W + '/inat_site')))
