"""Turn downloaded Commons photos that show a species at Zealandia into photo and cutout candidates for that species
(added to harvest.json and downloads.json with ids 'wm_<hash>')."""
import sys, re, hashlib, shutil
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
COM = load('commons.json', {}); H = load('harvest.json'); D = load('downloads.json'); n = 0
def clean(s):
    s = s or ''
    while True:
        t = re.sub(r'\.mw-parser-output[^{}]*\{[^{}]*\}', '', s)
        if t == s: break
        s = t
    return re.sub(r'\s+', ' ', s).strip()[:120] or 'unknown'
for t, r in COM.items():
    slug = r.get('species_slug')
    if not slug or not r.get('img') or not os.path.exists(WORK + r['img']): continue
    pid = 'wm_' + hashlib.md5(t.encode()).hexdigest()[:10]
    if any(c['photo_id'] == pid for c in H[slug]['cands']): continue
    lic = None
    for i, l in enumerate(r.get('licenses_all') or []):
        u = l.upper()
        if ('NC' in u) or ('ND' in u): continue
        if u.startswith('CC0') or 'PUBLIC DOMAIN' in u or u.startswith('CC BY'):
            link = (r.get('license_links_all') or [])[i] if i < len(r.get('license_links_all') or []) else None
            cand = (0 if not u.startswith('CC BY') else 1 if not u.startswith('CC BY-SA') else 2, l, link)
            if lic is None or cand[0] < lic[0]: lic = cand
    if not lic: print('not in policy', t, r.get('licenses_all')); continue
    au = clean(r.get('author')); fn = f'large/{slug}/{pid}.jpg'; os.makedirs(WORK + f'large/{slug}', exist_ok=True); shutil.copy(WORK + r['img'], WORK + fn)
    cc = r.get('camera_coords') or {}
    d = round(km(cc['lat'], cc['lng']), 2) if cc.get('lat') is not None else None
    H[slug]['cands'].append({'scope': 'commons', 'source': 'Wikimedia Commons', 'obs': r['source_page'], 'obs_id': None, 'photo_rank': 0, 'observed_on': r.get('date'),
        'place': 'Zealandia, Wellington (Wikimedia Commons category for the sanctuary)', 'obscured': False, 'lat': cc.get('lat'), 'lng': cc.get('lng'), 'km_from_site': d, 'near_site': True,
        'faves': None, 'observer': au, 'observer_name': au, 'license': 'commons', 'license_name': lic[1], 'license_url': lic[2] or 'https://creativecommons.org/publicdomain/zero/1.0/',
        'attribution': au + ' / Wikimedia Commons / ' + lic[1], 'photo_id': pid, 'url_square': None, 'url_original': r['url_original'], 'ow': r.get('original_w'), 'oh': r.get('original_h'),
        'commons_title': t, 'commons_description': r.get('commons_description')})
    D.setdefault(slug, []).append({'photo_id': pid, 'file': fn, 'url_downloaded': r.get('url_downloaded'), 'pass': 3})
    n += 1; print('added', slug, pid, t[:60], lic[1])
save('harvest.json', H); save('downloads.json', D)
L = load('cut_limits.json', {})
for t, r in COM.items():
    if r.get('species_slug'): L[r['species_slug']] = 999
save('cut_limits.json', L)
print(n, 'added')
