"""Site photos (Wikimedia Commons): which downloaded files are kept, where they go, and what each one shows (written after looking at each).
KEEP: download index -> (pack folder, location slug or None, topic, what the photo shows, optional species slug)"""
import json, os, re, math
from PIL import Image
Image.MAX_IMAGE_PIXELS = None

KEEP = {}
COMMONS_CUTS = []      # (download index, species slug, pose, faces, note)
PHOTO_NOTES = {}       # pack file -> note
CUT_NOTES = {}         # 'slug/pose' -> note
BAD_PHOTOS = set()     # (slug, candidate index): photos that do not show the species; left out of the further-photos list
LOCATION_OF = {}       # pack folder -> location slug in references/research/place.json (filled when place.json is in)
exec(open(os.path.join(os.path.dirname(__file__), 'site_keep.py')).read())

OKLIC = re.compile(r'^(CC0|CC BY(-SA)?( \d(\.\d)?)?( [a-z]{2,3})?$|CC BY(-SA)? \d\.\d|Public domain|PD)', re.I)
SP = {'chinstrap-penguin': ('Chinstrap Penguin', 'Pygoscelis antarcticus', 54549), 'gentoo-penguin': ('Gentoo Penguin', 'Pygoscelis papua', 3808), 'antarctic-fur-seal': ('Antarctic Fur Seal', 'Arctocephalus gazella', 41751),
      'snowy-sheathbill': ('Snowy Sheathbill', 'Chionis albus', 72660), 'south-polar-skua': ('South Polar Skua', 'Stercorarius maccormicki', 144296), 'brown-skua': ('Brown Skua', 'Stercorarius antarcticus', 339921),
      'weddell-seal': ('Weddell Seal', 'Leptonychotes weddellii', 41731), 'mastodia-tessellata': ('Mastodia tessellata', 'Mastodia tessellata', 403746), 'kelp-gull': ('Kelp Gull', 'Larus dominicanus', 4388)}
def clean(s):
    s = s or ''
    while True:
        t = re.sub(r'\.mw-parser-output[^{}]*\{[^{}]*\}', '', s)
        if t == s: break
        s = t
    return re.sub(r'\s+', ' ', s).strip()
def pick_licence(m):
    pairs = list(zip(m.get('licenses') or [], (m.get('license_links') or []) + [None] * 9))
    good = [p for p in pairs if OKLIC.match(p[0]) and not re.search(r'\b(NC|ND)\b', p[0])]
    good.sort(key=lambda p: 0 if p[0].upper().startswith('CC') else 1)      # dual-licensed: record the Creative Commons licence
    return good[0] if good else (None, None)
def km(la, lo, LA=-62.594, LO=-59.9):
    p1, p2 = math.radians(LA), math.radians(la); dl = math.radians(lo - LO)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(6371.0 * 2 * math.asin(math.sqrt(a)), 1)

