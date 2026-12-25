"""Step 6 checks on the finished pack."""
import json, os, re, sys
from PIL import Image
PACK = '/home/claude/packs/plitvice-lakes/pack/'
m = json.load(open(PACK + 'manifest.json')); A = m['assets']; bad = []; warn = []
files = {a['file'] for a in A}
if len(files) != len(A): bad.append(f'duplicate manifest files: {len(A) - len(files)}')
for a in A:
    p = PACK + a['file']
    if not os.path.exists(p): bad.append('missing on disk: ' + a['file']); continue
    im = Image.open(p)
    if (im.width, im.height) != (a['width'], a['height']): bad.append(f"size mismatch {a['file']}")
    lim = 640 if a['kind'] == 'cutout' else (800 if a['category'] in ('wildlife', 'vegetation') else 1400)
    if max(im.size) > lim: bad.append(f"too large {a['file']} {im.size}")
    if a['kind'] == 'cutout':
        if im.mode != 'RGBA': bad.append('cutout without alpha: ' + a['file'])
        if not a.get('pose') or a.get('faces') not in ('left', 'right', 'front'): bad.append('cutout pose/faces: ' + a['file'])
        if not a.get('derived_from') or a['derived_from'] not in files: bad.append('cutout derived_from not in pack: ' + a['file'])
    if not re.match(r'^(CC0( 1\.0)?|CC BY(-SA)? \d\.\d( [a-z]{2,})?|Public domain)$', a.get('license') or ''): bad.append(f"licence out of policy: {a['file']} -> {a.get('license')!r}")
    if re.search(r'NC|ND', a.get('license') or ''): bad.append('NC/ND: ' + a['file'])
    for k in ('attribution', 'source_url', 'original_url', 'license_url', 'description', 'subject'):
        if not a.get(k): bad.append(f"empty {k}: {a['file']}")
on_disk = set()
for dp, _, fs in os.walk(PACK):
    for fn in fs:
        if fn.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')): on_disk.add(os.path.relpath(os.path.join(dp, fn), PACK))
for f in sorted(on_disk - files): bad.append('on disk but not in manifest: ' + f)
S = json.load(open('/home/claude/packs/plitvice-lakes/species.json'))
for s in S:
    p = PACK + f"{s['folder']}/{s['slug']}/info.json"
    if not os.path.exists(p): bad.append('no info.json: ' + s['slug']); continue
    i = json.load(open(p))
    if len(i['photos']) > 4 or len(i['cutouts']) > 3: bad.append('too many files: ' + s['slug'])
    if len(i['more_openly_licensed_photos']) > 40: bad.append('more than 40 links: ' + s['slug'])
    if not i.get('research'): warn.append('no research entry: ' + s['slug'])
    for k in i['photos'] + i['cutouts']:
        if f"{s['folder']}/{s['slug']}/{k['file']}" not in files: bad.append('info.json file not in manifest: ' + k['file'])
for f in ['README.md', 'CREDITS.md', 'manifest.csv', 'references/species-index.md', 'references/behaviour-and-scale.md', 'references/place-and-features.md', 'references/atmosphere.md', 'references/sources.md', 'references/research-notes.md']:
    if not os.path.exists(PACK + f): bad.append('missing ' + f)
tot = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fs in os.walk(PACK) for fn in fs)
print('assets', len(A), '| images on disk', len(on_disk), '| pack size %.1f MB' % (tot / 1e6), '| problems', len(bad))
for b in bad[:80]: print('  -', b)
print('warnings', len(warn))
for b in warn: print('  ~', b)
sys.exit(1 if bad else 0)
