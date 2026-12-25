# Machu Picchu star-animal cutouts: report

Folder: `/home/claude/mp-stars/out/` holds 26 cutouts (`<slug>-<n>.webp`, RGBA, WebP quality 90), `manifest.json`, `sheet.jpg` and this file.
Every cutout comes from an iNaturalist photo whose own licence is CC0, CC BY or CC BY-SA, downloaded at `original` size (iNaturalist caps this at 2048 px) and only ever scaled down.

## What was made

| animal | asked for | delivered | ids |
|---|---|---|---|
| Llama | 6 (2 standing side-on, 2 grazing, 1 lying, 1 walking or three-quarter) | 9 | llama-1..6 are the six asked for (1, 2 standing side-on; 3, 4 grazing; 5 lying; 6 three-quarter view). llama-7 (standing), llama-8 (grazing), llama-9 (lying, facing camera) are extras. |
| Mountain viscacha | 5 | 5 of mine, numbered 2..6 | mountain-viscacha-2 upright facing camera, -3 side view with tail, -4 basking, -5 alert on all fours, -6 upright in profile. Number 1 is left free for the hunched cutout the main session already made from photo 654254 (that photo was not used here). |
| Rufous-collared sparrow | 3 | 4 | -1, -2 face left; -3, -4 face right (-4 is an extra). |
| Blue-and-white swallow | 2 in flight + 1 perched | 3 in flight + 1 perched | -1, -2 flight; -3 perched; -4 flight (extra). |
| American kestrel | 1 perched + 1 hovering or flying | 2 perched + 1 flying | -1 perched; -2 flying (taken at the citadel); -3 perched (extra, taken at the citadel). |
| Inca wren | 2 | 0 | see below |
| Ochoa whorltail iguana | 1 (if time) | 0 | see below |
| Sunburst satyr | 1 (if time) | 1 | sunburst-satyr-1, wings open |

| id | size | pose | faces | licence | km from citadel | photo_id | animal's longest side in the source photo (px) |
|---|---|---|---|---|---|---|---|
| llama-1 | 757x534 | standing | right | cc-by | 0.2 | 672324736 | 1020 |
| llama-2 | 757x739 | standing | left | cc-by | 0.1 | 104315009 | 986 |
| llama-3 | 757x696 | grazing | right | cc-by | 0.5 | 179252339 | 1280 |
| llama-4 | 758x490 | grazing | left | cc-by | 0.1 | 67727270 | 1293 |
| llama-5 | 757x519 | lying | left | cc-by | 469.4 | 622978387 | 1170 |
| llama-6 | 577x758 | standing | left | cc-by | 0.1 | 104315016 | 1279 |
| llama-7 | 719x757 | standing | right | cc-by | 0.1 | 64422167 | 925 |
| llama-8 | 758x515 | grazing | left | cc-by | 6015.4 | 457371525 | 1687 |
| llama-9 | 657x733 | lying | front | cc-by | 0.2 | 344094603 | 733 |
| mountain-viscacha-2 | 330x498 | sitting | front | cc-by | 0.1 | 444149537 | 966 |
| mountain-viscacha-3 | 498x276 | sitting | right | cc-by | 0.1 | 444149609 | 1149 |
| mountain-viscacha-4 | 498x347 | lying | right | cc-by | 0.1 | 466008790 | 1243 |
| mountain-viscacha-5 | 498x426 | standing | right | cc-by | 1.2 | 675040691 | 1404 |
| mountain-viscacha-6 | 283x498 | sitting | left | cc0 | 1658.0 | 339324505 | 761 |
| rufous-collared-sparrow-1 | 318x254 | standing | left | cc-by | 1.3 | 344093822 | 738 |
| rufous-collared-sparrow-2 | 318x254 | standing | left | cc-by | 0.1 | 258524321 | 1102 |
| rufous-collared-sparrow-3 | 318x270 | standing | right | cc-by | 72.4 | 411736591 | 1252 |
| rufous-collared-sparrow-4 | 318x206 | standing | right | cc-by | 0.1 | 313936841 | 748 |
| blue-and-white-swallow-1 | 271x318 | flying | left | cc-by-sa | 2955.5 | 618509395 | 856 |
| blue-and-white-swallow-2 | 318x161 | flying | right | cc0 | 3102.6 | 585515755 | 712 |
| blue-and-white-swallow-3 | 319x187 | perched | right | cc-by | 6.4 | 59358376 | 1071 |
| blue-and-white-swallow-4 | 318x267 | flying | right | cc-by | 102.6 | 341967717 | 478 |
| american-kestrel-1 | 416x373 | perched | left | cc-by | 72.2 | 341496291 | 433 |
| american-kestrel-2 | 418x349 | flying | right | cc0 | 0.0 | 656413048 | 1041 |
| american-kestrel-3 | 417x341 | perched | right | cc-by | 0.1 | 339643673 | 639 |
| sunburst-satyr-1 | 222x258 | perched | left | cc-by | 0.4 | 588674206 | 568 |

## What could not be got

