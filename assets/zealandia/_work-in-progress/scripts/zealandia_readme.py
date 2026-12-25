"""Write pack/README.md from the real counts (counts.json, assembled.json) and the hand-written notes in work/data/readme_notes.json."""
import sys, os, collections
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *

C = load('counts.json'); A = load('assembled.json'); rows = A['rows']; assets = A['assets']; ST = A['settings']
N = load('readme_notes.json', {})   # optional hand-written extras: {'caveats': [...], 'not_in_pack': '...', 'commons_skipped': n, 'spot_checks': '...'}
by = collections.defaultdict(list)
for r in rows: by[r['group']].append(r)
GN = [('birds', 'birds'), ('mammals', 'mammals'), ('reptiles-amphibians', 'reptiles and amphibians'), ('fish', 'fish'), ('invertebrates', 'insects and spiders'), ('marine-and-other', 'other invertebrates, rays and marine animals'), ('plants', 'plants'), ('fungi-and-lichens', 'fungi')]
intro = [r for r in rows if r['origin']['introduced']]
hyb = [r for r in rows if r['origin']['status'] == 'hybrid']
added = [r for r in rows if r['added']]
slugfix = [(r['species_json_slug'], r['slug']) for r in rows if r['species_json_slug'] and r['species_json_slug'] != r['slug']]
site = [a for a in assets if not a['species']]
sf = collections.Counter(os.path.dirname(a['file']) for a in site)
cut_species = [r for r in rows if r['cutouts']]
nocut = [r for r in rows if r['folder'].startswith('wildlife') and not r['cutouts']]
poses = collections.Counter(p for r in rows for p, _ in r['cutouts'])
cc0 = sum(v for k, v in C['by_license'].items() if k.upper().startswith('CC0') or 'PUBLIC' in k.upper())
harbour = N.get('outside_fence_marine', [])
L = []
w = L.append
w('# Zealandia Te Māra a Tāne research and asset pack\n')
w('Licensed photos, creature cutouts and sourced facts for building a Zealandia experience in Living globe: the fenced valley in Karori, Wellington, its two reservoirs, regenerating native forest, and the birds, reptiles and invertebrates the sanctuary is known for. Prepared 2026-12-24. Nothing here is wired into the app.\n')
w('## What is in the pack\n')
w('| Folder | Contents |\n|---|---|')
w(f"| `wildlife/` | One folder per animal species under `birds/`, `mammals/`, `reptiles-amphibians/`, `fish/`, `invertebrates/`, `marine-and-other/`. Each is a creature kit: up to 4 reference photos, up to 3 transparent cutouts (one per pose) and an `info.json` with the facts. |")
w(f"| `vegetation/` | One folder per species under `plants/` and `fungi-and-lichens/`: up to 4 reference photos and `info.json`. No cutouts. |")
w(f"| `features/` | Photos of the built and named features: " + ', '.join(f'`{os.path.basename(k)}/`' for k in sorted(sf) if k.startswith('features')) + '. |')
w(f"| `environment/` | Photos of the setting: " + ', '.join(f'`{os.path.basename(k)}/`' for k in sorted(sf) if k.startswith('environment')) + '. |')
w("| `references/` | The research: behaviour, scale and sourced facts for every species; the place and its features; climate, light, seasons and sound; the source list; the doubts. |")
w("| `manifest.json`, `manifest.csv` | Every image file with species, pose, description, source link, licence and attribution. |")
w("| `CREDITS.md` | The credit line for every image. |\n")
w('### Counts\n')
w('| | |\n|---|---|')
w(f"| Image files | {C['assets']} ({C['species_photos']} species photos, {C['cutouts']} cutouts, {C['site_photos']} site photos) |")
w(f"| Species folders | {C['species_folders']}: " + ', '.join(f"{len(by[g])} {n}" for g, n in GN if by[g]) + ' |')
w(f"| Cutouts | {C['cutouts']} for {C['species_with_cutouts']} of the {C['animal_species']} animal species. Poses: " + ', '.join(f'{k} {v}' for k, v in poses.most_common()) + ' |')
w(f"| Species photos | {C['species_photos']}: {C['species_photos_near']} taken within {NEAR_KM} km of the centre of the sanctuary, {C['species_photos_far']} further away, {C['species_photos_obscured']} with the position hidden by iNaturalist |")
w(f"| Site photos | {C['site_photos']}: {C['site_by_cat'].get('features', 0)} features, {C['site_by_cat'].get('environment', 0)} environment |")
w(f"| Further photos listed by link only | {C['more_links']:,}, in each species `info.json` under `more_openly_licensed_photos`, nearest the site first |")
w(f"| Sourced facts | {C['facts_total']:,} across the research files |")
w(f"| Introduced species | {len(intro)} of the {C['species_folders']} (marked in `info.json`, the manifest and the species index) |")
w(f"| Size | about {C['MB']:.0f} MB |\n")
w('## Creature kits\n')
w(f"The pack is built around one standalone creature per species rather than a pile of photos. Each animal folder holds:\n")
w(f"- **Cutouts**, named `<slug>-cutout-<pose>.webp`: the whole animal on a transparent background, at most 640 px, one per clearly different pose. Each has a `pose` and a `faces` value (`left`, `right`, `front`, `back` or `top`) in `info.json` and the manifest, so a scene can mirror it to face the way it moves. `derived_from` names the photo it was cut from.")
w(f"- **Reference photos** (at most {ST['REF_PX']} px): different views of the animal, for colour, proportion and lighting. The photo each cutout came from is always among them.")
w(f"- **`info.json`**: names, origin (native, endemic or introduced), the photo and cutout lists, links to up to 40 more openly licensed photos, and the research entry with true size, behaviour, habitat zones and animation notes.\n")
if nocut:
    w(f"{len(nocut)} animal species have no cutout because no candidate showed the whole animal cleanly: " + ', '.join(r['common'] for r in nocut) + '.\n')
