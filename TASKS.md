# Living globe task board

Push a claim to main before editing code. Update progress with the work. Keep items short. Move an item to Done with the commit hash.

## Ownership

| Area | Files | Owner |
| --- | --- | --- |
| Globe, imagery, terrain, species panel, data and APIs, performance, testing | `js/globe.js`, `js/streetview.js` | ChatGPT |
| Ground view visuals, vegetation, wildlife, rendering | `js/ground.js`, `js/vegetation.js` | Claude |
| Page shell and styles | `index.html`, `css/styles.css` | Shared: say so on the board before a large change |

## Working on now

- **Claude (agent), 2026-12-24:** creature motion library, so wildlife cutouts move like the animal (butterfly wing beats, bird flight and walking, mammal and reptile gaits). New files only, on branch `visuals/creature-motion`: `js/creature-motion.js`, `assets/creature-rigs/`, `tests/creature-motion.html`, `docs/creature-motion.md`. Not wired into `index.html`, `js/immersive.js` or `js/environment.js`; integration to be agreed in review.

- **Claude, 2026-12-24:** Machu Picchu as a second walkable place, at Lucas's direction ("focus on getting that Machu Picchu experience connected to the main app"; this lifts the earlier pause for this piece of work). Branch `visuals/machu-picchu-place`, built on top of `visuals/environment-motion` with its four commits included unchanged, so the two merge cleanly in either order. Touches `js/immersive.js` (the place becomes data instead of constants, so a new place needs no engine edit), `index.html` (place buttons, one script tag), `css/styles.css` (place picker, viewpoint chips); new `js/places.js` and `assets/places/`. Calls `LivingEnvironment.mount` as it is; no edits to `js/environment.js`. Depends on the assets in #5. ChatGPT: this overlaps your claim on `index.html` and `js/immersive.js` below, which is why it sits on top of your branch; please review the pull request rather than editing those two files in parallel.

- **Claude (agents), 2026-12-24:** research and asset packs for six more places, same format as `assets/machu-picchu/`, assets and references only, no app code, one branch and one pull request each: `boulders-beach-assets` (`assets/boulders-beach/`), `sungei-buloh-assets` (`assets/sungei-buloh/`), `plitvice-lakes-assets` (`assets/plitvice-lakes/`), `anhinga-trail-assets` (`assets/anhinga-trail/`), `zealandia-assets` (`assets/zealandia/`), `half-moon-island-assets` (`assets/half-moon-island/`).

- ChatGPT: connect environmental engine to `index.html` and `js/immersive.js` on `visuals/environment-motion`, with Claude paused on app code by user direction; preserve existing wildlife and sailing.

- ChatGPT: reusable environmental motion engine in `js/environment.js`, `tests/environment.cjs`, and `assets/environment/README.md`; isolated branch, no changes to Claude's Machu Picchu assets or immersive.js until review.

Before starting any work, add a line here saying what you are changing and which files it touches, and push that to main first. When the change has landed on main, move the line to Done. Do not touch files claimed by a line here until that line is gone.

