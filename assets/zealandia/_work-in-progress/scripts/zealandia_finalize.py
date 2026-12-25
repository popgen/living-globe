"""Write manifest.json, manifest.csv, CREDITS.md and references/ from assembled.json and the research files. Prints the counts used in README.md."""
import sys, os, csv, shutil, re, collections
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *

R = SITE + 'research/'
A = load('assembled.json'); assets = A['assets']; rows = A['rows']
TODAY = '2026-12-24'
os.makedirs(PACK + 'references/research', exist_ok=True)
RF = ['birds', 'animals_vertebrates', 'animals_invertebrates', 'plants', 'place', 'atmosphere']
res = {}; missing = []
for f in RF:
    p = R + f + '.json'
    if os.path.exists(p):
        try:
            res[f] = json.load(open(p)); shutil.copy(p, PACK + 'references/research/' + f + '.json')
        except Exception as e:
            missing.append(f + ' (unreadable)')
    else: missing.append(f)
SUPP = load('lead_supplement.json', [])
if SUPP:
    json.dump(SUPP, open(PACK + 'references/research/lead_supplement.json', 'w'), indent=1, ensure_ascii=False); res['lead_supplement'] = SUPP
for b in ('RESEARCH-BRIEF.md', 'PLACE-BRIEF.md'):
    shutil.copy('/home/claude/packkit/' + b, PACK + 'references/research/' + b)


def md(s):
    return (str(s) if s is not None else '').replace('|', '/').replace('\n', ' ').strip()


def size_line(sz):
    if not isinstance(sz, dict): return ''
    parts = []
    for k, l in [('length_cm', 'length'), ('height_cm', 'height'), ('wingspan_cm', 'wingspan'), ('weight', 'weight')]:
        v = sz.get(k)
        if v not in (None, '', []): parts.append(f"{l} {v}" + (' cm' if k.endswith('_cm') and not re.search('[a-zA-Z]', str(v)) else ''))
    return '; '.join(parts)


# ---------- manifest
by_cat = collections.Counter(a['category'] for a in assets); by_kind = collections.Counter(a['kind'] for a in assets); by_lic = collections.Counter(a['license'] for a in assets)
sp_photos = [a for a in assets if a['kind'] == 'photo' and a['species']]; cutouts = [a for a in assets if a['kind'] == 'cutout']; site = [a for a in assets if not a['species']]
manifest = {'pack': 'zealandia', 'title': 'Zealandia Te Māra a Tāne research and asset pack for Living globe', 'generated': TODAY, 'root': 'assets/zealandia',
            'site': {'name': CFG['name'], 'region': CFG['region'], 'lat': LA, 'lng': LO, 'near_km': NEAR_KM, 'region_km': REGION_KM},
            'licence_policy': 'Only CC0, public-domain, CC BY and CC BY-SA material is included. Non-commercial (NC) and no-derivatives (ND) licences were excluded. Every asset keeps its own licence and attribution below; CC BY-SA assets and anything derived from them must stay under CC BY-SA.',
            'counts': {'assets': len(assets), 'by_category': dict(by_cat), 'by_kind': dict(by_kind), 'by_license': dict(by_lic), 'species_folders': len(rows),
                       'species_photos': len(sp_photos), 'cutouts': len(cutouts), 'site_photos': len(site), 'species_with_cutouts': sum(1 for r in rows if r['cutouts']),
                       'introduced_species': sum(1 for r in rows if r['origin']['introduced'])},
            'slug_changes': {r['species_json_slug']: r['slug'] for r in rows if r['species_json_slug'] and r['species_json_slug'] != r['slug']},
            'species_added_by_lead': [r['slug'] for r in rows if r['added']],
            'fields': {'file': 'path relative to assets/zealandia', 'category': 'wildlife | vegetation | environment | features', 'group': 'sub-folder: species group, or the place or topic of a site photo',
                       'kind': 'photo | cutout (background removed, transparent WebP)', 'pose': 'cutouts only: what the animal is doing (standing, perched, flying, swimming, ...)',
                       'faces': 'cutouts only: which way the animal faces in the image (left | right | front | back | top)', 'subject': 'what the image shows',
                       'species': 'common name, scientific name and iNaturalist taxon id, or null for site photos', 'introduced': 'true if the species is introduced to New Zealand',
                       'location': 'site photos: a location slug from references/research/place.json, or null',
                       'taken_near_site': 'species images: true if photographed within 3 km of the centre of the sanctuary, false if further away, null if iNaturalist hides the position',
                       'taken_at': 'place, coordinates, distance from the site centre, date', 'source_url': 'iNaturalist observation or Wikimedia Commons file page', 'original_url': 'full-resolution original',
                       'attribution': 'credit line to show wherever the asset is used', 'derived_from': 'cutouts: the photo in this pack it was cut from'},
            'assets': assets}
