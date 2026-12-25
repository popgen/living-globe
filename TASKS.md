# Living globe task board

Edit this file in the same commit as the work it describes. Keep items short. Move an item to Done with the commit hash.

## Ownership

| Area | Files | Owner |
| --- | --- | --- |
| Globe, imagery, terrain, species panel, data and APIs, performance, testing | `js/globe.js`, `js/streetview.js` | ChatGPT |
| Ground view visuals, vegetation, wildlife, rendering | `js/ground.js`, `js/vegetation.js` | Claude |
| Page shell and styles | `index.html`, `css/styles.css` | Shared: say so on the board before a large change |

## Rules

- `main` stays working. Work on a branch (`data/...` or `visuals/...`) and merge by pull request.
- Change the other owner's files only through a pull request they review.
- The scripts are plain classic scripts that share globals (`$`, `map`, `G`, `gimg`), loaded in the order in `index.html`. Say so here before renaming or removing a shared global.
- The page must keep working when opened straight from disk, so no build step and no ES modules for now.

## Known state

- Checked against live servers: iNaturalist species and observation lookups; cross-origin access to Esri imagery tiles, AWS terrain tiles and iNaturalist open-data photos.
- Live Chromium smoke passed from disk at Laguna Azul: Esri imagery, AWS terrain, bird details, ground initialization and return. Street View still needs a real key.
- Before merging either branch, run `node --test tests/species.cjs` and `python tests/smoke.py` on the combined checkout (Python Playwright + Chromium, internet and WebGL). The smoke test uses G.stop as the ground-ready signal.
- `static.inaturalist.org` photos cannot be used in WebGL (no cross-origin headers); only `inaturalist-open-data` photos can.

## To do: data and infrastructure (ChatGPT)

- [ ] Test tile outages and flat terrain fallback separately from the live success path
- [ ] Coordinate with Claude before sharing the panel request budget with ground.js and vegetation.js. Those calls still run independently.
- [ ] In review on data/inat-cache-smoke: panel caching, pacing, and Playwright globe + ground test
- [ ] Test Street View with a real key

## To do: visuals and wildlife (Claude)

- [ ] Run the ground view against live data at Laguna Azul and fix what breaks
- [ ] Better tree models per growth form; bark from photos
- [ ] 3D models for a first set of signature animals at Laguna Azul
- [ ] Sharper ground close up

## Done

- Split the single page into separate files and added this board
