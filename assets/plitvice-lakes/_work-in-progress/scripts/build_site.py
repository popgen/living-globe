"""Copy the kept Commons site photos into the pack under features/ and environment/ and write work/data/site_assets.json.
Choices (keep/drop, folder, location slug, subject) are in scripts/site_picks.py (hand-made after viewing the contact sheets)."""
import json, os, re, shutil, importlib.util
from PIL import Image
SITE = '/home/claude/packs/plitvice-lakes/'; W = SITE + 'work/'; PACK = SITE + 'pack/'
spec = importlib.util.spec_from_file_location('sp', W + 'scripts/site_picks.py'); sp = importlib.util.module_from_spec(spec); spec.loader.exec_module(sp)
PRM = json.load(open(W + 'data/params.json')) if os.path.exists(W + 'data/params.json') else {}
SITE_MAX = PRM.get('site_max', 1400); SITE_Q = PRM.get('site_q', 78)
dl = json.load(open(W + 'commons/dl.json')); sel = json.load(open(W + 'commons/select.json'))
for top in ['features', 'environment']:
    if os.path.isdir(PACK + top): shutil.rmtree(PACK + top)
assets = []; skipped = []; dropped = []; counter = {}
LANG = re.compile(r'^(English|Deutsch|Hrvatski|Français|Español|Italiano|Polski|Čeština|Nederlands|Русский|Українська|Magyar|Српски / srpski|Slovenščina|Português)\s*:\s*')
for s in sel:
    t = s['title']; r = dl.get(t)
    if not r: skipped.append({'title': t, 'reason': 'not reached before assembly'}); continue
    if not r.get('ok') or not r.get('license'):
        skipped.append({'title': t, 'reason': r.get('err') or 'download failed'}); continue
    pk = sp.PICK.get(t, {})
    if pk.get('drop'): dropped.append({'title': t, 'reason': pk['drop']}); continue
    if t not in sp.PICK: dropped.append({'title': t, 'reason': 'not viewed'}); continue
    topic = pk.get('topic') or r['topic']
    cat, folder, loc, subject = sp.TOPICS[topic]
    loc = pk.get('location', loc); subject = pk.get('subject', subject)
    base = folder.split('/')[-1]; counter[folder] = counter.get(folder, 0) + 1
    fn = f'{folder}/{base}-{counter[folder]:02d}.jpg'
    os.makedirs(PACK + folder, exist_ok=True)
    im = Image.open(W + 'commons/' + r['img']).convert('RGB')
    if pk.get('trim_border'): im = im.crop((pk['trim_border'], pk['trim_border'], im.width - pk['trim_border'], im.height - pk['trim_border']))
    im.thumbnail((SITE_MAX, SITE_MAX), Image.LANCZOS); im.save(PACK + fn, quality=SITE_Q, optimize=True, progressive=True)
    desc = LANG.sub('', (r.get('commons_description') or '').strip())
    desc = re.sub(r'\s+', ' ', desc)
    lic = r['license'].strip(); au = (r.get('author') or 'unknown').strip() or 'unknown'
    credit = r.get('attribution_requested') or au
    a = {'file': fn, 'category': cat, 'group': base, 'kind': 'photo', 'pose': None, 'faces': None, 'subject': subject, 'species': None, 'location': loc,
         'taken_near_site': None, 'taken_at': None,
         'description': (pk.get('caption') or subject) + '. ' + (('Commons description: ' + desc[:300]) if desc else ('Commons title: ' + re.sub(r'\.(jpe?g|JPG|JPEG)$', '', t))),
         'commons_title': t, 'source': 'Wikimedia Commons', 'source_url': r['source_page'], 'original_url': r['url_original'],
         'license': lic, 'license_url': r.get('license_url') or '', 'attribution': f'{credit} / Wikimedia Commons / {lic}', 'author': au, 'date': r.get('date'),
         'width': im.width, 'height': im.height, 'license_note': r.get('license_note'),
         'modifications': f"Standard {r.get('thumb_width')} px Wikimedia thumbnail of the original ({r.get('original_w')} x {r.get('original_h')} px), resized to at most {SITE_MAX} px and recompressed." + (' White border trimmed.' if pk.get('trim_border') else ''), 'derived_from': None}
    if pk.get('note'): a['note'] = pk['note']
    assets.append(a)
json.dump({'assets': assets, 'skipped': skipped, 'dropped': dropped}, open(W + 'data/site_assets.json', 'w'), indent=1, ensure_ascii=False)
tot = sum(os.path.getsize(PACK + a['file']) for a in assets)
print(len(assets), 'site photos', round(tot / 1e6, 1), 'MB; skipped', len(skipped), 'dropped', len(dropped))
for k, v in sorted(counter.items()): print(' ', k, v)
for x in skipped: print('  SKIPPED', x)
