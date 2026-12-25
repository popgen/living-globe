# Creature rigs

One JSON file per wildlife cutout. A rig names the parts of the still picture (wings, legs, neck, tail) so `js/creature-motion.js` can move them the way that animal moves. The format, a step-by-step guide to rigging a new cutout and the sources for the motion numbers are in `docs/creature-motion.md`.

## Files

- `<cutout id>.json`: the rig, written by hand. The id matches the cutout's `id` in its manifest and the file name.
- `rigs.js`: every rig in one script, generated. A page opened straight from disk cannot `fetch()` JSON, so pages load this file with a `<script>` tag after `js/creature-motion.js`. Do not edit it.

After changing or adding a rig, rebuild the bundle and run the check from the repository root:

```
node tests/creature-motion.cjs --bundle
node tests/creature-motion.cjs
```

The check fails if `rigs.js` does not match the JSON files.

## What is rigged

| Cutout | Model | Behaviours |
| --- | --- | --- |
| `white-peacock` (top view) | butterfly | flutter, glide, rest |
| `white-peacock-2` (side view) | butterfly | rest, flutter, glide |
| `eastern-pondhawk` | dragonfly | perch, hover, dart |
| `black-vulture` | flyer, seen from below | soar, flap |
| `swallow-tailed-kite` | flyer, seen from below | soar |
| `white-ibis-2` | flyer, side view | flap |
| `great-blue-heron` | wader | stand, walk |
| `great-egret` | wader | stand, walk (a wade: the photo has no feet) |
| `white-ibis` | wader | forage, walk, stand |
| `anhinga` | percher | perch, alert |
| `red-winged-blackbird` | percher | perch, alert |
| `alligator` | crocodilian | bask, walk |
| `alligator-2` | crocodilian | bask |
| `red-bellied-cooter` | turtle | bask, hide |
| `brown-anole` | lizard | rest, dart |
| `white-tailed-deer` | quadruped | stand, walk |
| `bolivian-squirrel` | quadruped | stand, bound |
| `oxyrhopus-erdisii` | snake | rest, slither |
| `mountain-viscacha` | quadruped | sit, hop |
| `llama` | quadruped | graze, walk, stand |
| `rufous-collared-sparrow` | percher | perch, hop, peck |
| `american-kestrel` | flyer, seen from below | hover, glide |

The last seven use cutouts from the Machu Picchu pack (`assets/machu-picchu/...`, branch `machu-picchu-assets`). Those pictures are not on this branch, so the demo shows an empty card for them until that branch lands.

Each rig has a `notes` line saying what its photo can and cannot support.
