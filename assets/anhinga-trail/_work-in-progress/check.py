"""Step 6: consistency checks on the finished pack."""
import json, os, re, sys
from PIL import Image
PACK = '/home/claude/packs/anhinga-trail/pack'
m = json.load(open(PACK + '/manifest.json')); A = m['assets']; bad = []
files = {a['file'] for a in A}
if len(files) != len(A): bad.append('duplicate file entries in manifest')
for a in A:
    p = f"{PACK}/{a['file']}"
    if not os.path.exists(p): bad.append('missing on disk: ' + a['file']); continue
    im = Image.open(p)
    if (im.width, im.height) != (a['width'], a['height']): bad.append(f"size mismatch {a['file']}")
    lim = 640 if a['kind'] == 'cutout' else 800 if a['source'] == 'iNaturalist' else 1400
    if max(im.size) > lim: bad.append(f"too large {a['file']} {im.size}")
    if a['kind'] == 'cutout':
        if im.mode != 'RGBA': bad.append('cutout without alpha: ' + a['file'])
        if not a.get('pose') or a.get('faces') not in ('left', 'right', 'front', 'back', 'up', 'down'): bad.append('cutout without pose/faces: ' + a['file'])
        if not a.get('derived_from'): bad.append('cutout without derived_from: ' + a['file'])
        elif not a['derived_from'].startswith('http') and a['derived_from'] not in files: bad.append('derived_from not in manifest: ' + a['file'])
        if not re.search(r'-cutout-[a-z0-9-]+\.webp$', a['file']): bad.append('cutout name pattern: ' + a['file'])
    lic = a.get('license') or ''
    ok = bool(re.match(r'^(CC0( 1\.0)?|CC BY( \d\.\d)?|CC BY-SA( \d\.\d)?|Public domain|PDM.*|CC BY-SA \d\.\d [a-z]+|CC BY \d\.\d [a-z]+)$', lic, re.I)) and not re.search(r'\bNC\b|\bND\b', lic, re.I)
    if not ok: bad.append(f"licence out of policy: {a['file']} [{lic}]")
    for k in ('attribution', 'source_url', 'original_url', 'license_url', 'description', 'author'):
        if not a.get(k): bad.append(f"no {k}: {a['file']}")
    if a['source'] == 'iNaturalist' and 'inaturalist-open-data' not in a['original_url']: bad.append('not open-data: ' + a['file'])
disk = set()
for dp, _, fs in os.walk(PACK):
    for fn in fs:
        if fn.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif')): disk.add(os.path.relpath(os.path.join(dp, fn), PACK))
for f in sorted(disk - files): bad.append('on disk but not in manifest: ' + f)
# per-species limits and info.json
import collections
per = collections.defaultdict(lambda: {'photo': 0, 'cutout': 0})
for a in A:
    if a['source'] == 'iNaturalist': per[os.path.dirname(a['file'])][a['kind']] += 1
for d, c in per.items():
    if c['photo'] > 4: bad.append(f'more than 4 photos: {d}')
    if c['cutout'] > 3: bad.append(f'more than 3 cutouts: {d}')
    if d.startswith('vegetation') and c['cutout']: bad.append(f'plant with cutout: {d}')
    if not os.path.exists(f'{PACK}/{d}/info.json'): bad.append(f'no info.json: {d}')
    else:
        inf = json.load(open(f'{PACK}/{d}/info.json'))
        if len(inf.get('more_openly_licensed_photos') or []) > 40: bad.append('more than 40 links: ' + d)
for f in ['README.md', 'manifest.csv', 'CREDITS.md', 'references/species-index.md', 'references/behaviour-and-scale.md', 'references/place-and-features.md', 'references/atmosphere.md', 'references/sources.md', 'references/research-notes.md']:
    if not os.path.exists(f'{PACK}/{f}'): bad.append('missing ' + f)
n_site = sum(1 for a in A if a['source'] == 'Wikimedia Commons')
tot = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fs in os.walk(PACK) for fn in fs)
print('assets', len(A), 'on disk', len(disk), 'site photos', n_site, 'size MB', round(tot / 1e6, 2))
print('licences', dict(collections.Counter(a['license'] for a in A)))
print('PROBLEMS', len(bad)); [print(' -', b) for b in bad[:80]]
sys.exit(1 if bad else 0)