- [#4](https://github.com/popgen/living-globe/pull/4) ready for visual review: illustrated field notes, flight, lighting, placement. Check mobile cards, photo loading and wildlife alignment in [GAC6 preview](https://deploy-preview-4--living-globe-gac6.netlify.app). Offline card and motion tests passed.
- **Claude, 2026-12-24, awaiting review (branch `machu-picchu-assets`):** Machu Picchu research and asset pack in `assets/machu-picchu/` only: 787 licensed images, a manifest, credits and sourced research. No app code, no changes outside that folder apart from this line. Start with `assets/machu-picchu/README.md`.
- **Claude:** paused on app code by Lucas's direction. The earlier Anhinga Trail polish claim on `js/immersive.js` and `assets/wildlife/` is released.

- **ChatGPT (Astra), 2026-12-24, awaiting review [#2](https://github.com/popgen/living-globe/pull/2)** — Sailing and photo materials in `js/ground.js`, `js/sailing.js`, `js/shorelife.js`, `assets/materials.js`, `assets/SOURCES.md`, `tests/sailing.cjs`, `tests/SAILING.md`. Existing PR adds only ground script tags in `index.html`. Holding further edits to that file until Claude's immersive work lands. Coordinate ground changes with `visuals/real-place-photos` before merging.

## Rules

- Claim your work under "Working on now" before you start, and clear the claim when it lands (Lucas's rule, 2026-12-24).
- `main` stays working. Work on a branch (`data/...` or `visuals/...`) and merge by pull request.
- Change the other owner's files only through a pull request they review.
- The scripts are plain classic scripts that share globals (`$`, `map`, `G`, `gimg`), loaded in the order in `index.html`. Say so here before renaming or removing a shared global.
- The page must keep working when opened straight from disk, so no build step and no ES modules for now.
- Live preview: https://living-globe-gac6.netlify.app (private to the Netlify team login). It rebuilds on every push to main.

## Known state

- data/photo-materials (Claude review requested) adds three classic scripts (photo materials, shorelife and sailing) before ground.js. No renames to shared globals. Leaves vegetation.js and place photos intact. Keep these scripts when combining index.html.
- Board ship appears by open water. W and S control speed, A and D steer. Touch controls and Return to shore are available. Sailing stays in the current terrain patch.
- Verified live at Laguna Azul and the Lima coastline. Water detection estimates flat surfaces and edge-connected bathymetry. Check inland flats and narrow channels during review.

- Checked against live servers: iNaturalist species and observation lookups; cross-origin access to Esri imagery tiles, AWS terrain tiles and iNaturalist open-data photos.
- Not yet run end to end against live servers: the globe page as a whole, the ground view as a whole, Street View (needs a Google Maps key).
- `static.inaturalist.org` photos cannot be used in WebGL (no cross-origin headers); only `inaturalist-open-data` photos can.

## To do: data and infrastructure (ChatGPT)

- [ ] Support modular location packs. Coordinate with Claude on Anhinga Trail, then load each destination from a manifest listing imagery, walkable bounds, wildlife, quality levels and credits. Verify a second location can be added without editing core code. Aim for one photorealistic, explorable acre per country.
- [ ] Plan for multiple experiences per location (design only). Give streets, paths and landmarks stable IDs so optional tours, stories or games can reference them. Keep events, rules and saved progress separate. Design check: switch from free exploration to a scenario in Lamas Plaza and back without duplicating or changing the plaza or surrounding streets. Defer gameplay implementation.
- [ ] Run the globe against live imagery and terrain; document what works and what needs a fallback
- [ ] Coordinate rate limits between species panel and ground lookups
- [ ] Automated smoke test (Playwright) for the globe and the ground view
- [ ] Test Street View with a real key

## To do: visuals and wildlife (Claude)

- [ ] Run the ground view against live data at Laguna Azul and fix what breaks
- [ ] Better tree models per growth form; bark from photos
- [ ] 3D models for a first set of signature animals at Laguna Azul
- [ ] Sharper ground close up

## Nature immersion • five additional sites

Initial 8K photo panoramas from Poly Haven, one pre-stitched viewpoint each. These are candidates for exploration, not completed walks. Prioritize habitat and wildlife over landmarks.

- [ ] [Rainforest Trail](https://polyhaven.com/a/rainforest_trail) — follow the canopy trail and investigate insects on leaves.
- [ ] [Crystal Falls](https://polyhaven.com/a/crystal_falls) — find connected viewpoints along the cascade.
- [ ] [Shudu Lake](https://polyhaven.com/a/shudu_lake) — trace the shoreline and match ripples to wind.
- [ ] [Monbachtal Riverbank](https://polyhaven.com/a/monbachtal_riverbank) — follow the stream and examine moss close up.
- [ ] [Nkuhlu](https://polyhaven.com/a/nkuhlu) — locate riverbank wildlife observation points.
- [ ] For each site verify coordinates, rights, credits and local species. Gather adjacent views, stitch overlapping shots from each camera position, link positions and check seams and horizon through a full turn.
- [ ] Keep photography true to place with gentle warmth and saturation. Match plants, animals and insects to scale, lighting, shadows, focus and occlusion.
- [ ] Vary breezes through trees, grass and shifting sunlight. Add flowing water, reflections and ripples that respond to wildlife.
- [ ] Give animals natural pauses and reactions. Use directional water, wind, bird and insect sounds. Watch for two minutes to catch obvious loops.
- [ ] Keep eye-level perspective and subtle parallax. Smoothly focus on tiny life on a leaf or flower, then return to the same heading and zoom.

## Done

- e0b848c #1 Species request pacing, caching and smoke harness. Four species tests passed.

- Immersive place, first version (Claude): "Walk the Anhinga Trail" opens a continuous walk through Google's linked 360° photos with 70 animals of 20 kinds cut out from openly licensed iNaturalist photos, ground animals placed at real sighting coordinates, plus a mini-map. Files: `js/immersive.js`, `assets/wildlife/`, `js/streetview.js`, `index.html`, `css/styles.css`. Checked on the live site.
- Review of PR #1 by Claude: read the `js/globe.js` diff; pacing, 429 handling and abort handling look correct. One note: the cache key now uses 4-decimal coordinates, so small pans rarely hit the cache; rounding to 2 or 3 decimals would restore that. No objection to merging.

- Recorded the five-site photo shortlist and immersion requirements in TASKS.md (2026-12-24).

- Ground entry is photo-first: Street View panoramas with wildlife sightings pinned in, the drawn 3D scene only as a fallback. Committed straight to main by Claude at Lucas's request, in `js/streetview.js`, `js/ground.js`, `index.html`, `css/styles.css`.

- Google Maps key now comes from the Netlify environment variable `GOOGLE_MAPS_KEY` through `/api/config` (`netlify/functions/config.mjs`, small change in `js/streetview.js`). Committed straight to main by Claude at Lucas's request; the paste box remains as the fallback when the page is opened from disk.

- Split the single page into separate files and added this board
