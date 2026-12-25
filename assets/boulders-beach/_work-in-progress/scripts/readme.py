#!/usr/bin/env python3
"""Write pack/README.md from state/stats.json and work/readme_caveats.md (hand-written). Run after finalize.py."""
import json, os
SITE = '/home/claude/packs/boulders-beach'; W = SITE + '/work'; PACK = SITE + '/pack/'
s = json.load(open(W + '/state/stats.json')); cfg = json.load(open(SITE + '/config.json'))
A = json.load(open(W + '/state/assembled.json', encoding='utf-8'))
caveats = open(W + '/readme_caveats.md', encoding='utf-8').read().strip() if os.path.exists(W + '/readme_caveats.md') else '- (caveats not written)'
bg = s['by_group']; topics = s['site_by_topic']
feat = {k: v for k, v in topics.items() if os.path.isdir(PACK + 'features/' + k)}; env = {k: v for k, v in topics.items() if os.path.isdir(PACK + 'environment/' + k)}
lic = s['by_lic']
def n(x): return f'{x:,}'
missing = s['missing_research']
rows = A['species_rows']
with_cut = [r for r in rows if r['cuts']]
penguin = s['penguin_cutouts']
txt = f"""# Boulders Beach penguin colony: research and asset pack

Licensed photos, creature cutouts and sourced facts for building a Boulders Beach experience in Living globe: the African penguin colony at Simon's Town in Table Mountain National Park, South Africa, with the birds, mammals, reptiles, fish, tide-pool and kelp-forest life and coastal plants recorded around it, the boardwalks, coves and granite boulders, and the surf, kelp and light of False Bay. Prepared {s.get('date', '2026-12-24')}. Nothing here is wired into the app.

Site centre: {cfg['lat']}, {cfg['lng']}. "Near the site" means within {cfg['near_km']} km of that point; "the region" means within {cfg['region_km']} km.

## What is in the pack

| Folder | Contents |
|---|---|
| `wildlife/` | One folder per animal species under `birds/`, `mammals/`, `reptiles-amphibians/`, `fish/`, `invertebrates/` and `marine-and-other/`. Each holds up to 4 reference photos, up to 3 transparent cutouts in different poses (more for the African penguin), and `info.json` with the facts. |
| `vegetation/` | One folder per species under `plants/` (land plants and two green seaweeds) and `fungi-and-lichens/` (kelp and other brown seaweeds, and one rust fungus). Up to 4 reference photos and `info.json`; no cutouts. |
| `features/` | Site photos by place: {', '.join(f'`{k}/` ({v})' for k, v in sorted(feat.items())) or 'none'}. |
| `environment/` | Site photos by theme: {', '.join(f'`{k}/` ({v})' for k, v in sorted(env.items())) or 'none'}. |
| `references/` | The research: behaviour, scale and sourced facts for every species, the places and features, climate, sea, light, seasons and sound, the source list and the doubts. |
| `manifest.json`, `manifest.csv` | Every image file with species, pose, description, source link, licence and attribution. |
| `CREDITS.md` | The credit line for every image. |

### Counts

| | |
|---|---|
| Image files | {n(s['assets'])} ({n(s['species_photos'])} species photos, {n(s['cutouts'])} cutouts, {n(s['site_photos'])} site photos) |
| Species folders | {s['species']}: {', '.join(f'{v} {k.lower()}' for k, v in bg.items())} |
| Animal species with at least one cutout | {s['species_with_cutouts']} of {s['animals']} |
| Species photos | {n(s['species_photos'])}: {n(s['species_photos_near'])} taken within {cfg['near_km']} km of the site, {n(s['species_photos_region'])} elsewhere (almost all within {cfg['region_km']} km), {n(s['species_photos_unknown'])} with coordinates hidden by iNaturalist |
| Cutouts | {n(s['cutouts'])}, of which {n(s['cutouts_near'])} are cut from photos taken within {cfg['near_km']} km |
| African penguin cutouts | {len(penguin)}: {', '.join(penguin)} |
| Site photos | {n(s['site_photos'])}: {sum(feat.values())} in `features/`, {sum(env.values())} in `environment/` |
| Further photos listed by link only | {n(s['more_links'])}, in each species `info.json` under `more_openly_licensed_photos`, nearest the site first |
| Sourced facts | {n(s['facts_total'])} across the research files |
| Size | about {s.get('MB_final', s['MB_before_readme'])} MB |

## Creature kits, not photo piles

Each animal is meant to become one standalone creature that can be lit, shadowed and animated, so the pack keeps the photos few and puts the effort into cutouts.

- **Reference photos** (`<slug>-1.jpg` to `<slug>-4.jpg`, at most 800 px): chosen for variety of view. The photo each cutout came from is among them wherever possible.
- **Cutouts** (`<slug>-cutout-<pose>.webp`, at most 640 px, transparent background): one per clearly different pose. Every cutout was generated from an openly licensed photo by automatic background removal, then picked by eye from contact sheets of about 12 candidates per species. `manifest.json` and `info.json` record the `pose`, which way the animal `faces` (`left`, `right`, `front`, `back`, or `top` for animals seen from above such as starfish), and the photo it came from (`derived_from`, `source_url`, `original_url`).
- **More photos by link**: up to 40 further openly licensed photos per species are listed in `info.json`, not copied.
- **The African penguin** is the signature animal and has the fullest kit: {', '.join(penguin)}.
- **Plants, seaweeds and the fungus** have reference photos only.

## How it is organised

**By species.** Each species folder holds its photos, its cutouts and `info.json`: names, iNaturalist taxon id, record counts, the photo and cutout lists with licence and credit, links to more photos, and the full research entry (status at the site, where it is seen, habitat zones for placement, size, appearance, behaviour, season, conservation status, animation notes, sourced facts, doubts). `references/species-index.md` is the table of all of them.

**By place.** `references/place-and-features.md` describes each place a visitor can stand (visitor centre, boardwalks, Foxy Beach, nesting areas, Willis Walk, Boulders Beach, Seaforth Beach, Burgher's Walk, Windmill Beach, the bay offshore) and the notable features (granite boulders, nest boxes, fences, coastal bush, the no-take marine zone). The location slugs are the same in `references/research/place.json`, in the manifest's `location` field and, where photos exist, in the `features/` folder names.

**Readable summaries.**
- `references/behaviour-and-scale.md`: every species, with size, behaviour, where and when it is seen, and animation notes.
- `references/place-and-features.md`: the places and features.
- `references/atmosphere.md`: climate table, tides and sea temperature, wind and weather, sun times and light, the seasonal calendar, sound, visitor conditions.
- `references/research-notes.md`: what is doubtful, missing or contradictory. Read this first.
- `references/sources.md`: every URL cited.
- `references/research/*.json`: the research itself, machine-readable, with the briefs the researchers worked to.

## Manifest fields

Each entry in `manifest.json` (and each row of `manifest.csv`) has:

- `file`: path relative to this folder
- `category` (`wildlife`, `vegetation`, `features`, `environment`), `group`, `kind` (`photo` or `cutout`)
- `pose` and `faces`, for cutouts
- `subject`, and `species` (common name, scientific name, iNaturalist taxon id) where it applies
- `location`: a location slug, for site photos
- `taken_near_site` (true, false, or null when iNaturalist hides the coordinates) and `taken_at` (place, coordinates, distance from the site centre, date)
- `description`
- `source`, `source_url` (the iNaturalist observation or Wikimedia Commons file page), `original_url` (full resolution)
- `license`, `license_url`, `attribution`, `author`
- `width`, `height`, `modifications`, and `derived_from` for cutouts
- `note`, on the few files with something to know

## Licences

- Only CC0, public-domain, CC BY and CC BY-SA material is included. Non-commercial and no-derivatives licences were excluded, so the pack can be used on a public or commercial site. Licence counts: {', '.join(f'{k} {v}' for k, v in sorted(lic.items(), key=lambda kv: -kv[1]))}.
- **Credit is required** for everything except CC0 and public-domain items. The `attribution` field is the credit line; `CREDITS.md` lists them all.
- **CC BY-SA is share-alike.** {s['share_alike']} files are CC BY-SA. Anything made from one of them, including a cutout or a composite scene that incorporates it, has to be released under the same licence. If that is a problem for a given scene, filter the manifest to CC0 and CC BY.
- Species photos and cutouts are from iNaturalist (licences as set by each observer; only photos hosted on iNaturalist's open-data store were used). Of the site photos, {s['site_from_commons']} are from Wikimedia Commons (licences as shown on each file page) and {s['site_from_inat']} are from iNaturalist observations of penguins made at the site, chosen because they show the place as well as the birds.

## Things to know before using it

{caveats}

## How it was made

1. The species list (`species.json` in the work folder; `references/species-index.md` here) came from iNaturalist research-grade records within {cfg['near_km']} km of the site centre: the most recorded species in each group.
2. Researchers gathered sourced facts by topic (birds; mammals, reptiles and fish; insects, spiders and marine invertebrates; plants, seaweeds and fungi; the place; the atmosphere).
3. Species photos were taken from openly licensed iNaturalist observations: near the site first, then within {cfg['region_km']} km, then anywhere, most-favourited first. Reference photos were chosen by eye from contact sheets.
4. Cutouts were made by automatic background removal (rembg, isnet-general-use model) on candidate photos, then viewed as contact sheets and chosen by pose. The chosen ones were viewed again at larger size before shipping.
5. Site photos were found in Wikimedia Commons categories for Boulders Beach, the penguin colony, Foxy Beach, Seaforth Beach, Simon's Town, False Bay and its kelp forests, downloaded at reduced size, viewed, and pruned to those that show what they claim to. The Commons download queue was slow (one shared, rate-limited connection for several packs), so the boardwalks, nest boxes, nesting dunes, boulders and light were filled in with openly licensed iNaturalist photos taken at the site, viewed and captioned by eye.
"""
open(PACK + 'README.md', 'w', encoding='utf-8').write(txt)
tot = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fs in os.walk(PACK) for fn in fs)
print('README written; pack size MB', round(tot / 1e6, 2))