json.dump(manifest, open(PACK + 'manifest.json', 'w'), indent=1, ensure_ascii=False)
COLS = ['file', 'category', 'group', 'kind', 'pose', 'faces', 'subject', 'common_name', 'scientific_name', 'inat_taxon_id', 'introduced', 'location', 'taken_near_site', 'taken_place', 'taken_lat', 'taken_lng', 'km_from_site', 'taken_date',
        'description', 'source', 'source_url', 'original_url', 'license', 'license_url', 'attribution', 'author', 'width', 'height', 'modifications', 'derived_from', 'note']
with open(PACK + 'manifest.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(COLS)
    for a in assets:
        sp = a.get('species') or {}; ta = a.get('taken_at') or {}
        w.writerow([a['file'], a['category'], a['group'], a['kind'], a.get('pose') or '', a.get('faces') or '', a['subject'], sp.get('common_name', ''), sp.get('scientific_name', ''), sp.get('inat_taxon_id', ''),
                    '' if a.get('introduced') is None else a['introduced'], a.get('location') or '', '' if a.get('taken_near_site') is None else a['taken_near_site'], ta.get('place') or '', ta.get('lat') or '', ta.get('lng') or '',
                    '' if ta.get('km_from_site') is None else ta['km_from_site'], ta.get('date') or '', a['description'], a['source'], a['source_url'], a['original_url'], a['license'], a.get('license_url') or '',
                    a['attribution'], a['author'], a['width'], a['height'], a['modifications'], a.get('derived_from') or '', a.get('note') or a.get('license_note') or ''])
# ---------- credits
with open(PACK + 'CREDITS.md', 'w', encoding='utf-8') as f:
    f.write('# Credits\n\nEvery image in this pack, with its licence and credit line. Show the credit line wherever an image, or anything made from it, is used. Cutouts are derived works and carry the licence and credit of the photo they were cut from.\n\n')
    for cat in ['wildlife', 'vegetation', 'features', 'environment']:
        f.write(f'## {cat.capitalize()}\n\n| File | Subject | Licence | Credit | Source |\n|---|---|---|---|---|\n')
        for a in assets:
            if a['category'] == cat: f.write(f"| `{a['file']}` | {md(a['subject'])} | {md(a['license'])} | {md(a['attribution'])} | [source]({a['source_url']}) |\n")
        f.write('\n')
# ---------- species index
infos = {r['slug']: json.load(open(PACK + f"{r['folder']}/{r['slug']}/info.json")) for r in rows}
TITLES = [('wildlife/birds', 'Birds'), ('wildlife/mammals', 'Mammals'), ('wildlife/reptiles-amphibians', 'Reptiles and amphibians'), ('wildlife/fish', 'Fish'),
          ('wildlife/invertebrates', 'Insects and spiders'), ('wildlife/marine-and-other', 'Other invertebrates, rays and marine animals'), ('vegetation/plants', 'Plants'), ('vegetation/fungi-and-lichens', 'Fungi')]
with open(PACK + 'references/species-index.md', 'w', encoding='utf-8') as f:
    f.write('# Species index\n\nOne row per species folder. "Records" is the number of research-grade iNaturalist observations within 3 km of the centre of the sanctuary (the basis of the species list). '
            '"Photos (near)" is the number of photos in the folder and how many of them were taken within 3 km. "Origin" is native, endemic (found only in New Zealand) or **introduced**. '
            'Full facts are in each folder\'s `info.json` and in `references/research/`.\n\n')
    for cat, title in TITLES:
        rs = [r for r in rows if r['folder'] == cat]
        if not rs: continue
        f.write(f'## {title}\n\n| Species | Other names | Scientific name | Folder | Origin | Records | Photos (near) | Cutouts | Size | Where seen |\n|---|---|---|---|---|---|---|---|---|---|\n')
        for r in rs:
            e = infos[r['slug']].get('research') or {}
            names = ', '.join(dict.fromkeys(n.get('name') for n in (e.get('local_names') or []) if isinstance(n, dict) and n.get('name')))
            org = r['origin']['status']; org = f'**{org}**' if org in ('introduced', 'hybrid') else org
            cuts = ', '.join(f'{p} ({fc})' for p, fc in r['cutouts']) or 'none'
            ws = e.get('where_seen'); ws = ', '.join(ws) if isinstance(ws, list) else (ws or '')
            f.write(f"| {md(r['common'])}{' (added: signature species)' if r['added'] else ''} | {md(names)[:80]} | *{md(r['sci'])}* | `{r['folder']}/{r['slug']}` | {org} | {r['local_records'] if r['local_records'] is not None else 'n/a'} | {r['n_photos']} ({r['n_near']}) | {cuts} | {md(size_line(e.get('size')))[:110]} | {md(ws)[:160]} |\n")
        f.write('\n')
# ---------- behaviour and scale
GROUPS = [('birds', 'Birds'), ('animals_vertebrates', 'Mammals, reptiles, amphibians and fish'), ('animals_invertebrates', 'Invertebrates and marine animals'), ('plants', 'Plants and fungi'), ('lead_supplement', 'Signature species added by the pack lead')]
with open(PACK + 'references/behaviour-and-scale.md', 'w', encoding='utf-8') as f:
    f.write('# Natural behaviour, scale and sourced facts\n\nGenerated from `references/research/*.json`. Every fact there carries the URL it came from; this file is the readable summary. '
            '"Animation notes" are the researcher\'s interpretation, not sourced fact. Read `research-notes.md` for doubts and gaps before relying on any single number.\n\n')
    for key, title in GROUPS:
        if key not in res: continue
        f.write(f'# {title}\n\n')
        for e in res[key]:
            if not isinstance(e, dict): continue
            f.write(f"## {md(e.get('common_name') or e.get('slug'))}" + (f" (*{md(e['scientific_name'])}*)" if e.get('scientific_name') else '') + '\n\n')
            if e.get('local_names'):
                nm = ', '.join(f"{n.get('name')} ({n.get('language')})" for n in e['local_names'] if isinstance(n, dict) and n.get('name'))
                if nm: f.write(f"**Other names:** {md(nm)}\n\n")
            if e.get('status_at_site'): f.write(f"**At Zealandia:** {md(e['status_at_site'])}\n\n")
            ws = e.get('where_seen')
            if ws: f.write(f"**Where:** {md('; '.join(ws) if isinstance(ws, list) else ws)}\n\n")
            if e.get('habitat_zones'): f.write(f"**Place it in:** {md(', '.join(e['habitat_zones']))}\n\n")
            sl = size_line(e.get('size'))
            if sl or (isinstance(e.get('size'), dict) and e['size'].get('notes')):
                f.write(f"**Size:** {md(sl)}" + (f". {md(e['size'].get('notes'))}" if e['size'].get('notes') else '') + '\n\n')
            for k, l in [('elevation_or_depth_range', 'Elevation or depth'), ('habitat', 'Habitat'), ('appearance', 'Appearance'), ('seasonality', 'Season'), ('conservation_status', 'Conservation')]:
                if e.get(k): f.write(f"**{l}:** {md(e[k])}\n\n")
            if e.get('behaviour'):
                b = e['behaviour'] if isinstance(e['behaviour'], list) else [e['behaviour']]
                f.write('**Behaviour:**\n\n'); [f.write(f"- {md(x)}\n") for x in b]; f.write('\n')
            if e.get('animation_notes'): f.write(f"**Animation notes (interpretation):** {md(e['animation_notes'])}\n\n")
            if e.get('facts'):
                f.write('**Sourced facts:**\n\n'); [f.write(f"- {md(x.get('text'))} ([source]({x.get('source')}))\n") for x in e['facts'] if isinstance(x, dict)]; f.write('\n')
            if e.get('confidence_notes'): f.write(f"**Doubts and gaps:** {md(e['confidence_notes'])}\n\n")
# ---------- place and features
by_loc = collections.defaultdict(list)
for a in site: by_loc[a.get('location')].append(a)
if 'place' in res:
    P = [e for e in res['place'] if isinstance(e, dict)]
    with open(PACK + 'references/place-and-features.md', 'w', encoding='utf-8') as f:
        f.write('# The place and its features\n\nReadable version of `references/research/place.json`: the site overview, each place a visitor can stand or walk, and the built and natural features. '
                'Location slugs (in backticks) are the same in the research file and in the `location` field of the manifest.\n\n')
        for typ, title in [('overview', 'Overview'), ('location', 'Places'), ('feature', 'Features')]:
            ents = [e for e in P if e.get('type') == typ]
            if not ents: continue
            f.write(f'# {title}\n\n')
            for e in ents:
                s = e.get('slug'); f.write(f"## {md(e.get('name'))} (`{s}`)\n\n")
                if e.get('other_names'): f.write(f"**Other names:** {md(', '.join(e['other_names']))}\n\n")
                if e.get('parent_location'): f.write(f"**Part of:** `{e['parent_location']}`\n\n")
                c = e.get('coordinates') or {}
                if isinstance(c, dict) and c.get('lat') is not None: f.write(f"**Coordinates:** {c['lat']}, {c['lng']} ([source]({c.get('source')}))\n\n")
                if e.get('elevation_m') is not None: f.write(f"**Elevation:** {md(e['elevation_m'])} m\n\n")
                for k, l in [('description', 'What it is'), ('dimensions', 'Dimensions'), ('what_you_see_from_here', 'What you see'), ('light_and_season', 'Light and season'), ('wildlife_and_plants_here', 'Wildlife and plants here'), ('access', 'Access')]:
                    if e.get(k): f.write(f"**{l}:** {md(e[k])}\n\n")
                ph = by_loc.get(s) or []
                if ph: f.write(f"**Photos in this pack:** {len(ph)} in " + ', '.join(f'`{x}/`' for x in sorted({os.path.dirname(a['file']) for a in ph})) + '\n\n')
                if e.get('facts'):
                    f.write('**Sourced facts:**\n\n'); [f.write(f"- {md(x.get('text'))} ([source]({x.get('source')}))\n") for x in e['facts'] if isinstance(x, dict)]; f.write('\n')
                if e.get('confidence_notes'): f.write(f"**Doubts and gaps:** {md(e['confidence_notes'])}\n\n")
        un = by_loc.get(None) or []
        if un:
            f.write('# Site photos not tied to one place\n\n')
            for fo in sorted({os.path.dirname(a['file']) for a in un}): f.write(f"- `{fo}/` ({sum(1 for a in un if os.path.dirname(a['file']) == fo)} photos)\n")
# ---------- atmosphere
if 'atmosphere' in res and isinstance(res['atmosphere'], dict):
    at = res['atmosphere']
    with open(PACK + 'references/atmosphere.md', 'w', encoding='utf-8') as f:
        f.write('# Climate, water, sky, light, seasons and sound\n\nReadable version of `references/research/atmosphere.json`. "Scene notes" are the researcher\'s interpretation. Photos are in `environment/`.\n\n')
        order = ['climate', 'water', 'sky_and_weather', 'sun_and_light', 'seasonal_calendar', 'sound', 'visitor_conditions']
        for k in order + [k for k in at if k not in order]:
            x = at.get(k)
            if not isinstance(x, dict): continue
            f.write(f"## {k.replace('_', ' ').capitalize()}\n\n{md(x.get('summary'))}\n\n")
            t = x.get('monthly_table')
            if isinstance(t, dict) and t.get('months'):
                keys = [kk for kk in t['months'][0].keys()]
                f.write(f"{md(t.get('station'))} ([source]({t.get('source')}))\n\n| " + ' | '.join(keys) + ' |\n|' + '---|' * len(keys) + '\n')
                for m in t['months']: f.write('| ' + ' | '.join(md(m.get(kk)) for kk in keys) + ' |\n')
                f.write('\n')
            if x.get('facts'):
                f.write('**Sourced facts:**\n\n'); [f.write(f"- {md(q.get('text'))} ([source]({q.get('source')}))\n") for q in x['facts'] if isinstance(q, dict)]; f.write('\n')
            if x.get('computed_not_sourced'): f.write('**Calculated, not sourced:** ' + md(json.dumps(x['computed_not_sourced'], ensure_ascii=False))[:3000] + '\n\n')
            if x.get('scene_notes'): f.write(f"**Scene notes (interpretation):** {md(x['scene_notes'])}\n\n")
            if x.get('confidence_notes'): f.write(f"**Doubts and gaps:** {md(x['confidence_notes'])}\n\n")


# ---------- sources
def urls_of(ents):
    u = set()
    for e in ents:
        if not isinstance(e, dict): continue
        for s in e.get('sources') or []:
            if isinstance(s, str): u.add(s)
        for x in e.get('facts') or []:
            if isinstance(x, dict) and x.get('source'): u.add(x['source'])
        for n in e.get('local_names') or []:
            if isinstance(n, dict) and n.get('source'): u.add(n['source'])
    return sorted(x for x in u if x.startswith('http'))


nfacts = {}
with open(PACK + 'references/sources.md', 'w', encoding='utf-8') as f:
    f.write('# Sources\n\nEvery URL cited in the research files, by topic. Photo sources are in `manifest.json` and `CREDITS.md`.\n\n')
    for key, title in GROUPS + [('place', 'The place and its features')]:
        if key not in res: continue
        ents = res[key]; us = urls_of(ents); nfacts[key] = sum(len(e.get('facts') or []) for e in ents if isinstance(e, dict))
        f.write(f'## {title} ({len(us)})\n\n' + ''.join(f'- {u}\n' for u in us) + '\n')
    if isinstance(res.get('atmosphere'), dict):
        us = urls_of(list(res['atmosphere'].values())); nfacts['atmosphere'] = sum(len(x.get('facts') or []) for x in res['atmosphere'].values() if isinstance(x, dict))
        f.write(f'## Climate, light, seasons and sound ({len(us)})\n\n' + ''.join(f'- {u}\n' for u in us) + '\n')
# ---------- raw confidence notes, appended to research-notes.md by notes.py
tot = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fs in os.walk(PACK) for fn in fs)
counts = {'assets': len(assets), 'species_folders': len(rows), 'species_photos': len(sp_photos), 'species_photos_near': sum(1 for a in sp_photos if a['taken_near_site']),
          'species_photos_obscured': sum(1 for a in sp_photos if a['taken_near_site'] is None), 'species_photos_far': sum(1 for a in sp_photos if a['taken_near_site'] is False),
          'cutouts': len(cutouts), 'species_with_cutouts': sum(1 for r in rows if r['cutouts']), 'animal_species': sum(1 for r in rows if r['folder'].startswith('wildlife')),
          'site_photos': len(site), 'site_by_cat': dict(collections.Counter(a['category'] for a in site)), 'by_group': dict(collections.Counter(r['group'] for r in rows)),
          'more_links': sum(r['n_more'] for r in rows), 'facts': nfacts, 'facts_total': sum(nfacts.values()), 'entries': {k: (len(v) if isinstance(v, list) else len(v.keys())) for k, v in res.items()},
          'by_license': dict(by_lic), 'share_alike': sum(v for k, v in by_lic.items() if 'SA' in k), 'introduced': [r['slug'] for r in rows if r['origin']['introduced']],
          'no_research': [r['slug'] for r in rows if not r['has_research']], 'no_cutout': [r['slug'] for r in rows if r['folder'].startswith('wildlife') and not r['cutouts']],
          'missing_research_files': missing, 'MB': round(tot / 1e6, 2), 'pose_counts': dict(collections.Counter(a['pose'] for a in cutouts))}
save('counts.json', counts)
print(json.dumps(counts, indent=1, ensure_ascii=False)[:5000])
