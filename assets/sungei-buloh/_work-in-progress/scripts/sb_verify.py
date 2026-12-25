"""Step 6: consistency checks on pack/."""
import json, os, re, csv, collections
from PIL import Image
PACK = '/home/claude/packs/sungei-buloh/pack/'
m = json.load(open(PACK + 'manifest.json')); assets = m['assets']
files = {a['file'] for a in assets}; bad = []
if len(files) != len(assets): bad.append('duplicate file entries in manifest')
for a in assets:
    p = PACK + a['file']
    if not os.path.exists(p): bad.append('missing on disk: ' + a['file']); continue
    im = Image.open(p)
    if (im.width, im.height) != (a['width'], a['height']): bad.append('size mismatch: ' + a['file'])
    lim = 640 if a['kind'] == 'cutout' else 800 if a['category'] in ('wildlife', 'vegetation') else 1400
    if max(im.size) > lim: bad.append(f'too large ({im.size}): ' + a['file'])
    if a['kind'] == 'cutout':
        if im.mode != 'RGBA': bad.append('cutout without alpha: ' + a['file'])
        if not a.get('pose') or a.get('faces') not in ('left', 'right', 'front'): bad.append('cutout without pose/faces: ' + a['file'])
        if not a.get('derived_from') or a['derived_from'] not in files: bad.append('cutout derived_from not in pack: ' + a['file'])
    lic = a.get('license') or ''
    t = lic.lower().replace('-', ' ').split()
    if not (re.match(r'^(CC0|CC BY(-SA)? \d|Public domain|PD)', lic)) or 'nc' in t or 'nd' in t: bad.append(f'licence out of policy ({lic}): ' + a['file'])
    for k in ['attribution', 'source_url', 'original_url', 'license_url', 'description', 'source']:
        if not a.get(k): bad.append(f'no {k}: ' + a['file'])
    if a['source'] == 'iNaturalist' and 'inaturalist-open-data' not in a['original_url']: bad.append('not open-data: ' + a['file'])
on_disk = set()
for dp, _, fs in os.walk(PACK):
    for fn in fs:
        if fn.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.gif')): on_disk.add(os.path.relpath(os.path.join(dp, fn), PACK))
for f in sorted(on_disk - files): bad.append('on disk but not in manifest: ' + f)
rows = list(csv.DictReader(open(PACK + 'manifest.csv', encoding='utf-8')))
if len(rows) != len(assets): bad.append('manifest.csv row count differs')
# info.json checks
n_info = 0; more = 0
for dp, _, fs in os.walk(PACK):
    if 'info.json' in fs:
        n_info += 1; i = json.load(open(os.path.join(dp, 'info.json')))
        for ph in i['photos'] + i['cutouts']:
            if not os.path.exists(os.path.join(dp, ph['file'])): bad.append('info.json lists a missing file: ' + dp + '/' + ph['file'])
        if len(i['photos']) > 4: bad.append('more than 4 photos: ' + dp)
        if len(i['cutouts']) > 3: bad.append('more than 3 cutouts: ' + dp)
        if len(i['more_openly_licensed_photos']) > 40: bad.append('more than 40 links: ' + dp)
        more += len(i['more_openly_licensed_photos'])
for f in ['README.md', 'CREDITS.md', 'references/species-index.md', 'references/behaviour-and-scale.md', 'references/place-and-features.md', 'references/atmosphere.md', 'references/sources.md', 'references/research-notes.md']:
    if not os.path.exists(PACK + f): bad.append('missing doc: ' + f)
tot = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fs in os.walk(PACK) for fn in fs)
site = [a for a in assets if a['category'] in ('environment', 'features')]
print(json.dumps({'image_files': len(assets), 'on_disk_images': len(on_disk), 'species_folders': n_info, 'photos': sum(1 for a in assets if a['kind'] == 'photo' and a['category'] in ('wildlife', 'vegetation')), 'cutouts': sum(1 for a in assets if a['kind'] == 'cutout'),
    'site_photos': len(site), 'more_links': more, 'licences': collections.Counter(a['license'] for a in assets), 'pack_MB': round(tot / 1e6, 2), 'problems': len(bad)}, indent=1))
for b in bad[:60]: print('PROBLEM', b)
