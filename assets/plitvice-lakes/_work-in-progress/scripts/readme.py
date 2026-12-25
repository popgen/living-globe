"""Write pack/README.md from the real counts in work/data/stats.json. Hand-written text, numbers filled in."""
import json, os
SITE = '/home/claude/packs/plitvice-lakes/'; W = SITE + 'work/'; PACK = SITE + 'pack/'
st = json.load(open(W + 'data/stats.json')); cfg = json.load(open(SITE + 'config.json'))
m = json.load(open(PACK + 'manifest.json')); A = m['assets']
extra = json.load(open(W + 'data/readme_extra.json')) if os.path.exists(W + 'data/readme_extra.json') else {}
tot = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fs in os.walk(PACK) for fn in fs)
g = st['groups']; NEAR = cfg['near_km']; REG = cfg['region_km']
site = [a for a in A if a['source'] == 'Wikimedia Commons']
feat = sum(1 for a in site if a['category'] == 'features'); env = sum(1 for a in site if a['category'] == 'environment')
folders = {}
for a in site: folders.setdefault(a['file'].rsplit('/', 1)[0], 0); folders[a['file'].rsplit('/', 1)[0]] += 1
sp_ph = [a for a in A if a['source'] == 'iNaturalist' and a['kind'] == 'photo']
local = sum(1 for a in sp_ph if a['taken_near_site']); region = sum(1 for a in sp_ph if not a['taken_near_site'] and 'wider region' in a['description']); world = len(sp_ph) - local - region
cuts = [a for a in A if a['kind'] == 'cutout']
poses = {}
for a in cuts: poses[a['pose']] = poses.get(a['pose'], 0) + 1
sa = sum(1 for a in A if 'SA' in a['license'])
missing = st['missing_research']
no_cut = st['no_cutout']
names = {s['slug']: s['common'] for s in json.load(open(SITE + 'species.json'))}
def lst(slugs): return ', '.join(names.get(s, s) for s in slugs)
feat_rows = ''.join(f"| `{k}/` | {v} |\n" for k, v in sorted(folders.items()))
lic = ', '.join(f"{k}: {v}" for k, v in sorted(st['by_lic'].items(), key=lambda x: -x[1]))
R = f"""# Plitvice Lakes research and asset pack

Licensed photos, cutouts and sourced facts for building a Plitvice Lakes National Park (Croatia) experience in Living globe: the turquoise lakes, travertine barriers, waterfalls and boardwalks, the beech and fir forest, and the wildlife a visitor actually meets there, fish seen from above through clear water and insects included. Prepared {st.get('date', '2026-12-25')}. Nothing here is wired into the app.

Site centre used for all distances: {cfg['lat']}, {cfg['lng']}. "Near the site" means within {NEAR} km of that point; "the region" means within {REG} km.

## What is in the pack

| Folder | Contents |
|---|---|
| `wildlife/` | One folder per animal species under `birds/`, `mammals/`, `reptiles-amphibians/`, `fish/`, `invertebrates/` (insects) and `marine-and-other/` (snails, slug, crayfish, millipedes, centipede, woodlouse). Each has up to 4 reference photos, up to 3 transparent-background cutouts in different poses, and an `info.json` with the facts. |
| `vegetation/` | One folder per species under `plants/` and `fungi-and-lichens/`: up to 4 reference photos and `info.json`, no cutouts. |
| `features/` | Site photos of the landmarks and built features: the Great Waterfall, the Lower Lakes canyon, Sastavci, Šupljara cave, Kozjak lake and its electric boat, the Upper Lakes, the boardwalks, the travertine barriers close up, trails and transport. |
| `environment/` | Site photos of conditions: clear water with fish, autumn colour, snow and ice, spring and high water, mist and light, the forest, the landscape from above, streams and rivers. |
| `references/` | The research: behaviour, scale and sourced facts for every species, the place and its features, climate, water, light, seasons and sound, the source list and the doubts. |
| `manifest.json`, `manifest.csv` | Every image file with species, pose, description, source link, licence and attribution. |
| `CREDITS.md` | The credit line for every image. |

### Counts

| | |
|---|---|
| Image files | {len(A)} ({len(A) - len(cuts)} photos, {len(cuts)} cutouts) |
| Species folders | {st['species']}: {g.get('wildlife/birds', 0)} birds, {g.get('wildlife/mammals', 0)} mammals, {g.get('wildlife/reptiles-amphibians', 0)} reptiles and amphibians, {g.get('wildlife/fish', 0)} fish, {g.get('wildlife/invertebrates', 0)} insects, {g.get('wildlife/marine-and-other', 0)} other invertebrates, {g.get('vegetation/plants', 0)} plants, {g.get('vegetation/fungi-and-lichens', 0)} fungi and lichens |
| Species reference photos | {len(sp_ph)}: {local} taken within {NEAR} km of the site, {region} elsewhere within {REG} km, {world} elsewhere in the species' range |
| Cutouts | {len(cuts)}, for {st['animals_with_cutouts']} of the {st['animals']} animal species |
| Site photos | {len(site)}: {feat} in `features/`, {env} in `environment/` |
| Further photos listed by link only | {st['more_links']}, in each species `info.json` under `more_openly_licensed_photos`, nearest the site first |
| Sourced facts | {st['facts']} across the research files |
| Size | {tot / 1e6:.1f} MB |

Site photos by folder:

| Folder | Photos |
|---|---|
{feat_rows}
## Creature kits, not photo piles

Each animal folder is meant to become one standalone creature that can be lit, shadowed and animated. So it holds a few reference photos chosen for different views, and cutouts chosen one per clearly different pose.

- Cutout files are named `<slug>-cutout-<pose>.webp`, at most 640 px on the long side, with a transparent background.
- The manifest and `info.json` record, for each cutout, the `pose`, which way the animal `faces` in the image (`left`, `right` or `front`) and `derived_from`, the reference photo it was cut from. That photo is always one of the reference photos in the same folder.
- Poses in this pack: {', '.join(f'{k} ({v})' for k, v in sorted(poses.items(), key=lambda x: -x[1]))}.
- Mirror a cutout to face the other way only where the animal has no asymmetric markings that matter.
- Scale comes from the research: every `info.json` has `research.size` (length, height, wingspan, weight) and `research.habitat_zones`, which says where an animator should place the animal.

## How it is organised

**By species.** Each species folder holds its photos, its cutouts if any, and `info.json`: names, iNaturalist taxon id, the photo and cutout lists with where and when each was taken, links to more openly licensed photos, and the full research entry (status at Plitvice, where it is seen, habitat zones, size, appearance, behaviour, season, animation notes, sourced facts, doubts). `references/species-index.md` is the table of all of them.

**By place.** `references/place-and-features.md` describes the site, each place a visitor can stand or walk, and the built and natural features, with dimensions where a source gave them. Site photos carry a `location` slug where they show one named place.

**Readable summaries.**
- `references/behaviour-and-scale.md`: every species, with size, behaviour, where and when it is seen, and animation notes.
- `references/atmosphere.md`: climate, water, sky, sun and light, the seasonal calendar, sound, visitor conditions.
- `references/research-notes.md`: what is doubtful, missing or contradictory. Read this first.
- `references/sources.md`: every URL cited.
- `references/research/*.json`: the research itself, machine-readable, with the briefs the researchers worked from.

## Manifest fields

Each entry in `manifest.json` (and each row of `manifest.csv`) has:

- `file`: path relative to this folder
- `category` (`wildlife`, `vegetation`, `features`, `environment`), `group` (the second-level folder), `kind` (`photo` or `cutout`)
- `pose` and `faces`, for cutouts
- `subject`, and `species` (common name, scientific name, iNaturalist taxon id) where it applies
- `location`: a place slug, for site photos that show one named place
- `taken_near_site` and `taken_at` (place, coordinates, distance from the site centre, date), for species photos
- `description`
- `source`, `source_url` (the iNaturalist observation or Wikimedia Commons file page), `original_url` (full resolution)
- `license`, `license_url`, `attribution`, `author`
- `width`, `height`, `modifications`, and `derived_from` for cutouts
- `note`, on the few files with a known problem

## Licences

- Only CC0, public-domain, CC BY and CC BY-SA material is included. Non-commercial and no-derivatives licences were excluded, so the pack can be used on a public or commercial site.
- **Credit is required** for everything except CC0 and public-domain items. The `attribution` field is the credit line; `CREDITS.md` lists them all.
- **CC BY-SA is share-alike.** {sa} files are CC BY-SA. Anything made from one of them, including a cutout or a composite scene that incorporates it, has to be released under the same licence. If that is a problem for a given scene, filter the manifest to CC0 and CC BY.
- By licence: {lic}.
- Species photos are from iNaturalist (licences as set by each observer, photos hosted on inaturalist-open-data). Site photos are from Wikimedia Commons (licences as shown on each file page{extra.get('dual_license_text', '')}).

## Things to know before using it

{extra.get('caveats', '')}

## How it was made

1. The species list is the most recorded species in each group among research-grade iNaturalist records within {NEAR} km of the site centre.
2. Researchers gathered sourced facts by topic (birds; mammals, reptiles, amphibians and fish; insects and other invertebrates; plants, fungi and lichens; the place; climate, water, light and sound).
3. Species photos were taken from openly licensed iNaturalist observations, nearest the site first: within {NEAR} km, then within {REG} km, then anywhere.
4. For each animal, about 12 photos had the background removed automatically. The results were laid out on contact sheets and viewed, and up to three were chosen, one per pose. The final files were viewed again after resizing.
5. Site photos were found by browsing the Wikimedia Commons categories for the park, downloaded as standard thumbnails, viewed on contact sheets and pruned.
6. Every manifest entry was checked against the files on disk and against the licence policy.
"""
open(PACK + 'README.md', 'w', encoding='utf-8').write(R)
print('README written', len(R), 'chars; pack size %.1f MB' % (tot / 1e6))
