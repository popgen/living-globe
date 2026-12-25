"""Step 6 checks: manifest <-> disk, licence policy, attribution and source_url on every entry, size limits, info.json consistency."""
import sys, os, re
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
from PIL import Image

M = json.load(open(PACK + 'manifest.json')); assets = M['assets']
errs = []
files = {a['file'] for a in assets}
if len(files) != len(assets): errs.append('duplicate file entries in manifest')
for a in assets:
    p = PACK + a['file']
    if not os.path.exists(p): errs.append('missing on disk: ' + a['file']); continue
    im = Image.open(p)
    if (im.width, im.height) != (a['width'], a['height']): errs.append('size mismatch: ' + a['file'])
    lim = 640 if a['kind'] == 'cutout' else 800 if a['species'] else 1400
    if max(im.size) > lim: errs.append(f"too large ({im.size}): {a['file']}")
    if a['kind'] == 'cutout':
        if im.mode != 'RGBA': errs.append('cutout without alpha: ' + a['file'])
        if not a.get('pose') or a.get('faces') not in ('left', 'right', 'front', 'back', 'top'): errs.append('cutout without pose/faces: ' + a['file'])
        if not re.search(r'-cutout-[a-z0-9-]+\.webp$', a['file']): errs.append('cutout name: ' + a['file'])
    L = (a.get('license') or '').upper()
    ok = (L.startswith('CC0') or L.startswith('CC BY') or 'PUBLIC DOMAIN' in L or L.startswith('PD')) and 'NC' not in L and 'ND' not in L
    if not ok: errs.append(f"licence out of policy ({a.get('license')}): {a['file']}")
    for k in ('attribution', 'source_url', 'original_url', 'license_url', 'description', 'author'):
        if not a.get(k): errs.append(f'no {k}: ' + a['file'])
    if a['source'] == 'iNaturalist' and 'inaturalist-open-data' not in a['original_url']: errs.append('not open-data: ' + a['file'])
on_disk = set()
for dp, _, fs in os.walk(PACK):
    for fn in fs:
        if fn.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif')):
            on_disk.add(os.path.relpath(os.path.join(dp, fn), PACK))
for f in sorted(on_disk - files): errs.append('on disk but not in manifest: ' + f)
# info.json consistency
n_info = 0
for dp, _, fs in os.walk(PACK):
    if 'info.json' in fs:
        n_info += 1; info = json.load(open(os.path.join(dp, 'info.json'))); rel = os.path.relpath(dp, PACK)
        for ph in info['photos']:
            if f"{rel}/{ph['file']}" not in files: errs.append('info photo not in manifest: ' + rel + '/' + ph['file'])
        for c in info['cutouts']:
            if f"{rel}/{c['file']}" not in files: errs.append('info cutout not in manifest: ' + rel + '/' + c['file'])
            if c.get('derived_from') and not os.path.exists(os.path.join(dp, c['derived_from'])): errs.append('derived_from missing: ' + rel + '/' + c['file'])
        if len(info['photos']) > 4 or len(info['cutouts']) > 3 or len(info['more_openly_licensed_photos']) > 40: errs.append('over the per-species limits: ' + rel)
        if rel.startswith('vegetation') and info['cutouts']: errs.append('plant with cutout: ' + rel)
for req in ('README.md', 'CREDITS.md', 'manifest.csv', 'references/species-index.md', 'references/behaviour-and-scale.md', 'references/place-and-features.md', 'references/atmosphere.md', 'references/sources.md', 'references/research-notes.md'):
    if not os.path.exists(PACK + req): errs.append('missing ' + req)
import csv
rows = list(csv.DictReader(open(PACK + 'manifest.csv', encoding='utf-8')))
if len(rows) != len(assets): errs.append('csv rows != manifest assets')
tot = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fs in os.walk(PACK) for fn in fs)
print(f'{len(assets)} manifest entries, {len(on_disk)} image files on disk, {n_info} info.json, pack size {tot / 1e6:.2f} MB')
print('ERRORS:', len(errs)); [print(' -', e) for e in errs[:60]]
