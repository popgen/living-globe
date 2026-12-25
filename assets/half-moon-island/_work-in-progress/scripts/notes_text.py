"""Hand-written text for the pack: README and the head of research-notes.md. Numbers come from the stats computed by hmi_finalize.py."""
import os, collections
EXTRA_RESEARCH_FILES = []     # (source path, name in references/research/)
EXTRA_BEHAVIOUR = []          # (file stem in references/research, title)
exec(open(os.path.join(os.path.dirname(__file__), 'notes_head.py')).read())

def readme(st, rows, assets):
    g = st['by_group']; n = lambda k: g.get(k, 0)
    site = [a for a in assets if a['kind'] == 'photo' and a['source'] == 'Wikimedia Commons']
    folders = collections.OrderedDict()
    for a in sorted(site, key=lambda a: a['file']):
        folders.setdefault(os.path.dirname(a['file']), [a['subject'], 0]); folders[os.path.dirname(a['file'])][1] += 1
    chin = [r for r in rows if r['slug'] == 'chinstrap-penguin'][0]
    lines = []
    lines.append(f"""# Half Moon Island research and asset pack

Licensed photos, cutouts and sourced facts for building a Half Moon Island experience in Living globe: a small crescent-shaped island in the South Shetland Islands, Antarctica (62.594° S, 59.9° W), with a chinstrap penguin colony, seals on cobble beaches, a wooden boat wreck, the Argentine Cámara Station and a view across the strait to the glaciers of Livingston Island. Prepared {('2026-12-24 to 2026-12-25')}. Nothing here is wired into the app.

## What is in the pack

| Folder | Contents |
|---|---|
| `wildlife/` | One folder per animal under `birds/`, `mammals/`, `fish/`, `invertebrates/`, `marine-and-other/`. Each has up to 4 reference photos, up to 3 transparent cutouts in different poses (the chinstrap penguin has {len(chin['cutouts'])}), and an `info.json` with the facts and links to more photos. |
| `vegetation/` | One folder per species under `plants/` (hairgrass, pearlwort, mosses, a land alga) and `fungi-and-lichens/` (lichens and seaweeds). Up to 4 reference photos each, no cutouts. |
| `features/` | Photos taken on the island of the things a visitor walks among: {', '.join('`' + f.split('/')[1] + '/`' for f in folders if f.startswith('features/'))}. |
| `environment/` | Photos taken on or beside the island of the setting: {', '.join('`' + f.split('/')[1] + '/`' for f in folders if f.startswith('environment/'))}. |
| `references/` | The research: behaviour, scale and sourced facts for each species, the place and its features, light, weather, ice, season and sound, the source list and the doubts. |
| `manifest.json`, `manifest.csv` | Every image file with species, pose and facing for cutouts, where and when it was taken, source link, licence and attribution. |
| `CREDITS.md` | The credit line for every image. |

### Counts

| | |
|---|---|
| Image files | {st['assets']} ({st['species_photos'] + st['site_photos']} photos, {st['cutouts']} cutouts) |
| Species folders | {st['species_folders']}: {n('wildlife/birds')} birds, {n('wildlife/mammals')} mammals, {n('wildlife/fish')} fish, {n('wildlife/invertebrates')} land invertebrate, {n('wildlife/marine-and-other')} marine invertebrates, {n('vegetation/plants')} plants, mosses and land algae, {n('vegetation/fungi-and-lichens')} lichens and seaweeds |
| Species with photos | {st['species_with_photos']}. {NO_PHOTO_TEXT} |
| Species reference photos | {st['species_photos']}: {st['near']} taken on or within 6 km of the island, {st['region']} elsewhere in the South Shetlands and Antarctic Peninsula (within 400 km), {st['world']} elsewhere in the species' range |
| Cutouts | {st['cutouts']} of {st['species_with_cutouts']} animal species; {st['cutouts_near']} were cut from photos taken on or beside the island |
| Site photos | {st['site_photos']}: {st['features']} features, {st['environment']} environment, all taken on or beside Half Moon Island |
| Further photos listed by link only | {st['more_links']:,}, in each species `info.json` under `more_openly_licensed_photos`, nearest the island first |
| Sourced facts | {st['facts_total']:,} across the research files |
| Size | about {st['MB']:.0f} MB |

## Creature kits, not photo piles

Each animal is meant to become one standalone creature that can be lit, shadowed and animated, so its folder is small: a few reference photos showing it from different sides, and cutouts in clearly different poses. Cutout files are named `<species>-cutout-<pose>.webp` (longest side at most 640 px, transparent background). `info.json` and the manifest record, for each cutout, the pose, which way the animal faces (`left`, `right` or `front`), and the photo it was cut from.

The chinstrap penguin, the island's signature animal, has the most: {', '.join(p for p, f in chin['cutouts'])}.

Site photos (`features/` and `environment/`) are at most 1,400 px on the long side; reference photos at most 800 px. `original_url` in the manifest points to the full-resolution file.

## How it is organised

**By species.** Each species folder holds its photos, its cutouts if it is an animal, and `info.json`: names, iNaturalist taxon id, the photo and cutout lists with where each was taken, up to 40 links to further openly licensed photos, and the full research entry (status at the island, where it is seen, size, appearance, behaviour, season, animation notes, sourced facts, doubts). `references/species-index.md` is the table of all of them.

**By place.** `references/place-and-features.md` lists the site overview, each place a visitor can stand and each notable feature, with the photo folders that show them. Site photos carry a `location` slug in the manifest that matches `references/research/place.json` where one applies.

**Readable summaries.**
- `references/behaviour-and-scale.md`: every species, with size, behaviour, where and when it is seen, and animation notes.
- `references/atmosphere.md`: climate, sea and ice, sky and weather, sun and light, the seasonal calendar, sound, visitor rules.
- `references/research-notes.md`: what is doubtful, missing or contradictory. Read this first.
- `references/sources.md`: every URL cited.
- `references/research/*.json`: the research itself, machine-readable.

### Site photo folders

| Folder | Photos | What they show |
|---|---|---|
""" + ''.join(f"| `{f}/` | {v[1]} | {v[0]} |\n" for f, v in folders.items()) + f"""
## Manifest fields

Each entry in `manifest.json` (and each row of `manifest.csv`) has:

- `file`: path relative to this folder
- `category` (`wildlife`, `vegetation`, `features`, `environment`), `group`, `kind` (`photo` or `cutout`)
- `pose` and `faces`, for cutouts
- `subject`, and `species` (common name, scientific name, iNaturalist taxon id) where it applies
- `location`: a location slug, for site photos
- `taken_near_site` (true if photographed on or within 6 km of the island), `taken_scope` (`near`, `region`, `world`) and `taken_at` (place, coordinates, distance from the island, date)
- `description`
- `source`, `source_url` (the iNaturalist observation or Wikimedia Commons file page), `original_url` (full resolution)
- `license`, `license_url`, `attribution`, `author`
- `width`, `height`, `modifications`, and `derived_from` for cutouts
- `note`, on the images with a known problem

## Licences

- Only CC0, public-domain, CC BY and CC BY-SA material is included. Non-commercial and no-derivatives licences were excluded, so the pack can be used on a public or commercial site.
- **Credit is required** for everything except CC0 and public-domain items. The `attribution` field is the credit line; `CREDITS.md` lists them all.
- **CC BY-SA is share-alike.** {st['sa']} files are CC BY-SA. Anything made from one of them, including a cutout or a composite scene that incorporates it, has to be released under the same licence. If that is a problem for a given scene, filter the manifest to CC0 and CC BY.
- Species photos are from iNaturalist (licences as set by each observer, only photos hosted on iNaturalist's open-data store). Site photos are from Wikimedia Commons (licences as shown on each file page).

## Things to know before using it

""" + THINGS_TO_KNOW.strip() + """

## How it was made

1. The species list came from research-grade iNaturalist records within 6 km of the island (about 900 records in all), taking the most recorded species in each group. """ + ADDED_TEXT + """
2. Researchers gathered sourced facts by topic (birds; mammals and fish; invertebrates; plants, lichens and seaweeds; the place; atmosphere).
3. Species photos were taken from openly licensed iNaturalist observations: first within 6 km of the island, then within 400 km (the South Shetlands and Antarctic Peninsula), then anywhere in the species' range. Previews of the leading candidates were laid out on contact sheets and the reference photos chosen by eye for variety of view.
4. Cutouts: about ten candidate photos per animal were put through automatic background removal, laid out on contact sheets and the best one per pose chosen by eye; the chosen ones were then remade from the full-resolution originals and checked again.
5. Site photos came from the Wikimedia Commons categories for Half Moon Island, its beaches, its animals and Cámara Station. Each was viewed, described and filed by what it actually shows.
""")
    return ''.join(lines)
