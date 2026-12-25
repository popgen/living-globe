"""Step 5c: README.md and references/research-notes.md, with real counts. Hand-written text lives in work/notes/*.md and is inserted here."""
import json, os, collections
SITE = '/home/claude/packs/sungei-buloh/'; W = SITE + 'work/'; PACK = SITE + 'pack/'; R = SITE + 'research/'
A = json.load(open(W + 'data/assembled.json')); assets = A['assets']; rows = A['species_rows']; st = json.load(open(W + 'data/doc_stats.json'))
S = json.load(open(SITE + 'species.json')); cfg = json.load(open(SITE + 'config.json'))
sp_ph = [a for a in assets if a['kind'] == 'photo' and a['category'] in ('wildlife', 'vegetation')]
cuts = [a for a in assets if a['kind'] == 'cutout']; site = [a for a in assets if a['category'] in ('features', 'environment')]
feat = [a for a in site if a['category'] == 'features']; env = [a for a in site if a['category'] == 'environment']
near = sum(1 for a in sp_ph if a['taken_near_site']); obsc = sum(1 for a in sp_ph if a['taken_at'].get('coordinates_obscured'))
far = [a for a in sp_ph if not a['taken_near_site'] and not a['taken_at'].get('coordinates_obscured')]
reg = sum(1 for a in far if a['taken_at'].get('km_from_site') is not None and a['taken_at']['km_from_site'] <= cfg['region_km']); world = len(far) - reg
more = sum(r['more'] for r in rows); bysa = sum(1 for a in assets if 'SA' in a['license'])
grp = collections.Counter(r['folder'].split('/')[1] for r in rows)
animals = [r for r in rows if r['folder'].startswith('wildlife')]; withcut = [r for r in animals if r['cutouts']]; nocut = [r for r in animals if not r['cutouts']]
nores = [r for r in rows if not r['has_research']]
poses = collections.Counter(p for r in rows for p, f in r['cutouts'])
tot = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fs in os.walk(PACK) for fn in fs if fn != 'README.md')
folders_f = sorted({a['group'] for a in feat}); folders_e = sorted({a['group'] for a in env})
def is_stub(e):
    """A research entry that is only a placeholder: marked PLACEHOLDER or PENDING, or with no name or no content."""
    if not isinstance(e, dict): return True
    if any(k in e for k in ('PLACEHOLDER', 'PENDING')): return True
    if any(isinstance(v, str) and v.strip().upper() in ('PENDING', 'PLACEHOLDER', 'TODO') for v in e.values()): return True
    if not e.get('scientific_name'): return True
    return not (e.get('facts') or e.get('behaviour') or e.get('appearance'))