- **Inca wren: nothing delivered.** iNaturalist has only 9 observations of *Pheugopedius eisenmanni* with a CC0, CC BY or CC BY-SA photo licence, at any quality grade, worldwide; 8 of them have photos of 900 px or more. I screened 16 photos (up to 4 per observation), 13 of them at full size. In every one the bird is partly behind bamboo stems, leaves or a vine (it lives inside bamboo thickets), so no photo shows the whole bird. The least bad attempt (photo 563682116, tail crossed by a vine, feet hidden by a leaf) is at `work/wren2/cut/011.png`; it is not in the manifest because it fails the "whole animal visible" rule.
- **Ochoa whorltail iguana: nothing delivered.** 16 candidate photos. The only whole-body side view (photo 317444464) has the tail running out of the left edge of the frame and twigs lying across the tail and feet; the others are cropped by the frame or show only the front half of the animal.
- **Llama walking in profile: not found.** The walking-or-three-quarter slot is filled by a three-quarter view (llama-6). The two walking candidates were rejected: one was shot through fence wires that cross the body, the other (photo 177929025) is strongly backlit, almost a silhouette; that one is kept at `work/llama/cut/133f.png` in case a dark walking llama is still wanted.
- **Kestrel hovering: not found.** The flight cutout (american-kestrel-2) is a banking bird seen from above, not a hover. The hovering candidates were too small, too dark or too noisy.
- **Viscacha sitting hunched:** left to the main session's existing cutout. My hunched candidates either lost the tail in the mask or had a damaged head outline, so none is included.

## Cutouts whose edges or content I am not fully happy with

- **llama-2, llama-6, llama-7:** hooves were hidden by grass, so the legs end in a cut at or just above the feet. Sink the bottom edge a few pixels into the ground or stand them in grass.
- **llama-1:** photographed on a slope; hind feet are about 45 px lower than the front feet, and the front hooves are partly in short grass.
- **llama-3:** a stone touching the head below the right ear was removed with a hand-drawn polygon, so about 35 px of the cheek outline is a straight cut rather than the model's edge. The muzzle, not the hooves, is the lowest point.
- **llama-4:** green spill from the lawn was neutralised along the back; at high zoom a faint olive tint is still visible on the top line. The small transparent hole in the curled tail is real (grass showed through it).
- **llama-5:** a few pale grass blades cross the lower edge.
- **llama-9:** one thin straw across the near knee.
- **mountain-viscacha-4:** it lay behind a stone ledge; the bottom edge is the ledge line, not the belly.
- **mountain-viscacha-5:** hind foot and rump base were behind a rock; the lower-left edge is a diagonal cut.
- **mountain-viscacha-6:** not from Machu Picchu (Tucuman, Argentina, 1658 km), greyer coat. A band of long hanging whiskers that the mask had turned into a solid strip was removed with a hand-drawn polygon along the chest.
- **mountain-viscacha-2:** face in shadow. On -2, -3 and -5 the fine whiskers were dropped by the mask (absent, not blocky); -4 and -6 keep theirs.
- **rufous-collared-sparrow-1:** shot against the sky, plumage a little dark. **-4:** only one foot shows.
- **blue-and-white-swallow-3:** belly rests on the rock, one foot shows. **-4:** motion blur on the wing tip; source bird is only 478 px long.
- **american-kestrel-1:** feet mostly hidden behind the rock edge (two toes show); the bird is only 433 px tall in the source, so it is delivered almost 1:1 and is the softest-edged file. **-2:** slightly soft; the small transparent gap between the tucked feet and the body is real.

## Things a user of the files should know

- Slugs follow the existing pack folder names (`mountain-viscacha`, `rufous-collared-sparrow`, `blue-and-white-swallow`, `american-kestrel`, `sunburst-satyr`), not short names.
- Each file has exactly 2 px of clear margin on every side; longest sides are within the requested ranges (llama 733-758, viscacha 498, small birds 318-319, kestrel 416-418).
- `faces` for flying birds: swallow-2 is seen from directly below and is heading up and to the right; kestrel-2 is seen from above. Both are recorded as "right".
- `manifest.json` has one field beyond the requested ones: `source_px_longest_side`, the animal's longest side in the source photo, as proof that nothing was upscaled.
- `attribution` is the exact string from the iNaturalist API. For the three CC0 photos that string is just "no rights reserved".
- `km_from_citadel` is from the observation's public coordinates. Llamas 5 and 8, viscacha 6, sparrow 3, swallows 1, 2 and 4 and kestrel 1 are not from the Machu Picchu area; each note says so.
- The six llama files first announced as ready were rewritten once afterwards (same pictures, 3 px smaller so the 2 px margin is exact). Use the current files and the current `w`/`h` in the manifest.
- All llamas are flagged captive on iNaturalist (they are domestic). None shows a cage, halter or rope; llama-2 has a yellow ear tag.

## How the cutouts were made

Scripts are in `/home/claude/mp-stars/`: `harvest.py` (search and 500 px screening sheets), `cutlib.py` (crop around the animal, rembg `isnet-general-use` under the shared CPU lock, then: largest component, alpha levels to drop semi-transparent ghost areas, 1-2 px erosion and feather, colour defringe, optional green-spill clamp, exact 2 px trim), `finals.py` (the accepted list with per-cutout settings and notes), `finalize.py` (WebP, manifest, sheet, checks). Raw masks are in `work/<animal>/raw/`, so any cutout can be re-finished without running rembg again. Every delivered file was inspected enlarged on dark, light and magenta backgrounds.