def build(PACK, W):
    D = json.load(open(W + 'work/data/commons_dl.json')); M = json.load(open(W + 'work/data/commons_meta.json'))
    FC = json.load(open(W + 'work/data/final_cuts.json'))
    byidx = {int(v['raw'].split('/')[-1][:3]): (t, v) for t, v in D.items() if v.get('ok')}
    assets = []; cuts = []; counter = {}; skipped = []; file_of = {}
    for n in sorted(KEEP, key=lambda k: (KEEP[k][0], k)):
        folder, loc, topic, shows = KEEP[n][:4]; sp = KEEP[n][4] if len(KEEP[n]) > 4 else None
        if n not in byidx: skipped.append((n, 'not downloaded')); continue
        t, v = byidx[n]; m = M.get(t)
        if not m: skipped.append((n, 'no file page')); continue
        lic, licurl = pick_licence(m)
        if not lic: skipped.append((n, 'licence not in policy: ' + ', '.join(m.get('licenses') or ['none']))); continue
        base = folder.split('/')[-1]; counter[folder] = counter.get(folder, 0) + 1; fn = f'{folder}/{base}-{counter[folder]:02d}.jpg'
        os.makedirs(PACK + folder, exist_ok=True)
        im = Image.open(W + 'work/' + v['raw']).convert('RGB'); im.thumbnail((1400, 1400), Image.LANCZOS); im.save(PACK + fn, quality=80, optimize=True, progressive=True)
        au = clean(m.get('author')) or 'unknown'; au = au[:140]
        desc = clean(m.get('commons_description') or ''); desc = re.sub(r'^(English|Español|Deutsch|Français|Български|Nederlands|Português)\s*:\s*', '', desc)
        geo = m.get('geo'); lat = lng = None
        if geo and len(geo) == 2:
            try: lat, lng = float(geo[0]), float(geo[1])
            except Exception: pass
        cat = folder.split('/')[0]
        a = {'file': fn, 'category': cat, 'group': folder.split('/')[1], 'kind': 'photo', 'subject': topic,
             'species': ({'common_name': SP[sp][0], 'scientific_name': SP[sp][1], 'inat_taxon_id': SP[sp][2]} if sp else None), 'location': loc or LOCATION_OF.get(folder),
             'taken_near_site': True, 'taken_scope': 'near',
             'taken_at': {'place': 'Half Moon Island, South Shetland Islands' if not KEEP[n][5:] else KEEP[n][5], 'lat': lat, 'lng': lng, 'km_from_site': km(lat, lng) if lat is not None else None, 'date': m.get('date')},
             'description': (shows.rstrip('.') + '.' + (f' Commons description: "{desc[:220]}"' if desc else '')).strip(), 'commons_title': t,
             'source': 'Wikimedia Commons', 'source_url': m['source_page'], 'original_url': m['url_original'], 'license': lic, 'license_url': licurl,
             'attribution': f"{clean(m.get('attribution_requested')) or au} / Wikimedia Commons / {lic}", 'author': au, 'width': im.width, 'height': im.height,
             'modifications': f"Resized from a {v['dl_w']} px Wikimedia thumbnail of the original ({v['orig_w']} x {v['orig_h']} px) to at most 1400 px and recompressed.", 'derived_from': None}
        if len(m.get('licenses') or []) > 1: a['license_note'] = 'File page lists: ' + ', '.join(dict.fromkeys(m['licenses']))
        if m.get('source_link'): a['original_source'] = m['source_link']
        assets.append(a); file_of[n] = a
    for n, slug, pose, faces, note in COMMONS_CUTS:
        f = FC.get(f'{slug}/{pose}'); src = file_of.get(n)
        if not f or f.get('fail') or not src: skipped.append((n, f'commons cutout {slug}/{pose} not made')); continue
        folder = {'chinstrap-penguin': 'wildlife/birds', 'gentoo-penguin': 'wildlife/birds', 'antarctic-fur-seal': 'wildlife/mammals', 'snowy-sheathbill': 'wildlife/birds', 'south-polar-skua': 'wildlife/birds'}[slug]
        im = Image.open(f'{W}work/final/{slug}-cutout-{pose}.png'); fn = f'{folder}/{slug}/{slug}-cutout-{pose}.webp'; im.save(PACK + fn, quality=86, method=6)
        c = {'_slug': slug, 'file': fn, 'category': 'wildlife', 'group': folder.split('/')[1], 'kind': 'cutout', 'pose': pose, 'faces': faces, 'subject': None, 'species': None, 'location': src['location'],
             'taken_near_site': True, 'taken_scope': 'near', 'taken_at': src['taken_at'],
             'description': f"{SP[slug][0]}, {pose.replace('-', ' ')}, facing {faces}, background removed (transparent) for placing in a scene. Cut from a photo taken on Half Moon Island. Automatic cutout chosen by eye: check the edges at full size before use.",
             'source': 'Wikimedia Commons', 'source_url': src['source_url'], 'original_url': src['original_url'], 'license': src['license'], 'license_url': src['license_url'], 'attribution': src['attribution'], 'author': src['author'],
             'width': im.width, 'height': im.height, 'modifications': 'Background removed automatically (rembg, isnet-general-use), cropped to the animal, resized to at most 640 px.', 'derived_from': src['file']}
        if note: c['note'] = note
        cuts.append(c)
    json.dump({'skipped': skipped, 'kept': len(assets)}, open(W + 'work/data/site_build.json', 'w'), indent=1)
    print('site photos', len(assets), 'commons cutouts', len(cuts), 'skipped', skipped)
    return assets, cuts
