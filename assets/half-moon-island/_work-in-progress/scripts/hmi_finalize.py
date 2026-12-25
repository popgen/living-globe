"""Write manifest.json, manifest.csv, CREDITS.md, references/ and README.md from work/data/assembled.json and research/*.json."""
import sys, json, os, csv, shutil, re, collections
sys.path.insert(0, '/home/claude/packs/half-moon-island/work/scripts')
import notes_text
W = '/home/claude/packs/half-moon-island/'; D = W + 'work/data/'; PACK = W + 'pack/'; R = W + 'research/'
A = json.load(open(D + 'assembled.json')); assets = A['assets']; rows = A['rows']; cfg = json.load(open(W + 'config.json'))
TODAY = '2026-12-25'
os.makedirs(PACK + 'references/research', exist_ok=True)
ALLR = ['birds', 'animals_vertebrates', 'animals_invertebrates', 'plants', 'place', 'atmosphere']
res = {}; missing = []
for f in ALLR:
    if os.path.exists(R + f + '.json'):
        shutil.copy(R + f + '.json', PACK + 'references/research/' + f + '.json'); res[f] = json.load(open(R + f + '.json'))
    else: missing.append(f + '.json')
for extra in getattr(notes_text, 'EXTRA_RESEARCH_FILES', []):
    if os.path.exists(extra[0]): shutil.copy(extra[0], PACK + 'references/research/' + extra[1])
shutil.copy('/home/claude/packkit/RESEARCH-BRIEF.md', PACK + 'references/research/RESEARCH-BRIEF.md'); shutil.copy('/home/claude/packkit/PLACE-BRIEF.md', PACK + 'references/research/PLACE-BRIEF.md')
def md(s): return (str(s) if s is not None else '').replace('|', '/').replace('\n', ' ').strip()
def is_placeholder(e): return 'PLACEHOLDER' in (e.get('status_at_site') or '')

# ---------- manifest
by_cat = collections.Counter(a['category'] for a in assets); by_kind = collections.Counter(a['kind'] for a in assets); by_lic = collections.Counter(a['license'] for a in assets)
sp_photos = [a for a in assets if a['kind'] == 'photo' and a['source'] == 'iNaturalist']; cut = [a for a in assets if a['kind'] == 'cutout']; site = [a for a in assets if a['kind'] == 'photo' and a['source'] == 'Wikimedia Commons']
scope_count = collections.Counter(a.get('taken_scope') for a in sp_photos)
manifest = {'pack': cfg['slug'], 'title': 'Half Moon Island research and asset pack for Living globe', 'generated': TODAY, 'root': 'assets/' + cfg['slug'],
    'site': {'name': cfg['name'], 'region': cfg['region'], 'lat': cfg['lat'], 'lng': cfg['lng'], 'near_km': cfg['near_km'], 'region_km': cfg['region_km']},
    'licence_policy': 'Only CC0, public-domain, CC BY and CC BY-SA material is included. Non-commercial (NC) and no-derivatives (ND) licences were excluded. Every asset keeps its own licence and attribution below; CC BY-SA assets and anything derived from them must stay under CC BY-SA.',
    'counts': {'assets': len(assets), 'by_category': dict(by_cat), 'by_kind': dict(by_kind), 'by_license': dict(by_lic), 'species_folders': len(rows), 'species_with_photos': sum(1 for r in rows if r['n_photos']),
               'species_photos_by_where_taken': {'near_site': scope_count.get('near', 0), 'region': scope_count.get('region', 0), 'elsewhere': scope_count.get('world', 0)}, 'cutouts': len(cut), 'site_photos': len(site)},
    'fields': {'file': 'path relative to assets/' + cfg['slug'], 'category': 'wildlife | vegetation | environment | features', 'group': 'sub-folder (birds, mammals, ..., or the site-photo topic)', 'kind': 'photo | cutout (background removed, transparent WebP)',
               'pose': 'cutouts only: the pose shown', 'faces': 'cutouts only: left | right | front, the way the animal faces in the image', 'subject': 'what the image shows', 'species': 'common name, scientific name and iNaturalist taxon id, or null',
               'location': 'location slug from references/research/place.json, or null', 'taken_near_site': 'true if photographed on or within %d km of Half Moon Island' % cfg['near_km'],
               'taken_scope': 'near (within %d km) | region (South Shetlands and Antarctic Peninsula, within %d km) | world (elsewhere in the species range)' % (cfg['near_km'], cfg['region_km']),
               'taken_at': 'place name, coordinates, distance from the site centre in km, and date, as far as the source gives them', 'description': 'what the image shows and where it was taken',
               'source': 'iNaturalist | Wikimedia Commons', 'source_url': 'page of the original (iNaturalist observation or Commons file page)', 'original_url': 'full-resolution original', 'license': 'licence name', 'license_url': 'licence text',
               'attribution': 'credit line to show wherever the asset is used', 'author': 'photographer', 'width': 'pixels', 'height': 'pixels', 'modifications': 'what was changed from the original',
               'derived_from': 'cutouts only: the pack photo it was cut from, or the original photo URL when that photo is not in the pack', 'note': 'known problem or limitation, where there is one'},
    'assets': assets}