w('## Introduced species\n')
w(f"The species list is the most recorded species within {NEAR_KM} km of the centre of the valley on iNaturalist, so it includes animals and plants that are not native to New Zealand. They are kept, and marked `\"introduced\": true` in `info.json` and the manifest:\n")
for g, n in GN:
    xs = [r['common'] for r in intro if r['group'] == g]
    if xs: w(f"- {n.capitalize()}: " + ', '.join(xs))
if hyb: w('- Hybrid: ' + ', '.join(r['common'] for r in hyb) + ' (native grey duck crossed with the introduced mallard; `introduced` is null)')
w('')
w(N.get('introduced_note', ''))
w('')
w('## Species that are near the sanctuary but not in it\n')
w(N.get('outside_note', ''))
w('')
if added:
    w('## Species added to the list\n')
    w('The automatic list missed three animals the sanctuary is known for, so they were added: ' + ', '.join(f"{r['common']} (*{r['sci']}*)" for r in added) + '. ' + N.get('added_note', '') + '\n')
if slugfix:
    w('## Folder names\n')
    w('Six slugs in `species.json` lost their Māori letters when they were generated. The folders use readable names instead; `info.json` keeps the original in `species_json_slug`, and `manifest.json` lists the changes under `slug_changes`: ' + ', '.join(f'`{a}` is `{b}`' for a, b in slugfix) + '.\n')
w('## How it is organised\n')
w('**By species.** `references/species-index.md` is the table of all of them, with origin, record count, photos, cutout poses, size and where each is seen.\n')
w('**By place.** `references/place-and-features.md` describes the site, each place a visitor can stand or walk and each built feature, with the photo folders. Location slugs there match the `location` field of the manifest.\n')
w('**Readable summaries.**')
w('- `references/behaviour-and-scale.md`: every species, with size, behaviour, where and when it is seen, and animation notes.')
w('- `references/atmosphere.md`: climate table, water, sky and wind, sun times, the seasonal calendar, sound, visitor conditions.')
w('- `references/research-notes.md`: what is doubtful, missing or contradictory. Read this first.')
w('- `references/sources.md`: every URL cited.')
w('- `references/research/*.json`: the research itself, machine-readable.\n')
w('## Manifest fields\n')
w('Each entry in `manifest.json` (and each row of `manifest.csv`) has:\n')
w('- `file`: path relative to this folder\n- `category` (`wildlife`, `vegetation`, `features`, `environment`), `group` (sub-folder), `kind` (`photo` or `cutout`)\n- `pose` and `faces`, for cutouts\n- `subject`, and `species` (common name, scientific name, iNaturalist taxon id) where it applies, with `introduced`\n- `location`: a location slug, for site photos\n- `taken_near_site` (true, false, or null where iNaturalist hides the position) and `taken_at` (place, coordinates, distance from the site centre, date)\n- `description`\n- `source`, `source_url` (the iNaturalist observation or Wikimedia Commons file page), `original_url` (full resolution)\n- `license`, `license_url`, `attribution`, `author`\n- `width`, `height`, `modifications`, and `derived_from` for cutouts\n- `note`, on the few images with a known problem\n')
w('## Licences\n')
w('- Only CC0, public-domain, CC BY and CC BY-SA material is included. Non-commercial and no-derivatives licences were excluded, so the pack can be used on a public or commercial site.')
w(f"- **Credit is required** for everything except the {cc0} CC0 and public-domain files. The `attribution` field is the credit line; `CREDITS.md` lists them all.")
w(f"- **CC BY-SA is share-alike.** {C['share_alike']} files are CC BY-SA. Anything made from one of them, including a cutout or a composite scene that incorporates it, has to be released under the same licence. If that is a problem for a given scene, filter the manifest to CC0 and CC BY.")
w('- Species photos and cutouts are from iNaturalist (licences as set by each observer; only photos hosted on iNaturalist\'s open-data store were used). Site photos are from Wikimedia Commons (licences as shown on each file page).')
w('- Licence counts: ' + ', '.join(f'{k} {v}' for k, v in sorted(C['by_license'].items(), key=lambda x: -x[1])) + '.\n')
w('## Things to know before using it\n')
for c in N.get('caveats', []): w('- ' + c)
w('')
w('## How it was made\n')
w(f"1. iNaturalist's research-grade records within {NEAR_KM} km of the centre of the valley gave the species list (the most recorded species in each group), plus the three signature animals named above.")
w('2. Researchers gathered sourced facts by topic: birds; other vertebrates; invertebrates; plants and fungi; the place and its features; climate, light and sound.')
w(f"3. Species photos were taken from openly licensed iNaturalist observations, nearest the site first (within {NEAR_KM} km, then within {REGION_KM} km, then anywhere). Plant photos were chosen by eye for variety of view.")
w('4. Cutouts: about 12 candidate photos per animal species (24 for the signature species) went through automatic background removal; the results were laid out on contact sheets and chosen by eye, one per pose.')
w('5. Site photos were found by searching Wikimedia Commons, their licences read from each file page, then viewed and pruned.')
open(PACK + 'README.md', 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('README written', len('\n'.join(L)), 'chars')
