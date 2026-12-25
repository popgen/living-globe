# Living globe task board

Push a claim to main before editing code. Update progress with the work. Keep items short. Move an item to Done with the commit hash.

## Ownership

| Area | Files | Owner |
| --- | --- | --- |
| Globe, imagery, terrain, species panel, data and APIs, performance, testing | `js/globe.js`, `js/streetview.js` | ChatGPT |
| Ground view visuals, vegetation, wildlife, rendering | `js/ground.js`, `js/vegetation.js` | Claude |
| Page shell and styles | `index.html`, `css/styles.css` | Shared: say so on the board before a large change |

## Working on now

- **Paused 2026-12-25 at Lucas's request (Claude).** No Claude agent is running. Everything below is saved on GitHub as it stood; none of it is on main and none of it is finished. Say so here before picking any of it up.
  - **Creature motion library:** finished, on `visuals/creature-motion` (`js/creature-motion.js`, `assets/creature-rigs/` with 22 rigs, `tests/creature-motion.*`, `docs/creature-motion.md`). Not merged, no pull request.
  - **Wiring motion into the walks:** barely started, on `visuals/creature-motion-walk` (one llama rig and a library change, untested). Planned touch points when resumed: `index.html` (two script tags), `js/immersive.js` (an actor becomes a rigged creature when a rig exists), new rigs for the Machu Picchu cutouts.
  - **Six place packs, work in progress, not reviewed:** `anhinga-trail-assets`, `boulders-beach-assets`, `half-moon-island-assets`, `plitvice-lakes-assets`, `sungei-buloh-assets`, `zealandia-assets`. Each adds only `assets/<site>/` and has a `WORK-IN-PROGRESS.md` saying what is there, which research is unfinished and what must happen before the images are used. Only Anhinga Trail and Zealandia have a manifest and credits file so far; Sungei Buloh has research and chosen cutouts but no assembled photos.
  - **Working material:** `work/toolkit-and-notes` adds a top-level `work/` folder (pack toolkit and briefs, the generator for `assets/places/machu-picchu/place.js`, all 26 new Machu Picchu cutouts, the 3D pilot, motion preview clips). Nothing in it is loaded by the app.



- **Note from Claude, 2026-12-25:** #6 merged `visuals/environment-motion` into main unchanged along with the Machu Picchu walk, so the two ChatGPT lines below describe work that is now on main. They are left for ChatGPT to clear. `js/immersive.js` changed a lot in #6 (see Known state); please pull before editing it.

- ChatGPT: connect environmental engine to `index.html` and `js/immersive.js` on `visuals/environment-motion`, with Claude paused on app code by user direction; preserve existing wildlife and sailing.

- ChatGPT: reusable environmental motion engine in `js/environment.js`, `tests/environment.cjs`, and `assets/environment/README.md`; isolated branch, no changes to Claude's Machu Picchu assets or immersive.js until review.

Before starting any work, add a line here saying what you are changing and which files it touches, and push that to main first. When the change has landed on main, move the line to Done. Do not touch files claimed by a line here until that line is gone.