json.dump(manifest, open(PACK + 'manifest.json', 'w'), indent=1, ensure_ascii=False)
COLS = ['file', 'category', 'group', 'kind', 'pose', 'faces', 'subject', 'common_name', 'scientific_name', 'inat_taxon_id', 'location', 'taken_near_site', 'taken_scope', 'taken_place', 'taken_lat', 'taken_lng', 'km_from_site', 'taken_date',
        'description', 'source', 'source_url', 'original_url', 'license', 'license_url', 'attribution', 'author', 'width', 'height', 'modifications', 'derived_from', 'note']
with open(PACK + 'manifest.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(COLS)
    for a in assets:
        s = a.get('species') or {}; t = a.get('taken_at') or {}
        w.writerow([a['file'], a['category'], a['group'], a['kind'], a.get('pose', ''), a.get('faces', ''), a['subject'], s.get('common_name', ''), s.get('scientific_name', ''), s.get('inat_taxon_id', ''), a.get('location') or '',
                    a.get('taken_near_site', ''), a.get('taken_scope', ''), t.get('place') or '', t.get('lat') if t.get('lat') is not None else '', t.get('lng') if t.get('lng') is not None else '', t.get('km_from_site') if t.get('km_from_site') is not None else '', t.get('date') or '',
                    a['description'], a['source'], a['source_url'], a['original_url'], a['license'], a.get('license_url') or '', a['attribution'], a['author'], a['width'], a['height'], a['modifications'], a.get('derived_from') or '', a.get('note', '')])
# ---------- credits
with open(PACK + 'CREDITS.md', 'w', encoding='utf-8') as f:
    f.write('# Credits\n\nEvery image in this pack, with its licence and credit line. Show the credit line wherever an image, or anything made from it, is used. Cutouts are derived works and carry the licence and credit of the photo they were cut from. CC BY-SA images, and anything made from them, must stay under CC BY-SA.\n\n')
    for cat, title in [('wildlife', 'Wildlife'), ('vegetation', 'Vegetation'), ('features', 'Features'), ('environment', 'Environment')]:
        f.write(f'## {title}\n\n| File | Subject | Licence | Credit | Source |\n|---|---|---|---|---|\n')
        for a in assets:
            if a['category'] == cat: f.write(f"| `{a['file']}` | {md(a['subject'])}{(' (cutout: ' + a['pose'] + ')') if a['kind'] == 'cutout' else ''} | [{md(a['license'])}]({a.get('license_url')}) | {md(a['attribution'])} | [source]({a['source_url']}) |\n")
        f.write('\n')
# ---------- species index
ent = {}   # slug -> research entry
for k in ['birds', 'animals_vertebrates', 'animals_invertebrates', 'plants']:
    for e in res.get(k, []): ent.setdefault(e.get('slug'), e)
info = {r['slug']: json.load(open(PACK + f"{r['folder']}/{r['slug']}/info.json")) for r in rows}
def size_line(sz):
    if not sz: return ''
    parts = []
    for k, l in [('length_cm', 'length'), ('height_cm', 'height'), ('wingspan_cm', 'wingspan'), ('weight', 'weight')]:
        v = sz.get(k)
        if v: parts.append(f"{l} {v}" + (' cm' if k.endswith('_cm') and not re.search('[a-z]', str(v)) else ''))
    return '; '.join(parts)
GROUPS = [('wildlife/birds', 'Birds'), ('wildlife/mammals', 'Mammals'), ('wildlife/fish', 'Fish'), ('wildlife/invertebrates', 'Land invertebrates'), ('wildlife/marine-and-other', 'Marine invertebrates'), ('vegetation/plants', 'Plants, mosses and land algae'), ('vegetation/fungi-and-lichens', 'Lichens and seaweeds')]
with open(PACK + 'references/species-index.md', 'w', encoding='utf-8') as f:
    f.write(f"# Species index\n\nOne row per species folder. \"Records\" is the number of research-grade iNaturalist observations within {cfg['near_km']} km of the island when the list was made. \"Photos\" gives the photos in the folder and, in brackets, how many were taken near the island / elsewhere in the South Shetlands and Antarctic Peninsula region / elsewhere in the species' range. Full facts are in each folder's `info.json` and in `references/research/`.\n\n")
    for folder, title in GROUPS:
        rs = [r for r in rows if r['folder'] == folder]
        if not rs: continue
        f.write(f'## {title}\n\n| Species | Scientific name | Folder | Records | Photos (near / region / elsewhere) | Cutouts (pose, facing) | Size | Research |\n|---|---|---|---|---|---|---|---|\n')
        for r in rs:
            e = (info[r['slug']].get('research') or {})
            rs_txt = 'none' if not e else ('placeholder only' if is_placeholder(e) else ('lead supplement' if 'supplement' in (info[r['slug']].get('research_file') or '') else 'yes'))
            f.write(f"| {md(r['common'])} | *{md(r['sci'])}* | `{r['folder']}/{r['slug']}` | {r['local_records'] if r['local_records'] is not None else 'added'} | {r['n_photos']} ({r['n_near']} / {r['n_region']} / {r['n_world']}) | {', '.join(p + ' (' + fc + ')' for p, fc in r['cutouts']) or 'none'} | {md(size_line(e.get('size')))[:110]} | {rs_txt} |\n")
        f.write('\n')
    extra = [e for k in ['plants'] for e in res.get(k, []) if e.get('slug') not in info]
    if extra:
        f.write('## Research entries without a species folder\n\n' + ''.join(f"- {md(e.get('common_name') or e['slug'])} (`{e['slug']}`): see `references/research/plants.json` and `behaviour-and-scale.md`\n" for e in extra) + '\n')
# ---------- behaviour and scale
with open(PACK + 'references/behaviour-and-scale.md', 'w', encoding='utf-8') as f:
    f.write('# Natural behaviour, scale and sourced facts\n\nGenerated from `references/research/*.json`. Every fact there carries the URL it came from; this file is the readable summary. "Animation notes" are the researcher\'s interpretation, not sourced fact. Read `research-notes.md` for doubts and gaps before relying on any single number.\n\n')
    for key, title in [('birds', 'Birds'), ('animals_vertebrates', 'Mammals and fish'), ('animals_invertebrates', 'Invertebrates'), ('plants', 'Plants, mosses, lichens and seaweeds')] + [(k, t) for k, t in getattr(notes_text, 'EXTRA_BEHAVIOUR', [])]:
        data = res.get(key) if key in res else (json.load(open(PACK + 'references/research/' + key + '.json')) if os.path.exists(PACK + 'references/research/' + key + '.json') else None)
        if data is None: f.write(f'# {title}\n\nThe research file for this group was not delivered.\n\n'); continue
        f.write(f'# {title}\n\n')
        for e in data:
            f.write(f"## {md(e.get('common_name') or e['slug'])}" + (f" (*{md(e['scientific_name'])}*)" if e.get('scientific_name') else '') + '\n\n')
            if is_placeholder(e): f.write('**Placeholder only:** the researcher reached the web-fetch limit before any source could be read. See the entry for this species under "Invertebrates: supplement by the pack lead" below.\n\n'); continue
            if e.get('status_at_site'): f.write(f"**At Half Moon Island:** {md(e['status_at_site'])}\n\n")
            if e.get('where_seen'): f.write('**Where:** ' + '; '.join(md(x) for x in e['where_seen']) + '\n\n')
            if e.get('habitat_zones'): f.write('**Placement zones:** ' + ', '.join(e['habitat_zones']) + '\n\n')
            sl = size_line(e.get('size'))
            if sl: f.write(f"**Size:** {md(sl)}" + (f". {md(e['size'].get('notes'))}" if (e.get('size') or {}).get('notes') else '') + '\n\n')
            for k, l in [('elevation_or_depth_range', 'Elevation or depth'), ('habitat', 'Habitat'), ('appearance', 'Appearance'), ('seasonality', 'Season'), ('conservation_status', 'Conservation')]:
                if e.get(k): f.write(f"**{l}:** {md(e[k])}\n\n")
            if e.get('local_names'): f.write('**Local names:** ' + '; '.join(f"{md(n.get('name'))} ({md(n.get('language'))})" for n in e['local_names']) + '\n\n')
            if e.get('behaviour'):
                f.write('**Behaviour:**\n\n'); [f.write(f"- {md(b)}\n") for b in e['behaviour']]; f.write('\n')
            if e.get('animation_notes'): f.write(f"**Animation notes (interpretation):** {md(e['animation_notes'])}\n\n")
            if e.get('facts'):
                f.write('**Sourced facts:**\n\n'); [f.write(f"- {md(x.get('text'))} ([source]({x.get('source')}))\n") for x in e['facts']]; f.write('\n')
            if e.get('confidence_notes'): f.write(f"**Doubts and gaps:** {md(e['confidence_notes'])}\n\n")
# ---------- place and features
place = res.get('place')
with open(PACK + 'references/place-and-features.md', 'w', encoding='utf-8') as f:
    f.write('# The place and its features\n\nReadable version of `references/research/place.json`: the site overview, each place a visitor can stand, and notable features, with the photo folders that show them. "Photos in this pack" counts images whose manifest `location` is that place.\n\n')
    if not place: f.write('The place research file was not delivered. The site photos are described in `manifest.json`; the folders under `features/` and `environment/` are listed in the README.\n\n')
    else:
        for e in place:
            s = e.get('slug'); f.write(f"## {md(e.get('name') or s)} (`{s}`, {md(e.get('type'))})\n\n")
            c = e.get('coordinates') or {}
            if c.get('lat') is not None: f.write(f"**Coordinates:** {c['lat']}, {c['lng']} ([source]({c.get('source')}))\n\n")
            if e.get('elevation_m') is not None: f.write(f"**Elevation:** {md(e['elevation_m'])} m\n\n")
            if e.get('other_names'): f.write('**Other names:** ' + ', '.join(md(x) for x in e['other_names']) + '\n\n')
            if e.get('parent_location'): f.write(f"**Part of:** `{e['parent_location']}`\n\n")
            for k, l in [('description', 'What it is'), ('dimensions', 'Dimensions'), ('what_you_see_from_here', 'What you see'), ('light_and_season', 'Light and season'), ('wildlife_and_plants_here', 'Wildlife and plants here'), ('access', 'Access')]:
                if e.get(k): f.write(f"**{l}:** {md(e[k])}\n\n")
            ph = [a for a in assets if a.get('location') == s]
            if ph: f.write(f"**Photos in this pack:** {len(ph)} in " + ', '.join(f'`{x}/`' for x in sorted({os.path.dirname(a['file']) for a in ph})) + '\n\n')
            if e.get('facts'):
                f.write('**Sourced facts:**\n\n'); [f.write(f"- {md(x.get('text'))} ([source]({x.get('source')}))\n") for x in e['facts']]; f.write('\n')
            if e.get('confidence_notes'): f.write(f"**Doubts and gaps:** {md(e['confidence_notes'])}\n\n")
    f.write('## Site photo folders\n\n| Folder | Photos | What they show |\n|---|---|---|\n')
    for folder, (title, n) in sorted({os.path.dirname(a['file']): (a['subject'], sum(1 for b in assets if os.path.dirname(b['file']) == os.path.dirname(a['file']))) for a in site}.items()):
        f.write(f'| `{folder}/` | {n} | {md(title)} |\n')
# ---------- atmosphere
at = res.get('atmosphere')
with open(PACK + 'references/atmosphere.md', 'w', encoding='utf-8') as f:
    f.write('# Light, weather, ice, season and sound\n\nReadable version of `references/research/atmosphere.json`. "Scene notes" are the researcher\'s interpretation. Photos are in `environment/`.\n\n')
    if not at: f.write('The atmosphere research file was not delivered.\n\n')
    else:
        for k, title in [('climate', 'Climate'), ('water', 'Sea, tide and ice'), ('sky_and_weather', 'Sky and weather'), ('sun_and_light', 'Sun and light'), ('seasonal_calendar', 'Seasonal calendar'), ('sound', 'Sound'), ('visitor_conditions', 'Visitor conditions')] + [(k, k.replace('_', ' ').capitalize()) for k in at if k not in ('climate', 'water', 'sky_and_weather', 'sun_and_light', 'seasonal_calendar', 'sound', 'visitor_conditions')]:
            x = at.get(k)
            if not isinstance(x, dict): continue
            f.write(f"## {title}\n\n{md(x.get('summary'))}\n\n")
            t = x.get('monthly_table')
            if isinstance(t, dict) and t.get('months'):
                keys = [kk for kk in t['months'][0] if kk != 'month']
                f.write(f"{md(t.get('station'))} ([source]({t.get('source')}))\n\n| Month | " + ' | '.join(kk.replace('_', ' ') for kk in keys) + ' |\n|---|' + '---|' * len(keys) + '\n')
                for m in t['months']: f.write(f"| {m.get('month')} | " + ' | '.join(md(m.get(kk)) for kk in keys) + ' |\n')
                f.write('\n')
            if x.get('facts'):
                f.write('**Sourced facts:**\n\n'); [f.write(f"- {md(q.get('text'))} ([source]({q.get('source')}))\n") for q in x['facts']]; f.write('\n')
            if x.get('computed_not_sourced'): f.write('**Calculated, not sourced:** ' + md(json.dumps(x['computed_not_sourced'], ensure_ascii=False))[:3000] + '\n\n')
            if x.get('scene_notes'): f.write(f"**Scene notes (interpretation):** {md(x['scene_notes'])}\n\n")
# ---------- sources
def urls_of(data):
    u = set()
    for e in data if isinstance(data, list) else data.values():
        if not isinstance(e, dict): continue
        u |= {x for x in (e.get('sources') or []) if isinstance(x, str)}; u |= {x.get('source') for x in (e.get('facts') or []) if isinstance(x, dict) and x.get('source')}
        c = e.get('coordinates') or {}
        if isinstance(c, dict) and c.get('source'): u.add(c['source'])
        t = e.get('monthly_table')
        if isinstance(t, dict) and t.get('source'): u.add(t['source'])
    return sorted(x for x in u if isinstance(x, str) and x.startswith('http'))
nfacts = {}
with open(PACK + 'references/sources.md', 'w', encoding='utf-8') as f:
    f.write('# Sources\n\nEvery URL cited in the research files, by topic. Photo sources are in `manifest.json` and `CREDITS.md`.\n\n')
    for key, title in [('birds', 'Birds'), ('animals_vertebrates', 'Mammals and fish'), ('animals_invertebrates', 'Invertebrates'), ('plants', 'Plants, mosses, lichens and seaweeds'), ('place', 'Place and features'), ('atmosphere', 'Light, weather, ice, season and sound')] + [(k, t) for k, t in getattr(notes_text, 'EXTRA_BEHAVIOUR', [])]:
        data = res.get(key) if key in res else (json.load(open(PACK + 'references/research/' + key + '.json')) if os.path.exists(PACK + 'references/research/' + key + '.json') else None)
        if data is None: f.write(f'## {title}\n\nNot delivered.\n\n'); continue
        u = urls_of(data); f.write(f'## {title} ({len(u)})\n\n' + ''.join(f'- {x}\n' for x in u) + '\n')
        nfacts[key] = sum(len(e.get('facts') or []) for e in (data if isinstance(data, list) else data.values()) if isinstance(e, dict))
# ---------- research notes
with open(PACK + 'references/research-notes.md', 'w', encoding='utf-8') as f:
    f.write(notes_text.RESEARCH_NOTES_HEAD.strip() + '\n\n')
    f.write('## Confidence notes from the researchers, entry by entry\n\nThese are the researchers\' own statements of what is doubtful or missing, copied from the `confidence_notes` field of each entry.\n\n')
    for key, title in [('birds', 'Birds'), ('animals_vertebrates', 'Mammals and fish'), ('animals_invertebrates', 'Invertebrates'), ('plants', 'Plants, mosses, lichens and seaweeds'), ('place', 'Place and features')]:
        data = res.get(key)
        if data is None: f.write(f'### {title}\n\nResearch file not delivered.\n\n'); continue
        f.write(f'### {title}\n\n')
        ph = [e for e in data if is_placeholder(e)]
        if ph: f.write(f"Placeholder entries with no research ({len(ph)}): " + ', '.join(md(e.get('common_name') or e['slug']) for e in ph) + '.\n\n')
        for e in data:
            if is_placeholder(e) or not e.get('confidence_notes'): continue
            f.write(f"- **{md(e.get('common_name') or e.get('name') or e['slug'])}:** {md(e['confidence_notes'])}\n")
        f.write('\n')
total = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fs in os.walk(PACK) for fn in fs)
stats = {'assets': len(assets), 'species_photos': len(sp_photos), 'near': scope_count.get('near', 0), 'region': scope_count.get('region', 0), 'world': scope_count.get('world', 0), 'cutouts': len(cut), 'cutouts_near': sum(1 for a in cut if a.get('taken_near_site')),
         'species_with_cutouts': sum(1 for r in rows if r['cutouts']), 'site_photos': len(site), 'features': sum(1 for a in site if a['category'] == 'features'), 'environment': sum(1 for a in site if a['category'] == 'environment'),
         'species_folders': len(rows), 'by_group': dict(collections.Counter(r['folder'] for r in rows)), 'species_with_photos': sum(1 for r in rows if r['n_photos']), 'no_photos': [r['common'] for r in rows if not r['n_photos']],
         'more_links': sum(r['n_more'] for r in rows), 'facts': nfacts, 'facts_total': sum(nfacts.values()), 'by_license': dict(by_lic), 'sa': sum(v for k, v in by_lic.items() if 'SA' in k),
         'missing_research': missing, 'entries': {k: (len(v) if isinstance(v, list) else len(v.keys())) for k, v in res.items()}, 'MB': round(total / 1e6, 1),
         'animals_without_cutout': [r['common'] for r in rows if r['folder'].startswith('wildlife') and not r['cutouts']], 'added': [r['common'] for r in rows if r['added']]}
json.dump(stats, open(D + 'stats.json', 'w'), indent=1, ensure_ascii=False)
open(PACK + 'README.md', 'w', encoding='utf-8').write(notes_text.readme(stats, rows, assets))
total = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fs in os.walk(PACK) for fn in fs)
print(json.dumps(stats, ensure_ascii=False)[:3000]); print('TOTAL MB', round(total / 1e6, 2))
