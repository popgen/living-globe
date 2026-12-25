# Working material

Saved 2026-12-25 when work was paused at Lucas's request. Nothing in this folder is loaded by the app. It is here so the work can be picked up
again without the cloud workspace it was made in.

| Folder | What it is |
| --- | --- |
| `packkit/` | The toolkit for building a place pack: the briefs given to research agents (`RESEARCH-BRIEF.md`, `PLACE-BRIEF.md`), the pack specification (`PACK-SPEC.md`), the shared rate limiter for iNaturalist, Wikimedia and CPU-heavy work (`ratelimit.py`), the species survey (`survey_all.py`), earlier scripts kept for reference, and `3D-OPTIONS.md`, a first-pass survey of free tools for turning photos into 3D animals (parts of it are marked not confirmed; see the tested corrections in the task board) |
| `packs/` | The species list and settings each of the six unfinished packs was started from. The packs themselves are on their own branches (`<site>-assets`) |
| `machu-picchu-walk/` | How `assets/places/machu-picchu/place.js` is generated: `make_place.py` (cast table, notes, credits), `add_stars.py` (chosen cutouts), `stations.json` and `stations-report.md` (the twelve hand-set viewpoints and how each distance was judged), and the scripts used for the asset pack |
| `star-cutouts/` | All 26 high-resolution cutouts made for Machu Picchu with their manifest, contact sheet and report. Twenty-one are used by the walk; the rest were left out and the report says why |
| `3d-pilot/` | The one 3D test: a viscacha model generated from one photo with TRELLIS on a free Hugging Face Space (`out/viscacha.glb`), the cutout sent in, the scripts, and the comparison page |
| `motion-preview/` | Preview clips of the creature motion library (the library itself is on `visuals/creature-motion`) |
| `viewer-test/` | A headless check of the walk viewer against a stand-in for Street View (`place_test.js`, needs Playwright) |

Paths inside the scripts point at the cloud workspace (`/home/claude/...`) and need changing to run elsewhere.
