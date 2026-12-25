# Copies chosen cutouts from /home/claude/mp-stars/out into the place folder and lists them in extra.json for make_place.py
import json, shutil, subprocess, os
stars = {m['id']: m for m in json.load(open('/home/claude/mp-stars/out/manifest.json'))}
# id: longest dimension in metres as that cutout shows the animal
PICK = {'llama-1': 1.9, 'llama-2': 1.9, 'llama-3': 1.9, 'llama-4': 1.9, 'llama-6': 1.8, 'llama-7': 1.9, 'llama-9': 1.2,
        'mountain-viscacha-2': .40, 'mountain-viscacha-3': .55, 'mountain-viscacha-4': .42,
        'rufous-collared-sparrow-2': .15, 'rufous-collared-sparrow-3': .15, 'rufous-collared-sparrow-4': .14,
        'blue-and-white-swallow-1': .20, 'blue-and-white-swallow-2': .23, 'blue-and-white-swallow-4': .20, 'blue-and-white-swallow-3': .12,
        'american-kestrel-1': .27, 'american-kestrel-3': .27, 'american-kestrel-2': .55, 'sunburst-satyr-1': .045}
# pack cutouts these replace (the pack's own small or wrong-pose ones); the first new cutout of the kind carries the instruction
REPLACE = {'llama': 'llama', 'rufous-collared-sparrow': 'rufous-collared-sparrow', 'blue-and-white-swallow': 'blue-and-white-swallow'}
cache = json.load(open('ext_cache.json')) if os.path.exists('ext_cache.json') else {}
def ext_of(pid):
    pid = str(pid)
    if pid not in cache:
        cache[pid] = 'jpg'
        for e in ('jpg', 'jpeg', 'png'):
            r = subprocess.run(['curl', '-s', '-o', '/dev/null', '-m', '20', '-w', '%{http_code}', '-I', f'https://inaturalist-open-data.s3.amazonaws.com/photos/{pid}/medium.{e}'], capture_output=True, text=True)
            if r.stdout.strip() == '200': cache[pid] = e; break
    return cache[pid]
extra = [x for x in json.load(open('extra.json')) if x['id'] == 'mountain-viscacha']   # the first hand-made viscacha stays
done = set()
for cid, ln in PICK.items():
    m = stars.get(cid)
    if not m: print('not ready:', cid); continue
    shutil.copy('/home/claude/mp-stars/out/' + m['file'], '/home/claude/globe/assets/places/machu-picchu/cutouts/' + m['file'])
    e = ext_of(m['photo_id']); km = m.get('km_from_citadel')
    x = {'id': m['id'], 'slug': m['slug'], 'file': m['file'], 'faces': m['faces'], 'pose': m['pose'], 'len': ln,
         'meta': {'license': m['license'], 'attribution': m['attribution'], 'source_url': m['obs'], 'original_url': f"https://inaturalist-open-data.s3.amazonaws.com/photos/{m['photo_id']}/original.{e}",
                  'taken_at': {'km_from_citadel': km, 'place': m.get('place')}}}
    if m['slug'] in REPLACE and m['slug'] not in done: x['replace'] = REPLACE[m['slug']]
    done.add(m['slug']); extra.append(x)
json.dump(extra, open('extra.json', 'w'), indent=1); json.dump(cache, open('ext_cache.json', 'w'))
print(len(extra), 'extra cutouts')
