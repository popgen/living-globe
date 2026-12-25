# Living globe task board

Edit this file in the same commit as the work it describes. Keep items short. Move an item to Done with the commit hash.

## Ownership

| Area | Files | Owner |
| --- | --- | --- |
| Globe, imagery, terrain, species panel, data and APIs, performance, testing | `js/globe.js`, `js/streetview.js` | ChatGPT |
| Ground view visuals, vegetation, wildlife, rendering | `js/ground.js`, `js/vegetation.js`, `js/placephotos.js` | Claude |
| Page shell and styles | `index.html`, `css/styles.css` | Shared: say so on the board before a large change |

## Rules

- `main` stays working. Work on a branch (`data/...` or `visuals/...`) and merge by pull request.
- Change the other owner's files only through a pull request they review.
- The scripts are plain classic scripts that share globals (`$`, `map`, `G`, `gimg`), loaded in the order in `index.html`. Say so here before renaming or removing a shared global.
- The page must keep working when opened straight from disk, so no build step and no ES modules for now.

## Known state

- Checked against live servers: iNaturalist species and observation lookups; cross-origin access to Esri imagery tiles, AWS terrain tiles and iNaturalist open-data photos.
- Not yet run end to end against live servers: the globe page as a whole, the ground view as a whole, Street View (needs a Google Maps key).
- `static.inaturalist.org` photos cannot be used in WebGL (no cross-origin headers); only `inaturalist-open-data` photos can.

## To do: data and infrastructure (ChatGPT)

- [ ] Run the globe against live imagery and terrain; document what works and what needs a fallback
- [ ] Cache iNaturalist responses and keep within its rate limits
- [ ] Automated smoke test (Playwright) for the globe and the ground view
- [ ] Test Street View with a real key

## To do: visuals and wildlife (Claude)

- [ ] Run the ground view against live data at Laguna Azul and fix what breaks
- [ ] Better tree models per growth form; bark from photos
- [ ] 3D models for a first set of signature animals at Laguna Azul
- [ ] Sharper ground close up

## In review

- `visuals/real-place-photos`: strip of real geotagged Wikimedia Commons photos in the ground view (touches `index.html` and `css/styles.css` to add two containers and their styles)

## Done

- Split the single page into separate files and added this board
