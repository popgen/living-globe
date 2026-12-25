#!/usr/bin/env python3
"""Validate the pack: manifest <-> disk, licences in policy, attribution and source_url present, size limits, info.json consistency."""
import json, os, re, sys
from PIL import Image
PACK = '/home/claude/packs/boulders-beach/pack/'
m = json.load(open(PACK + 'manifest.json', encoding='utf-8')); A = m['assets']; bad = []
files = {a['file'] for a in A}
if len(files) != len(A): bad.append('duplicate file entries in manifest')
for a in A:
    p = PACK + a['file']
    if not os.path.exists(p): bad.append('missing on disk: ' + a['file']); continue
    for k in ('attribution', 'source_url', 'original_url', 'license', 'license_url', 'description', 'category', 'group', 'kind', 'subject'):
        if not a.get(k): bad.append(f'{a["file"]}: empty {k}')
    if not re.match(r'^(CC0 1\.0|Public domain|CC BY(-SA)? \d\.\d( [a-z]{2})?)$', a['license']) or re.search(r'NC|ND', a['license']): bad.append(f'{a["file"]}: licence out of policy: {a["license"]}')
    im = Image.open(p); w, h = im.size
    if (w, h) != (a['width'], a['height']): bad.append(f'{a["file"]}: size mismatch')
    lim = 640 if a['kind'] == 'cutout' else (800 if a['category'] in ('wildlife', 'vegetation') else 1400)
    if max(w, h) > lim: bad.append(f'{a["file"]}: {max(w, h)} px exceeds {lim}')
    if a['kind'] == 'cutout':
        if not a.get('pose') or a.get('faces') not in ('left', 'right', 'front', 'back', 'top'): bad.append(f'{a["file"]}: pose/faces missing')
        if not a.get('derived_from'): bad.append(f'{a["file"]}: derived_from missing')
        if im.mode != 'RGBA': bad.append(f'{a["file"]}: no alpha channel')
        if a.get('derived_from_in_pack') and not os.path.exists(PACK + a['derived_from']): bad.append(f'{a["file"]}: derived_from not on disk')
    if a['source'] == 'iNaturalist' and 'inaturalist-open-data' not in a['original_url']: bad.append(f'{a["file"]}: original not on inaturalist-open-data')
on_disk = set()
for dp, _, fs in os.walk(PACK):
    for fn in fs:
        if fn.lower().rsplit('.', 1)[-1] in ('jpg', 'jpeg', 'png', 'webp', 'gif'): on_disk.add(os.path.relpath(os.path.join(dp, fn), PACK))
for f in sorted(on_disk - files): bad.append('on disk but not in manifest: ' + f)
ninfo = 0
for dp, _, fs in os.walk(PACK):
    if 'info.json' in fs:
        ninfo += 1; i = json.load(open(os.path.join(dp, 'info.json'), encoding='utf-8'))
        for x in i['photos'] + i['cutouts']:
            if not os.path.exists(os.path.join(dp, x['file'])): bad.append(f'{dp}: info.json lists missing file {x["file"]}')
        if len(i['photos']) > 4: bad.append(f'{dp}: more than 4 reference photos')
        if len(i['more_openly_licensed_photos']) > 40: bad.append(f'{dp}: more than 40 links')
for f in ['README.md', 'CREDITS.md', 'manifest.csv', 'references/species-index.md', 'references/behaviour-and-scale.md', 'references/place-and-features.md', 'references/atmosphere.md', 'references/sources.md', 'references/research-notes.md']:
    if not os.path.exists(PACK + f): bad.append('missing ' + f)
tot = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fs in os.walk(PACK) for fn in fs)
print(f'{len(A)} manifest entries, {len(on_disk)} image files on disk, {ninfo} info.json, {tot / 1e6:.2f} MB, problems: {len(bad)}')
for b in bad[:60]: print('  ', b)
sys.exit(1 if bad else 0)
