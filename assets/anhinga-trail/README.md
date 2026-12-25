# Anhinga Trail research and asset pack

Licensed photos, creature cutouts and sourced facts for the Anhinga Trail at Royal Palm, Everglades National Park, Florida (25.3823, -80.6094): the paved path and boardwalk over Taylor Slough, its alligators, anhingas, herons, turtles, fish and insects, the plants of the slough and of the neighbouring hammock, and the water, sky and seasons. Prepared 2026-12-25. Nothing here is wired into the app; the 30 cutouts already live in `assets/wildlife/` are untouched.

This pack follows the "creature kit" idea: a few reference photos per species and up to three clean cutouts in clearly different poses, so each animal can be rebuilt as one standalone creature that is lit, shadowed and animated, with links (not files) to many more openly licensed photos.

## What is in the pack

| Folder | Contents |
|---|---|
| `wildlife/` | One folder per animal under `birds/`, `mammals/`, `reptiles-amphibians/`, `fish/`, `invertebrates/`, `marine-and-other/`. Each has up to 4 reference photos, up to 3 transparent cutouts named `<slug>-cutout-<pose>.webp`, and `info.json`. |
| `vegetation/` | One folder per species under `plants/` and `fungi-and-lichens/`: up to 4 reference photos and `info.json`, no cutouts. |
| `features/` | Site photos of built and named places: `anhinga-trail-boardwalk/`, `anhinga-trail-paved-path/`, `royal-palm-visitor-center/`, `history/`. |
| `environment/` | Site photos of water, marsh, sky and light: `slough-and-pond/`, `water-levels/`, `sawgrass-marsh/`, `sky-and-storms/`, `light-and-night/`, `thickets-and-water-plants/`. |
| `references/` | The research: behaviour, scale and sourced facts for every species, the places and features, climate, water, light, seasons and sound, the source list and the doubts. |
| `manifest.json`, `manifest.csv` | Every image file with species, pose, where and when it was taken, source link, licence and attribution. |
| `CREDITS.md` | The credit line for every image. |

### Counts

| | |
|---|---|
| Image files | 395 (378 photos, 17 cutouts) |
| Species folders | 92: 22 birds, 8 mammals, 8 reptiles and amphibians, 6 fish, 12 insects, 8 snails and millipedes, 22 plants, 6 fungi and lichens |
| Species reference photos | 368, of which 271 were taken within 4 km of the trail, 80 elsewhere within 120 km and 17 further away |
| Cutouts | 17 for 10 of 64 animal species; poses: standing 4, walking 3, flying 3, perched 2, swimming 2, wings-spread 1, foraging 1, swimming-from-above 1 |
| Site photos | 10: 4 features, 6 environment |
| Further photos listed by link only | 3680, in each species `info.json` under `more_openly_licensed_photos`, nearest the trail first |
| Sourced facts | 168 across the research files (animals_invertebrates 99, place 69) |
| Size | about 28.8 MB |

## How it is organised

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

## Licences

- Only CC0, public-domain, CC BY and CC BY-SA material is included. Non-commercial and no-derivatives licences were excluded, so the pack can be used on a public or commercial site.
- **Credit is required** for everything except CC0 and public-domain items. The `attribution` field is the credit line; `CREDITS.md` lists them all.
- **CC BY-SA is share-alike.** 60 files are CC BY-SA. Anything made from one of them, including a cutout or a composite scene that incorporates it, has to be released under the same licence. If that is a problem for a given scene, filter the manifest to CC0, public domain and CC BY.
- Species photos are from iNaturalist (licences as set by each observer; only files hosted on inaturalist-open-data). Site photos are from Wikimedia Commons (licences as shown on each file page; many are National Park Service photos in the public domain).
- Street View imagery is not part of the pack.

## Things to know before using it



Animals with no usable cutout: Palm Warbler, Tricolored Heron, American Crow, Red-shouldered Hawk, Swallow-tailed Kite, Little Blue Heron, Red-winged Blackbird, Eastern Phoebe, Turkey Vulture, Gray Catbird, Northern Mockingbird, American Coot, Ring-necked Duck, White-tailed Deer, American Black Bear, Coyote, Hispid Cotton Rat, Eastern Gray Squirrel, Common Raccoon, Mexican Free-tailed Bat, North American Least Shrew, American Alligator, Florida Red-bellied Cooter, Brown Anole, Florida Softshell Turtle, Southern Toad, Peters's Rock Agama, Florida Cottonmouth, Green Anole, Mayan Cichlid, Florida Bass, Blue Tilapia, Butterfly Peacock Bass, Spotted Tilapia, Eastern Lubber Grasshopper, Halloween Pennant, White Peacock, Eastern Pondhawk, Blue Dasher, Rambur's Forktail, Four-spotted Pennant, Zebra Longwing, Atala, Viceroy, Eastern Amberwing, Julia Heliconian, Florida Tree Snail, Banded Tree Snail, Bumblebee Millipede, Florida Ivory Millipede, Cuban Brown Snail, Greenhouse Millipede, Miniature Awlsnail, Rhinotus purpureus.

Research files that were not delivered in time: `birds.json`, `animals_vertebrates.json`, `plants.json`, `atmosphere.json`.

## How it was made

1. The species list is the most recorded species in each group among research-grade iNaturalist observations within 4 km of the trail (`species.json`, 92 species).
2. For each species, openly licensed iNaturalist photos were listed nearest the trail first (4 km, then 120 km, then anywhere). The lead looked at contact sheets of the candidates and chose the reference photos for variety of view.
3. Cutouts were made by automatic background removal (rembg, isnet-general-use) on candidate photos chosen by eye for showing the whole animal side-on, then picked from contact sheets, one per clearly different pose. 4 cutouts are the ones already live in the app, copied with their credits; the others are new.
4. Site photos were found in Wikimedia Commons categories for the Anhinga Trail, Royal Palm and Everglades National Park, checked on each file page for licence and author, viewed and pruned.
5. Researchers gathered sourced facts by topic (birds; other vertebrates; invertebrates; plants and fungi; the place; atmosphere). Every fact carries its source URL.
