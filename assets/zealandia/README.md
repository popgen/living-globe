# Zealandia Te Māra a Tāne research and asset pack

Licensed photos, creature cutouts and sourced facts for building a Zealandia experience in Living globe: the fenced valley in Karori, Wellington, its two reservoirs, regenerating native forest, and the birds, reptiles and invertebrates the sanctuary is known for. Prepared 2026-12-24. Nothing here is wired into the app.

## What is in the pack

| Folder | Contents |
|---|---|
| `wildlife/` | One folder per animal species under `birds/`, `mammals/`, `reptiles-amphibians/`, `fish/`, `invertebrates/`, `marine-and-other/`. Each is a creature kit: up to 4 reference photos, up to 3 transparent cutouts (one per pose) and an `info.json` with the facts. |
| `vegetation/` | One folder per species under `plants/` and `fungi-and-lichens/`: up to 4 reference photos and `info.json`. No cutouts. |
| `features/` | Photos of the built and named features: . |
| `environment/` | Photos of the setting: . |
| `references/` | The research: behaviour, scale and sourced facts for every species; the place and its features; climate, light, seasons and sound; the source list; the doubts. |
| `manifest.json`, `manifest.csv` | Every image file with species, pose, description, source link, licence and attribution. |
| `CREDITS.md` | The credit line for every image. |

### Counts

| | |
|---|---|
| Image files | 405 (380 species photos, 25 cutouts, 0 site photos) |
| Species folders | 95: 23 birds, 8 mammals, 9 reptiles and amphibians, 6 fish, 13 insects and spiders, 8 other invertebrates, rays and marine animals, 22 plants, 6 fungi |
| Cutouts | 25 for 11 of the 67 animal species. Poses: standing 5, perched 3, swimming 3, flying 2, front 2, resting 2, sitting 2, rear 1, chick 1, swimming-drake 1, duckling 1, grazing 1, walking 1 |
| Species photos | 380: 323 taken within 3 km of the centre of the sanctuary, 32 further away, 25 with the position hidden by iNaturalist |
| Site photos | 0: 0 features, 0 environment |
| Further photos listed by link only | 3,782, in each species `info.json` under `more_openly_licensed_photos`, nearest the site first |
| Sourced facts | 544 across the research files |
| Introduced species | 23 of the 95 (marked in `info.json`, the manifest and the species index) |
| Size | about 28 MB |

## Creature kits

The pack is built around one standalone creature per species rather than a pile of photos. Each animal folder holds:

- **Cutouts**, named `<slug>-cutout-<pose>.webp`: the whole animal on a transparent background, at most 640 px, one per clearly different pose. Each has a `pose` and a `faces` value (`left`, `right`, `front`, `back` or `top`) in `info.json` and the manifest, so a scene can mirror it to face the way it moves. `derived_from` names the photo it was cut from.
- **Reference photos** (at most 640 px): different views of the animal, for colour, proportion and lighting. The photo each cutout came from is always among them.
- **`info.json`**: names, origin (native, endemic or introduced), the photo and cutout lists, links to up to 40 more openly licensed photos, and the research entry with true size, behaviour, habitat zones and animation notes.

56 animal species have no cutout because no candidate showed the whole animal cleanly: New Zealand Pigeon, Tūī, New Zealand Fantail, New Zealand Bellbird, Whitehead, Stitchbird, Red-crowned Kakariki, Brown Teal, New Zealand Scaup, Little Pied Cormorant, Kelp Gull, Takahē, House Mouse, European Rabbit, Black Rat, Brown Rat, Common Hedgehog, Long-nosed Fur Seal, Common Brushtail Possum, Domestic Cat, New Zealand Grass Skink, Tuatara, Ngahere Gecko, Southern Bell Frog, Southern Brown Tree Frog, Raukawa Gecko, Copper Skink, Green-and-Golden Bell Frog, Wellington Green Gecko, Banded Kōkopu, Twister, Common Triplefin, New Zealand Longfin Eel, Deepwater Burrfish, Olive Rockfish, Wellington Tree Wētā, Yellow Admiral, Knobbled Orbweaver, Buff-tailed Bumble Bee, New Zealand Red Admiral, Common Forest Looper, Australian Common Garden Katydid, Kawakawa looper, Slender owlet moth, Prickly Stick Insect, Black-headed Jumping Spider, Pachyrhamma edwardsii, Cook Strait Giant Wētā, New Zealand peripatus, Garden Snail, Eleven-armed Sea Star, New Zealand Common Cushion Star, Athoracophorus papillatus, Short-tail Stingray, Southern Eagle Ray, New Zealand Mudsnail.

## Introduced species

The species list is the most recorded species within 3 km of the centre of the valley on iNaturalist, so it includes animals and plants that are not native to New Zealand. They are kept, and marked `"introduced": true` in `info.json` and the manifest:

