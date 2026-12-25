# Machu Picchu research and asset pack

Licensed photos, cutouts and sourced facts for building a Machu Picchu experience in Living globe: native wildlife, orchids, cloud-forest vegetation, mist, shifting light and the archaeological features. Prepared 2026-12-24. Nothing here is wired into the app.

## What is in the pack

| Folder | Contents |
|---|---|
| `wildlife/` | One folder per species under `birds/`, `mammals/`, `reptiles-amphibians/`, `invertebrates/`. Each has up to 8 photos, an `info.json` with the facts, and for 44 species a transparent-background cutout. |
| `vegetation/` | One folder per species under `orchids/` and `plants/`, same layout, no cutouts. |
| `environment/` | Photos of `mist-and-cloud/`, `light/` (sunrise, sunset, early morning), `rain-and-rainbows/`, `landscape/`, `cloud-forest/`, and `places/` (the river and town, the forested slope, Machu Picchu Mountain, Mandor). |
| `archaeology/` | Photos by location and feature: guardhouse viewpoint, terraces, main plaza, Temple of the Sun and Royal Tomb, Intihuatana, Sacred Plaza, Temple of the Condor, Sacred Rock, Huayna Picchu, Sun Gate, Inca Bridge, Wiñay Wayna, main gate, quarry, fountains, masonry. |
| `references/` | The research: behaviour, scale and sourced facts for every species, 34 place and feature entries, mist, light and climate, a by-location index, the source list and the doubts. |
| `manifest.json`, `manifest.csv` | Every image file with species, description, source link, licence and attribution. |
| `CREDITS.md` | The credit line for every image. |

### Counts

| | |
|---|---|
| Image files | 787 (743 photos, 44 cutouts) |
| Species folders | 88: 22 birds, 11 mammals, 5 reptiles and amphibians, 13 insects and spiders, 15 orchids, 22 other plants |
| Species with photos | 85. Kalinowski's agouti, pacarana and *Pleurothallis machupicchuensis* have no openly licensed photo on iNaturalist, so their folders hold facts only |
| Species photos | 631, of which 435 were taken within 12 km of the citadel |
| Site photos | 108: 65 archaeology, 43 environment |
| Further photos listed by link only | 1,897, in each species `info.json` under `more_openly_licensed_photos` |
| Sourced facts | 761 across the research files |
| Size | about 84 MB |

## How it is organised

**By species.** Each species folder holds its photos, its cutout if there is one, and `info.json`: names, iNaturalist taxon id, the photo list, links to more openly licensed photos, and the full research entry (status at Machu Picchu, where it is seen, size, appearance, behaviour, season, animation notes, sourced facts, doubts). `references/species-index.md` is the table of all of them.

**By location.** `references/by-location.md` lists, for each of 17 places, what it is, what you see from it, light and alignments, the photo folders, and the species recorded or reported there. The location slugs (for example `inti-punku-sun-gate`) are the same in the research files, the manifest and the `archaeology/` and `environment/places/` folder names.

**Readable summaries.**
- `references/behaviour-and-scale.md`: every species, with size, behaviour, where and when it is seen, and animation notes.
- `references/atmosphere.md`: climate table, mist and cloud, sun times and directions, rain, sound, visitor conditions.
- `references/research-notes.md`: what is doubtful, missing or contradictory. Read this first.
- `references/street-view-coverage.json`: where Google has linked 360° panoramas, for a continuous walk.
- `references/sources.md`: every URL cited.
- `references/research/*.json`: the research itself, machine-readable.

## Manifest fields

Each entry in `manifest.json` (and each row of `manifest.csv`) has:

- `file`: path relative to this folder
- `category`, `group`, `kind` (`photo` or `cutout`)
- `subject`, and `species` (common name, scientific name, iNaturalist taxon id) where it applies
- `location`: a location slug, for site photos
- `taken_near_machu_picchu` and `taken_at` (place, coordinates, date), for species photos
- `description`
- `source`, `source_url` (the iNaturalist observation or Wikimedia Commons file page), `original_url` (full resolution)
- `license`, `license_url`, `attribution`, `author`
- `width`, `height`, `modifications`, and `derived_from` for cutouts
- `note`, on the few photos with a known problem

## Licences

- Only CC0, public-domain, CC BY and CC BY-SA material is included. Non-commercial and no-derivatives licences were excluded, so the pack can be used on a public or commercial site.
- **Credit is required** for everything except CC0 and public-domain items. The `attribution` field is the credit line; `CREDITS.md` lists them all.
- **CC BY-SA is share-alike.** 143 files are CC BY-SA. Anything made from one of them, including a cutout or a composite scene that incorporates it, has to be released under the same licence. If that is a problem for a given scene, filter the manifest to CC0 and CC BY.
- Species photos are from iNaturalist (licences as set by each observer). Site photos are from Wikimedia Commons (licences as shown on each file page; three dual-licensed files are used under their Creative Commons licence).
- Street View imagery is not part of the pack. It is Google's and is shown through the Maps JavaScript API under its terms.

## Things to know before using it

- **Photo quality varies.** These are real field photos chosen by community favourites, not studio shots. Some are distant, at feeders or partly hidden. 196 species photos were taken away from Machu Picchu because too few openly licensed local photos existed: 189 elsewhere in Peru and 7 elsewhere in the species' range. The manifest marks each one.
- **Photos are reduced.** Species photos are at most 1,024 px and site photos at most 1,600 px on the long side. `original_url` points to the full-resolution file.
- **Cutouts are automatic.** They were chosen by eye from small previews. Check edges at full size. Bear, mountain coati, lancehead, toad and army ant have no usable cutout.
- **Some species should not be placed at the citadel:** Andean condor, mountain caracara and *Polylepis* are the main ones. River birds belong on the Urubamba. See `references/research-notes.md`.
- **The research was read through a summarising fetch tool.** Every fact has its source URL; three were re-checked and matched, the rest were not independently verified.
- **Placement inside the citadel is approximate.** Sources rarely say which monument a species was seen at.
- **Not in the pack:** sound recordings, video, 3D models, and photos of *Polylepis*.

## How it was made

1. iNaturalist's research-grade records within 8 km of the citadel gave the species list, taking the most recorded species in each group plus the ones the site is known for.
2. Six researchers gathered sourced facts by topic (birds; mammals, reptiles and amphibians; insects and spiders; orchids; vegetation; places, archaeology and atmosphere).
3. Species photos were taken from openly licensed iNaturalist observations, nearest the citadel first. Site photos were found by searching Wikimedia Commons, then viewed and pruned.
4. Cutouts were made by automatic background removal on the wildlife photos and the best one per species picked by eye.
