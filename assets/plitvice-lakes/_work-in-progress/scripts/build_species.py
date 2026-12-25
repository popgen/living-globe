"""Build the species part of the pack from harvest.json, cut.json and the hand-made picks.json.
Writes reference photos (<=800 px, q78), cutouts (<=640 px webp) and work/data/species_assets.json. Idempotent: clears each species folder first."""
import sys, json, os, io, shutil
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import inat_photo
from PIL import Image, ImageFilter
SITE = '/home/claude/packs/plitvice-lakes/'; W = SITE + 'work/'; PACK = SITE + 'pack/'
cfg = json.load(open(SITE + 'config.json')); S = json.load(open(SITE + 'species.json'))
h = json.load(open(W + 'data/harvest.json')); cut = json.load(open(W + 'data/cut.json')) if os.path.exists(W + 'data/cut.json') else {}
picks = json.load(open(W + 'data/picks.json'))
LIC = {'cc0': ('CC0 1.0', 'https://creativecommons.org/publicdomain/zero/1.0/'), 'cc-by': ('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/'), 'cc-by-sa': ('CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/')}
NEAR = cfg['near_km']; REG = cfg['region_km']
PRM = json.load(open(W + 'data/params.json')) if os.path.exists(W + 'data/params.json') else {}
REF_MAX = PRM.get('ref_max', 800); REF_Q = PRM.get('ref_q', 78); REF_Q_PLANT = PRM.get('ref_q_plant', REF_Q); CUT_Q = PRM.get('cut_q', 86)
os.makedirs(W + 'orig', exist_ok=True)
SCOPE_TXT = {'near': f'within {NEAR} km of the site', 'region': f'within {REG} km of the site', 'world': 'elsewhere in the species range'}
out = {'assets': [], 'species': []}

def taken_at(r):
    return {'place': r.get('place'), 'lat': r.get('lat'), 'lng': r.get('lng'), 'km_from_site': r.get('km_from_site'), 'date': r.get('observed_on'), 'coordinates_obscured': r.get('coords_obscured', False)}

def where_txt(r):
    t = 'Photographed ' + (f"on {r['observed_on']} " if r.get('observed_on') else '') + (f"at {r['place']}" if r.get('place') else 'at an unstated place')
    if r.get('km_from_site') is not None: t += f", about {r['km_from_site']} km from the centre of the site"
    t += '.'
    if r['scope'] != 'near': t += ' Not taken at Plitvice Lakes: ' + ('from the wider region (within %d km).' % REG if r['scope'] == 'region' else 'from elsewhere in the species range.')
    return t

def hires_cutout(slug, r, rec):
    """Return an RGBA cutout. If the cutout from the 1024 px photo is small and a larger original exists, apply the same mask to the original for more detail."""
    c = Image.open(W + rec['png']).convert('RGBA')
    ow, oh = r.get('ow') or 0, r.get('oh') or 0
    if max(c.size) >= 560 or not ow or 'box' not in rec or max(ow, oh) < 1.25 * max(rec['src_w'], rec['src_h']): return c, False
    fn = W + f"orig/{r['photo_id']}.jpg"
    try:
        if not os.path.exists(fn): open(fn, 'wb').write(inat_photo(r['url_original']))
        o = Image.open(fn).convert('RGB')
    except Exception as e:
        print('  original failed', slug, r['photo_id'], repr(e)[:60]); return c, False
    sx = o.width / rec['src_w']; sy = o.height / rec['src_h']
    if abs(sx - sy) / sx > 0.02: return c, False      # different aspect: do not trust
    x0, y0, x1, y1 = rec['box']; box = (int(round(x0 * sx)), int(round(y0 * sy)), int(round(x1 * sx)), int(round(y1 * sy)))
    rgb = o.crop(box); a = c.getchannel('A').resize(rgb.size, Image.LANCZOS)
    rgb.putalpha(a); return rgb, True

def drop_fragments(im, frac=0.02):
    """Vertebrates only: remove small detached specks (twig ends, stray background) left beside the animal, then re-crop."""
    import numpy as np
    from scipy import ndimage
    arr = np.array(im); a = arr[:, :, 3] > 40
    lab, n = ndimage.label(a)
    if n <= 1: return im
    sizes = ndimage.sum(a, lab, range(1, n + 1)); big = sizes.max()
    keep = np.isin(lab, [i + 1 for i, z in enumerate(sizes) if z >= frac * big])
    arr[:, :, 3] = np.where(keep, arr[:, :, 3], 0)
    ys, xs = np.where(keep)
    return Image.fromarray(arr).crop((max(0, xs.min() - 2), max(0, ys.min() - 2), min(arr.shape[1], xs.max() + 3), min(arr.shape[0], ys.max() + 3)))

