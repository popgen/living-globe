"""Shared paths, species list and helpers for the Zealandia pack."""
import json, math, os, re, sys
sys.path.insert(0, '/home/claude/packkit')
SITE = '/home/claude/packs/zealandia/'
WORK = SITE + 'work/'
DATA = WORK + 'data/'
PACK = SITE + 'pack/'
CFG = json.load(open(SITE + 'config.json'))
LA, LO = CFG['lat'], CFG['lng']
NEAR_KM, REGION_KM = CFG['near_km'], CFG['region_km']
LIC_Q = 'cc0,cc-by,cc-by-sa'
LIC = {'cc0': ('CC0 1.0', 'https://creativecommons.org/publicdomain/zero/1.0/'),
       'cc-by': ('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/'),
       'cc-by-sa': ('CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/')}

# species.json slugs were made by stripping non-ASCII letters, which broke six Maori names.
SLUG_FIX = {'t': 'tui', 'm-hoe': 'mahoe', 'karam': 'karamu', 'n-kau-palm': 'nikau-palm',
            'banded-k-kopu': 'banded-kokopu', 'wellington-tree-w-t': 'wellington-tree-weta'}
# Signature animals named in the site notes that the automatic top-N list missed.
EXTRA = [
    {'group': 'birds', 'folder': 'wildlife/birds', 'slug': 'takahe', 'common': 'Takahē', 'sci': 'Porphyrio hochstetteri', 'taxon_id': 424597, 'local_records': None, 'added_as_signature_species': True},
    {'group': 'birds', 'folder': 'wildlife/birds', 'slug': 'karearea', 'common': 'Kārearea (New Zealand Falcon)', 'sci': 'Falco novaeseelandiae', 'taxon_id': 4690, 'local_records': None, 'added_as_signature_species': True},
    {'group': 'reptiles-amphibians', 'folder': 'wildlife/reptiles-amphibians', 'slug': 'wellington-green-gecko', 'common': 'Wellington Green Gecko', 'sci': 'Naultinus punctatus', 'taxon_id': 121130, 'local_records': None, 'added_as_signature_species': True},
    {'group': 'invertebrates', 'folder': 'wildlife/invertebrates', 'slug': 'cook-strait-giant-weta', 'common': 'Cook Strait Giant Wētā', 'sci': 'Deinacrida rugosa', 'taxon_id': 85235, 'local_records': None, 'added_as_signature_species': True},
]


def species():
    out = []
    for s in json.load(open(SITE + 'species.json')):
        s = dict(s)
        s['species_json_slug'] = s['slug']
        s['slug'] = SLUG_FIX.get(s['slug'], s['slug'])
        out.append(s)
    for e in EXTRA:
        e = dict(e); e['species_json_slug'] = None
        # insert after the last species of the same group
        idx = max(i for i, s in enumerate(out) if s['group'] == e['group']) + 1
        out.insert(idx, e)
    return out


def is_animal(s):
    return s['folder'].startswith('wildlife')


def km(la, lo):
    return math.hypot((lo - LO) * 111.32 * math.cos(math.radians(LA)), (la - LA) * 110.57)


def load(name, default=None):
    p = DATA + name
    if os.path.exists(p):
        return json.load(open(p))
    return default


def save(name, obj):
    p = DATA + name
    tmp = p + '.tmp'
    json.dump(obj, open(tmp, 'w'), indent=1, ensure_ascii=False)
    os.replace(tmp, p)
