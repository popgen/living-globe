"""Step 5c: README.md with real counts (run after finalize.py)."""
import json, os, collections
SITE = '/home/claude/packs/anhinga-trail'; W = SITE + '/work'; PACK = SITE + '/pack'
cfg = json.load(open(SITE + '/config.json')); st = json.load(open(W + '/stats.json')); A = json.load(open(W + '/assembled.json')); assets = A['assets']; rows = A['species_rows']
NOTES = json.load(open(W + '/notes.json')) if os.path.exists(W + '/notes.json') else {}
com = json.load(open(W + '/commons.json'))
grp = collections.OrderedDict()
for r in rows: grp.setdefault(r['folder'], []).append(r)
names = {'wildlife/birds': 'birds', 'wildlife/mammals': 'mammals', 'wildlife/reptiles-amphibians': 'reptiles and amphibians', 'wildlife/fish': 'fish', 'wildlife/invertebrates': 'insects',
         'wildlife/marine-and-other': 'snails and millipedes', 'vegetation/plants': 'plants', 'vegetation/fungi-and-lichens': 'fungi and lichens'}
site = [a for a in assets if a['source'] == 'Wikimedia Commons']
fold = collections.OrderedDict()
for a in site: fold.setdefault(os.path.dirname(a['file']), []).append(a)
sa = sum(1 for a in assets if 'BY-SA' in a['license'])
sp_ph = [a for a in assets if a['source'] == 'iNaturalist' and a['kind'] == 'photo']
far_region = sum(1 for a in sp_ph if not a['taken_near_site'] and (a['taken_at'].get('km_from_site') or 0) <= cfg['region_km'])
far_world = sum(1 for a in sp_ph if not a['taken_near_site']) - far_region
cut = [a for a in assets if a['kind'] == 'cutout']
poses = collections.Counter(a['pose'] for a in cut)
nocut = [r['common'] for r in rows if r['folder'].startswith('wildlife') and not r['cutouts']]
reused = sum(1 for a in cut if 'already used in the app' in a['modifications'])
tot = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fs in os.walk(PACK) for fn in fs)
missing = st['missing_research']
L = []
L.append(f"""# Anhinga Trail research and asset pack

Licensed photos, creature cutouts and sourced facts for the Anhinga Trail at Royal Palm, Everglades National Park, Florida ({cfg['lat']}, {cfg['lng']}): the paved path and boardwalk over Taylor Slough, its alligators, anhingas, herons, turtles, fish and insects, the plants of the slough and of the neighbouring hammock, and the water, sky and seasons. Prepared {NOTES.get('date', '2026-12-25')}. Nothing here is wired into the app; the 30 cutouts already live in `assets/wildlife/` are untouched.

This pack follows the "creature kit" idea: a few reference photos per species and up to three clean cutouts in clearly different poses, so each animal can be rebuilt as one standalone creature that is lit, shadowed and animated, with links (not files) to many more openly licensed photos.

## What is in the pack

| Folder | Contents |
|---|---|
| `wildlife/` | One folder per animal under {', '.join('`' + k.split('/')[1] + '/`' for k in grp if k.startswith('wildlife'))}. Each has up to 4 reference photos, up to 3 transparent cutouts named `<slug>-cutout-<pose>.webp`, and `info.json`. |
| `vegetation/` | One folder per species under `plants/` and `fungi-and-lichens/`: up to 4 reference photos and `info.json`, no cutouts. |
| `features/` | Site photos of built and named places: {', '.join('`' + k.split('/')[1] + '/`' for k in fold if k.startswith('features'))}. |
| `environment/` | Site photos of water, marsh, sky and light: {', '.join('`' + k.split('/')[1] + '/`' for k in fold if k.startswith('environment'))}. |
| `references/` | The research: behaviour, scale and sourced facts for every species, the places and features, climate, water, light, seasons and sound, the source list and the doubts. |
| `manifest.json`, `manifest.csv` | Every image file with species, pose, where and when it was taken, source link, licence and attribution. |
| `CREDITS.md` | The credit line for every image. |

### Counts

| | |
|---|---|
| Image files | {len(assets)} ({st['by_kind'].get('photo', 0)} photos, {st['by_kind'].get('cutout', 0)} cutouts) |
| Species folders | {st['species']}: {', '.join(f"{len(v)} {names[k]}" for k, v in grp.items())} |
| Species reference photos | {len(sp_ph)}, of which {sum(1 for a in sp_ph if a['taken_near_site'])} were taken within {cfg['near_km']} km of the trail, {far_region} elsewhere within {cfg['region_km']} km and {far_world} further away |
| Cutouts | {len(cut)} for {st['animals_with_cutouts']} of {st['animals']} animal species; poses: {', '.join(f'{k} {v}' for k, v in poses.most_common())} |
| Site photos | {len(site)}: {sum(1 for a in site if a['category'] == 'features')} features, {sum(1 for a in site if a['category'] == 'environment')} environment |
| Further photos listed by link only | {st['more_links']}, in each species `info.json` under `more_openly_licensed_photos`, nearest the trail first |
| Sourced facts | {st['facts_total']} across the research files ({', '.join(f'{k} {v}' for k, v in st['facts'].items())}) |
| Size | about {tot / 1e6:.1f} MB |
""")
L.append("""## How it is organised

**By species.** Each species folder holds its reference photos, its cutouts and `info.json`: names, iNaturalist taxon id, the number of research-grade records near the trail, each photo with where and when it was taken, each cutout with its pose, the direction the animal faces and the photo it was cut from, links to more openly licensed photos, and the full research entry (status at the site, habitat zones for placement, size, appearance, behaviour, season, animation notes, sourced facts, doubts). `references/species-index.md` is the table of all of them.

**Cutouts.** Transparent WebP, longest side at most 640 px. `pose` is one of standing, walking, perched, flying, swimming, basking and similar; `faces` says which way the animal looks in the image (left, right, front, back, up, down), so a scene can mirror it when needed. `derived_from` names the reference photo in the same folder, so the original context, light and ground contact can be checked.

**By place.** `references/place-and-features.md` describes each place a visitor can stand, from the research in `references/research/place.json`. Site photos carry a `location` slug from that file where one applies.

**Readable summaries.**
- `references/behaviour-and-scale.md`: every species, with size, behaviour, where and when it is seen, and animation notes.
- `references/atmosphere.md`: climate, water levels, sky and storms, sun and light, the seasonal calendar, sound, visitor conditions.
- `references/research-notes.md`: what is doubtful, missing or contradictory. Read this first.
- `references/sources.md`: every URL cited.
- `references/research/*.json`: the research itself, machine-readable.

## Manifest fields

Each entry in `manifest.json` (and each row of `manifest.csv`) has `file`, `category`, `group`, `kind` (`photo` or `cutout`), `pose` and `faces` (cutouts), `subject`, `species` (common name, scientific name, iNaturalist taxon id), `location` (site photos), `taken_near_site`, `taken_at` (place, coordinates, distance from the trail, date), `description`, `source`, `source_url` (the iNaturalist observation or Wikimedia Commons file page), `original_url` (full resolution), `license`, `license_url`, `attribution`, `author`, `width`, `height`, `modifications`, `derived_from` (cutouts), and `note` on the few files with a known problem.
""")
L.append(f"""## Licences

- Only CC0, public-domain, CC BY and CC BY-SA material is included. Non-commercial and no-derivatives licences were excluded, so the pack can be used on a public or commercial site.
- **Credit is required** for everything except CC0 and public-domain items. The `attribution` field is the credit line; `CREDITS.md` lists them all.
- **CC BY-SA is share-alike.** {sa} files are CC BY-SA. Anything made from one of them, including a cutout or a composite scene that incorporates it, has to be released under the same licence. If that is a problem for a given scene, filter the manifest to CC0, public domain and CC BY.
- Species photos are from iNaturalist (licences as set by each observer; only files hosted on inaturalist-open-data). Site photos are from Wikimedia Commons (licences as shown on each file page; many are National Park Service photos in the public domain).
- Street View imagery is not part of the pack.
""")
L.append('## Things to know before using it\n\n' + '\n'.join('- ' + x for x in NOTES.get('readme_caveats', [])) + '\n')
if nocut: L.append('Animals with no usable cutout: ' + ', '.join(nocut) + '.\n')
if missing: L.append('Research files that were not delivered in time: ' + ', '.join(f'`{m}.json`' for m in missing) + '.\n')
L.append(f"""## How it was made

1. The species list is the most recorded species in each group among research-grade iNaturalist observations within {cfg['near_km']} km of the trail (`species.json`, {st['species']} species).
2. For each species, openly licensed iNaturalist photos were listed nearest the trail first ({cfg['near_km']} km, then {cfg['region_km']} km, then anywhere). The lead looked at contact sheets of the candidates and chose the reference photos for variety of view.
3. Cutouts were made by automatic background removal (rembg, isnet-general-use) on candidate photos chosen by eye for showing the whole animal side-on, then picked from contact sheets, one per clearly different pose. {reused} cutouts are the ones already live in the app, copied with their credits; the others are new.
4. Site photos were found in Wikimedia Commons categories for the Anhinga Trail, Royal Palm and Everglades National Park, checked on each file page for licence and author, viewed and pruned.
5. Researchers gathered sourced facts by topic (birds; other vertebrates; invertebrates; plants and fungi; the place; atmosphere). Every fact carries its source URL.
""")
open(PACK + '/README.md', 'w', encoding='utf-8').write('\n'.join(L))
tot = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fs in os.walk(PACK) for fn in fs)
print('README written; pack size MB', round(tot / 1e6, 2))