notes = lambda n: open(W + 'notes/' + n, encoding='utf-8').read().strip() if os.path.exists(W + 'notes/' + n) else ''
def names(rr): return ', '.join(r['common'] for r in rr)
readme = f"""# Sungei Buloh Wetland Reserve research and asset pack

Licensed photos, creature cutouts and sourced facts for building a Sungei Buloh Wetland Reserve (Singapore) experience in Living globe: estuarine crocodiles, otters, water monitors, mudskippers, migratory shorebirds, herons and egrets, kingfishers, mangrove crabs, the mangrove plants, and the boardwalks, hides, pods, ponds and tides they live among. Prepared 2026-12-24. Nothing here is wired into the app.

## What is in the pack

| Folder | Contents |
|---|---|
| `wildlife/` | One folder per animal under `birds/`, `mammals/`, `reptiles-amphibians/`, `fish/`, `invertebrates/` (insects and spiders) and `marine-and-other/` (crabs, snails, horseshoe crab). Each holds up to 4 reference photos, up to 3 transparent cutouts (one per pose) and an `info.json` with the facts. |
| `vegetation/` | One folder per species under `plants/` and `fungi-and-lichens/`: up to 4 reference photos and `info.json`. No cutouts. |
| `features/` | Site photos by place: {', '.join('`' + x + '/`' for x in folders_f)}. Folder names are the location slugs used in the research. |
| `environment/` | Site photos by condition: {', '.join('`' + x + '/`' for x in folders_e)}. |
| `references/` | The research: behaviour, scale and sourced facts for the species, {st['entries'].get('place', 0)} place and feature entries, tides, light, weather and sound, the source list and the doubts. |
| `manifest.json`, `manifest.csv` | Every image file with species, pose, description, source link, licence and attribution. |
| `CREDITS.md` | The credit line for every image. |

### Counts

| | |
|---|---|
| Image files | {len(assets)} ({len(sp_ph)} species photos, {len(cuts)} cutouts, {len(site)} site photos) |
| Species folders | {len(rows)}: {grp['birds']} birds, {grp['mammals']} mammals, {grp['reptiles-amphibians']} reptiles, {grp['fish']} fish, {grp['invertebrates']} insects and spiders, {grp['marine-and-other']} crabs, snails and horseshoe crab, {grp['plants']} plants, {grp['fungi-and-lichens']} fungi |
| Species photos | {len(sp_ph)}: {near} taken within {cfg['near_km']} km of the reserve centre, {obsc} with their location hidden by iNaturalist, {reg} elsewhere within {cfg['region_km']} km, {world} further away |
| Cutouts | {len(cuts)} for {len(withcut)} of {len(animals)} animals. {('No usable cutout: ' + names(nocut) + '.') if nocut else 'Every animal has at least one.'} |
| Site photos | {len(site)}: {len(feat)} features, {len(env)} environment |
| Further photos listed by link only | {more:,}, in each species `info.json` under `more_openly_licensed_photos`, nearest first |
| Sourced facts | {st['facts_total']} across the research files ({st['distinct_sources']} distinct source pages) |
| Species with a research entry | {len(rows) - len(nores)} of {len(rows)} |
| Size | about {tot / 1e6:.1f} MB |

## How it is organised

**One creature kit per animal.** The aim is one standalone creature per species that can be lit, shadowed and animated, not a photo library. So each animal folder is small: a few reference photos chosen for different views, and cutouts named `<slug>-cutout-<pose>.webp`. `info.json` lists each cutout's pose, the way the animal faces (`left`, `right` or `front`, as seen in the image) and the reference photo it was cut from. Poses in this pack: {', '.join(f'{p} ({n})' for p, n in poses.most_common())}.

**By species.** `info.json` also holds names, the iNaturalist taxon id, record counts, where and when each photo was taken, links to up to 40 more openly licensed photos, and the full research entry (status at the reserve, where it is seen, habitat zones for placement, size, appearance, behaviour, season, animation notes, sourced facts, doubts). `references/species-index.md` is the table of all of them.

**By place.** `references/place-and-features.md` describes the reserve, each place a visitor can stand or walk and each notable feature, with dimensions where a source gave them. The location slugs (for example `main-bridge`, `aerie-tower`, `mangrove-boardwalk`) are the same in the research, the manifest `location` field and the `features/` folder names.

**Readable summaries.**
- `references/behaviour-and-scale.md`: every researched species, with size, behaviour, where and when it is seen, and animation notes.
- `references/atmosphere.md`: climate table, tides, sky and weather, sun times and directions, seasonal calendar, sound, visitor conditions.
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
- `taken_near_site` and `taken_at` (place, coordinates if public, distance from the reserve centre, date)
- `description`
- `source`, `source_url` (the iNaturalist observation or Wikimedia Commons file page), `original_url` (full resolution)
- `license`, `license_url`, `attribution`, `author`
- `width`, `height`, `modifications`, and `derived_from` for cutouts
- `note`, on files with a known problem

## Licences

- Only CC0, public-domain, CC BY and CC BY-SA material is included. Non-commercial and no-derivatives licences were excluded, so the pack can be used on a public or commercial site.
- **Credit is required** for everything except CC0 and public-domain items. The `attribution` field is the credit line; `CREDITS.md` lists them all.
- **CC BY-SA is share-alike.** {bysa} files are CC BY-SA. Anything made from one of them, including a cutout or a composite scene that incorporates it, has to be released under the same licence. If that is a problem for a given scene, filter the manifest to CC0 and CC BY.
- Species photos are from iNaturalist (licences as set by each observer; only photos hosted on iNaturalist's open-data store were used). Site photos are from Wikimedia Commons (licences as shown on each file page).

{notes('readme_caveats.md')}

## How it was made

1. The species list is the most recorded species in each group among research-grade iNaturalist records within {cfg['near_km']} km of the reserve centre ({cfg['lat']}, {cfg['lng']}), which already covers the animals the reserve is known for.
2. Six researchers gathered sourced facts by topic (birds; other vertebrates; invertebrates; plants and fungi; the place and its features; tides, light and weather).
3. Species photos were listed from openly licensed iNaturalist observations: within {cfg['near_km']} km first, then within {cfg['region_km']} km, then anywhere. Candidates were viewed on contact sheets and up to four per species chosen for different views.
4. For each animal about 12 candidate photos (24 or 36 where the first set was poor) had the background removed automatically. The candidates were viewed side by side with their source photos, up to three clearly different poses were chosen, and those were cut again from a crop of the full-resolution original and checked once more.
5. Site photos were found through the Wikimedia Commons categories for the reserve, viewed, and pruned to those that show a named feature or a condition (tide, light, rain) clearly.
"""
open(PACK + 'README.md', 'w', encoding='utf-8').write(readme)
# ---- research notes: hand-written summary plus every confidence note
out = notes('research_notes_head.md') + '\n\n## Every confidence note, as the researchers wrote it\n\n'
for f, title in [('birds', 'Birds'), ('animals_vertebrates', 'Mammals, reptiles and fish'), ('animals_invertebrates', 'Insects, spiders, crabs, snails and horseshoe crab'), ('plants', 'Plants and fungi'), ('place', 'The place and its features')]:
    p = R + f + '.json'
    if not os.path.exists(p): continue
    out += f'### {title}\n\n'
    for e in json.load(open(p)):
        if f != 'place' and is_stub(e): out += f"- **{e.get('slug')}**: no research entry was written (placeholder only).\n"; continue
        n = (e.get('confidence_notes') or '').strip().replace('\n', ' ')
        out += f"- **{e.get('common_name') or e.get('name') or e.get('slug')}** (`{e.get('slug')}`): {n or 'no note.'}\n"
    out += '\n'
open(PACK + 'references/research-notes.md', 'w', encoding='utf-8').write(out)
print('README and research-notes written;', len(readme), 'chars; pack', round((tot + len(readme)) / 1e6, 2), 'MB')