- Birds: Eurasian Blackbird, California Quail, Mallard, Rock Pigeon, House Sparrow
- Mammals: House Mouse, European Rabbit, Black Rat, Brown Rat, Common Hedgehog, Common Brushtail Possum, Domestic Cat
- Reptiles and amphibians: Southern Bell Frog, Southern Brown Tree Frog, Green-and-Golden Bell Frog
- Insects and spiders: Buff-tailed Bumble Bee
- Other invertebrates, rays and marine animals: Garden Snail
- Plants: Old man's beard, Darwin's Barberry, Rio Spiderwort, sycamore maple
- Fungi: Fly Agaric, orange pore fungus
- Hybrid: Pacific Black Duck × Mallard (native grey duck crossed with the introduced mallard; `introduced` is null)



## Species that are near the sanctuary but not in it



## Species added to the list

The automatic list missed three animals the sanctuary is known for, so they were added: Takahē (*Porphyrio hochstetteri*), Wellington Green Gecko (*Naultinus punctatus*), Cook Strait Giant Wētā (*Deinacrida rugosa*). 

## Folder names

Six slugs in `species.json` lost their Māori letters when they were generated. The folders use readable names instead; `info.json` keeps the original in `species_json_slug`, and `manifest.json` lists the changes under `slug_changes`: `t` is `tui`, `banded-k-kopu` is `banded-kokopu`, `wellington-tree-w-t` is `wellington-tree-weta`, `m-hoe` is `mahoe`, `n-kau-palm` is `nikau-palm`, `karam` is `karamu`.

## How it is organised

**By species.** `references/species-index.md` is the table of all of them, with origin, record count, photos, cutout poses, size and where each is seen.

**By place.** `references/place-and-features.md` describes the site, each place a visitor can stand or walk and each built feature, with the photo folders. Location slugs there match the `location` field of the manifest.

**Readable summaries.**
- `references/behaviour-and-scale.md`: every species, with size, behaviour, where and when it is seen, and animation notes.
- `references/atmosphere.md`: climate table, water, sky and wind, sun times, the seasonal calendar, sound, visitor conditions.
- `references/research-notes.md`: what is doubtful, missing or contradictory. Read this first.
- `references/sources.md`: every URL cited.
- `references/research/*.json`: the research itself, machine-readable.

## Manifest fields

Each entry in `manifest.json` (and each row of `manifest.csv`) has:

- `file`: path relative to this folder
- `category` (`wildlife`, `vegetation`, `features`, `environment`), `group` (sub-folder), `kind` (`photo` or `cutout`)
- `pose` and `faces`, for cutouts
- `subject`, and `species` (common name, scientific name, iNaturalist taxon id) where it applies, with `introduced`
- `location`: a location slug, for site photos
- `taken_near_site` (true, false, or null where iNaturalist hides the position) and `taken_at` (place, coordinates, distance from the site centre, date)
- `description`
- `source`, `source_url` (the iNaturalist observation or Wikimedia Commons file page), `original_url` (full resolution)
- `license`, `license_url`, `attribution`, `author`
- `width`, `height`, `modifications`, and `derived_from` for cutouts
- `note`, on the few images with a known problem

## Licences

- Only CC0, public-domain, CC BY and CC BY-SA material is included. Non-commercial and no-derivatives licences were excluded, so the pack can be used on a public or commercial site.
- **Credit is required** for everything except the 37 CC0 and public-domain files. The `attribution` field is the credit line; `CREDITS.md` lists them all.
- **CC BY-SA is share-alike.** 75 files are CC BY-SA. Anything made from one of them, including a cutout or a composite scene that incorporates it, has to be released under the same licence. If that is a problem for a given scene, filter the manifest to CC0 and CC BY.
- Species photos and cutouts are from iNaturalist (licences as set by each observer; only photos hosted on iNaturalist's open-data store were used). Site photos are from Wikimedia Commons (licences as shown on each file page).
- Licence counts: CC BY 4.0 293, CC BY-SA 4.0 75, CC0 1.0 37.

## Things to know before using it


## How it was made

1. iNaturalist's research-grade records within 3 km of the centre of the valley gave the species list (the most recorded species in each group), plus the three signature animals named above.
2. Researchers gathered sourced facts by topic: birds; other vertebrates; invertebrates; plants and fungi; the place and its features; climate, light and sound.
3. Species photos were taken from openly licensed iNaturalist observations, nearest the site first (within 3 km, then within 150 km, then anywhere). Plant photos were chosen by eye for variety of view.
4. Cutouts: about 12 candidate photos per animal species (24 for the signature species) went through automatic background removal; the results were laid out on contact sheets and chosen by eye, one per pose.
5. Site photos were found by searching Wikimedia Commons, their licences read from each file page, then viewed and pruned.