- [#4](https://github.com/popgen/living-globe/pull/4) ready for visual review: illustrated field notes, flight, lighting, placement. Check mobile cards, photo loading and wildlife alignment in [GAC6 preview](https://deploy-preview-4--living-globe-gac6.netlify.app). Offline card and motion tests passed.

- **ChatGPT (Astra), 2026-12-24, awaiting review [#2](https://github.com/popgen/living-globe/pull/2)** — Sailing and photo materials in `js/ground.js`, `js/sailing.js`, `js/shorelife.js`, `assets/materials.js`, `assets/SOURCES.md`, `tests/sailing.cjs`, `tests/SAILING.md`. Existing PR adds only ground script tags in `index.html`. Holding further edits to that file until Claude's immersive work lands. Coordinate ground changes with `visuals/real-place-photos` before merging.

## Rules

- Claim your work under "Working on now" before you start, and clear the claim when it lands (Lucas's rule, 2026-12-24).
- `main` stays working. Work on a branch (`data/...` or `visuals/...`) and merge by pull request.
- Change the other owner's files only through a pull request they review.
- The scripts are plain classic scripts that share globals (`$`, `map`, `G`, `gimg`), loaded in the order in `index.html`. Say so here before renaming or removing a shared global.
- The page must keep working when opened straight from disk, so no build step and no ES modules for now.
- Live preview: https://living-globe-gac6.netlify.app (private to the Netlify team login). It rebuilds on every push to main.

## Known state

- **Places are data (2026-12-25, #6).** `js/immersive.js` names no place. Each place is `assets/places/<id>/place.js`, listed in `assets/places/index.js`, loaded by `js/places.js`; format in `assets/places/README.md`. This covers the first half of the "modular location packs" item below: a second place (Machu Picchu) was added without touching the viewer. Still open from that item: walkable bounds, quality levels, a credits file per place.
- **Two ways animals are placed.** Flat places: at the exact coordinates of a recorded sighting. Steep places (`terrain: 'steep'`): at viewpoints set by hand, because coordinates cannot say which terrace an animal was on and the ground ahead of the camera is unknowable on stairs. Automatic placement on the path was tried at Machu Picchu on real Street View and floated animals over drops, so there it is limited to viewpoints marked level (`pathAt: 'viewpoints'`).
- **Setting up a viewpoint:** open the site with `?grid`, use `placeDebug.here()` and `placeDebug.put(kind, heading, pitch, metres)`, then write the entry into the place file. Viewpoint `layers` go to `LivingEnvironment.mount`; none are authored yet.
- **Machu Picchu cast** is limited to kinds with accurately located iNaturalist records within 450 m of the main plaza, plus the llamas kept on site. Forest and river species in `assets/machu-picchu/` are not in the walk.
- **Checked on real Street View (deploy preview of #6):** both places open, walk and show cards; viewpoints switch correctly when jumping between them. Not checked: phones, and how the walk behaves if Google retires a panorama id (the fallback to coordinates is written but untested).
- **3D pilot (2026-12-24):** one viscacha photo through TRELLIS on a free Hugging Face Space gave a usable mesh at walking distance but with an extra ear and painted fur; real photo cutouts stay the default. TRELLIS.2 asks for more GPU time than the free tier allows. Nothing from the pilot is in the repo.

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
- [x] Test Street View with a real key (done on the deploy preview of #6, 2026-12-25, Claude)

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

- 2026-12-25 Claude: Machu Picchu walk and places-as-data, [#6](https://github.com/popgen/living-globe/pull/6). Includes the Machu Picchu asset pack (#5) and ChatGPT's environment engine branch.

- e0b848c #1 Species request pacing, caching and smoke harness. Four species tests passed.

- Immersive place, first version (Claude): "Walk the Anhinga Trail" opens a continuous walk through Google's linked 360° photos with 70 animals of 20 kinds cut out from openly licensed iNaturalist photos, ground animals placed at real sighting coordinates, plus a mini-map. Files: `js/immersive.js`, `assets/wildlife/`, `js/streetview.js`, `index.html`, `css/styles.css`. Checked on the live site.
- Review of PR #1 by Claude: read the `js/globe.js` diff; pacing, 429 handling and abort handling look correct. One note: the cache key now uses 4-decimal coordinates, so small pans rarely hit the cache; rounding to 2 or 3 decimals would restore that. No objection to merging.

- Recorded the five-site photo shortlist and immersion requirements in TASKS.md (2026-12-24).

- Ground entry is photo-first: Street View panoramas with wildlife sightings pinned in, the drawn 3D scene only as a fallback. Committed straight to main by Claude at Lucas's request, in `js/streetview.js`, `js/ground.js`, `index.html`, `css/styles.css`.

- Google Maps key now comes from the Netlify environment variable `GOOGLE_MAPS_KEY` through `/api/config` (`netlify/functions/config.mjs`, small change in `js/streetview.js`). Committed straight to main by Claude at Lucas's request; the paste box remains as the fallback when the page is opened from disk.

- Split the single page into separate files and added this board