for sp in S:
    slug = sp['slug']; folder = sp['folder']; v = h.get(slug); pk = picks.get(slug, {})
    d = PACK + f'{folder}/{slug}'
    if os.path.isdir(d): shutil.rmtree(d)
    os.makedirs(d, exist_ok=True)
    cat = folder.split('/')[0]; grp = folder.split('/')[1]
    species = {'common_name': sp['common'], 'scientific_name': sp['sci'], 'inat_taxon_id': sp['taxon_id']}
    photos = []; cutouts = []
    if v:
        cands = v['candidates']
        cut_ns = [c['n'] for c in pk.get('cutouts', [])]
        ref_ns = list(dict.fromkeys(cut_ns + pk.get('refs', [])))[:4]
        file_of = {}
        for i, n in enumerate(ref_ns, 1):
            r = cands[n - 1]; im = Image.open(W + r['large_file']).convert('RGB'); im.thumbnail((REF_MAX, REF_MAX), Image.LANCZOS)
            fn = f'{folder}/{slug}/{slug}-{i}.jpg'; im.save(PACK + fn, quality=(REF_Q if cat == 'wildlife' else REF_Q_PLANT), optimize=True, progressive=True); file_of[n] = fn
            ln, lu = LIC[r['license']]
            a = {'file': fn, 'category': cat, 'group': grp, 'kind': 'photo', 'pose': None, 'faces': None, 'subject': sp['common'], 'species': species, 'location': None,
                 'taken_near_site': r['scope'] == 'near', 'taken_at': taken_at(r), 'description': f"{sp['common']} ({sp['sci']}). " + where_txt(r),
                 'source': 'iNaturalist', 'source_url': r['obs'], 'original_url': r['url_original'], 'license': ln, 'license_url': lu, 'attribution': r['attribution'], 'author': r['observer'],
                 'width': im.width, 'height': im.height, 'modifications': 'Resized and recompressed from the iNaturalist large size.', 'derived_from': None}
            if pk.get('photo_notes', {}).get(str(n)): a['note'] = pk['photo_notes'][str(n)]
            out['assets'].append(a); photos.append(a)
        used = set()
        for c in pk.get('cutouts', []):
            r = cands[c['n'] - 1]; rec = cut[slug][str(r['photo_id'])]
            im, hi = hires_cutout(slug, r, rec)
            if sp['group'] not in ('invertebrates', 'marine-and-other') and not c.get('keep_fragments'): im = drop_fragments(im)
            if c.get('flip'): im = im.transpose(Image.FLIP_LEFT_RIGHT)
            im.thumbnail((640, 640), Image.LANCZOS)
            pose = c['pose']; k = 2
            while pose in used: pose = f"{c['pose']}-{k}"; k += 1
            used.add(pose)
            fn = f'{folder}/{slug}/{slug}-cutout-{pose}.webp'; im.save(PACK + fn, quality=CUT_Q, method=6)
            src = [a for a in photos if a['file'] == file_of[c['n']]][0]
            a = {'file': fn, 'category': cat, 'group': grp, 'kind': 'cutout', 'pose': c['pose'], 'faces': c['faces'], 'subject': sp['common'], 'species': species, 'location': None,
                 'taken_near_site': src['taken_near_site'], 'taken_at': src['taken_at'],
                 'description': f"{sp['common']} ({sp['sci']}), {c['pose']}, facing {c['faces']}, with the background removed (transparent). Automatic cutout chosen by eye from a contact sheet: inspect the edges before use." + (' ' + c['note'] if c.get('note') else ''),
                 'source': 'iNaturalist', 'source_url': src['source_url'], 'original_url': src['original_url'], 'license': src['license'], 'license_url': src['license_url'], 'attribution': src['attribution'], 'author': src['author'],
                 'width': im.width, 'height': im.height,
                 'modifications': 'Background removed automatically (rembg, isnet-general-use), cropped to the animal, resized.' + (' Mask applied to the full-resolution original for detail.' if hi else '') + (' Mirrored left to right.' if c.get('flip') else ''),
                 'derived_from': src['file']}
            if c.get('note'): a['note'] = c['note']
            out['assets'].append(a); cutouts.append(a)
        # further photos by link only: nearest first
        usedp = {cands[n - 1]['photo_id'] for n in ref_ns}
        pool = [r for r in cands if r['photo_id'] not in usedp] + v['rest']
        order = {'near': 0, 'region': 1, 'world': 2}
        pool.sort(key=lambda r: (order[r['scope']], r['km_from_site'] if r.get('km_from_site') is not None else 1e9))
        more = [{'scope': r['scope'], 'obs': r['obs'], 'observed_on': r.get('observed_on'), 'place': r.get('place'), 'km_from_site': r.get('km_from_site'), 'observer': r['observer'],
                 'license': LIC[r['license']][0], 'license_url': LIC[r['license']][1], 'attribution': r['attribution'], 'photo_id': r['photo_id'], 'url_original': r['url_original']} for r in pool[:40]]
    else:
        more = []
    out['species'].append({'slug': slug, 'folder': folder, 'group': sp['group'], 'common': sp['common'], 'sci': sp['sci'], 'taxon_id': sp['taxon_id'], 'local_records': sp.get('local_records'),
                           'open_licence_obs': (v or {}).get('open_licence_obs'), 'photos': [a['file'] for a in photos], 'cutouts': [a['file'] for a in cutouts], 'more': more, 'pick_notes': pk.get('notes')})
    print(slug, len(photos), 'photos', len(cutouts), 'cutouts', len(more), 'more', flush=True)
json.dump(out, open(W + 'data/species_assets.json', 'w'), indent=1, ensure_ascii=False)
print('DONE', len(out['assets']), 'assets')
