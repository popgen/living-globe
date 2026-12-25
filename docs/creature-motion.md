# Creature motion

`js/creature-motion.js` turns one still wildlife cutout into an animal that moves like its kind: a butterfly's wings beat, a heron walks with planted feet and a bobbing head, an alligator high-walks with a swinging tail, a vulture soars with flexing wingtips. It uses no video and no image or video model. Each animal is one picture plus a small hand-written rig.

It is a plain classic script with no dependencies and no build step. It defines one global, `CreatureMotion`, and works in a page opened straight from disk.

- Demo and visual test: open `tests/creature-motion.html`.
- Headless check: `node tests/creature-motion.cjs`.
- Rigs: `assets/creature-rigs/*.json`, bundled into `assets/creature-rigs/rigs.js`.

It is not wired into the app yet. The last section proposes how.

## Quick start

```html
<script src="js/creature-motion.js"></script>
<script src="assets/creature-rigs/rigs.js"></script>
<script>
  const heron = CreatureMotion.create({
    image: 'assets/wildlife/great-blue-heron.webp',
    rig: 'great-blue-heron',          // an id from rigs.js, a rig object, or a URL to a rig JSON file
    width: 308, height: 251,           // the box, in CSS pixels
    shadow: {type: 'cast'},            // optional ground shadow
    light: 'evening'                   // optional: 'morning', 'noon', 'evening', 'overcast', or an object
  });
  stage.append(heron.el);
  function frame(ms) {
    heron.update(ms / 1000, {behaviour: 'walk', speed: 1, facing: 1});
    x += heron.speed * pixelsPerMetre * dt;      // carry it along at the speed its legs imply
    heron.el.style.transform = `translate(${x}px, ${y}px)`;
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
</script>
```

## API

`CreatureMotion.create(options)` returns a creature at once; it starts drawing when its picture and rig have loaded.

| Option | Meaning |
| --- | --- |
| `image` | URL or a loaded `HTMLImageElement`. |
| `rig` | Rig id registered by `rigs.js`, a rig object, a URL ending in `.json` (fetched; needs http), or nothing. With no rig the plain picture is drawn. |
| `width`, `height` | Box size in CSS pixels. Same aspect as the picture. |
| `seed` | Number. Two animals with different seeds do not move in step. |
| `light` | Preset name or `{from, elevation, front, color, strength, rim}` (see Light and shadow). |
| `shadow` | `true`, `{type: 'cast'}` or `{type: 'blob'}`, with optional `opacity`. |
| `params` | Overrides for the model's motion numbers, for this animal only. |
| `debug` | Draw mesh, bones, pivots and reach targets. |
| `crossOrigin` | Passed to the image when it is loaded by URL. |

The creature:

| Member | Meaning |
| --- | --- |
| `el` | A `<div>` to place. It holds a canvas that is larger than the box so wings and shadows are not clipped. Set `transform`, `zIndex`, `display`, `filter` and click handlers on `el` as the app does for its `<img>` cutouts today. |
| `update(t, state)` | Draw the frame for time `t` in seconds. `state` is `{behaviour, speed, facing, phase, params, debug}`. `behaviour` is one of `creature.behaviours`; a change is blended over about a quarter of a second. `speed` scales the natural pace (1 is typical, 0 stops the gait). `facing` is 1 to face right on screen, -1 to face left; pictures marked `faces: "front"` are never mirrored. `phase` offsets the cycles when the creature is created. |
| `setSize(w, h)` | Change the box size. Call this instead of setting width and height styles. The backing canvas is only reallocated when the size has changed a good deal. |
| `setLight(light)`, `shadow`, `debug` | Change at any time. |
| `speed` | Ground speed in metres per second that the current motion implies (0 for fliers, which the host steers). Move the element by this and stance feet stay planted. |
| `travel` | Metres covered so far. |
| `behaviours` | The behaviours this rig offers. |
| `ready` | Promise that settles when loading has finished. `loaded` and `failed` say how. |
| `destroy()` | Remove the element and free the canvas. |

Other entry points: `CreatureMotion.define(rigs)` registers rigs (this is what `rigs.js` calls), `CreatureMotion.rigs` and `.models` hold what is registered, `CreatureMotion.lights` holds the light presets, `CreatureMotion.autoRig(image, meta)` makes a first-guess rig (below).

## How it works

1. **Parts.** A rig lists named parts of the picture. Each part is an outline (`poly`) or a `chain` of points with a width. At load the picture is cut into one sprite per part, shared by every instance of that animal. The first part is the root and normally takes everything the other parts do not claim.
2. **Joints without gaps.** A part is cut slightly larger than its outline with a soft edge, and a disc of the parent's pixels is kept at the part's pivot, so a turning joint shows the parent beneath, not a hole. Where a part lies over the body (a thigh, a folded wing), `cut` can limit what is removed from the parent so the body keeps a still copy underneath.
3. **Rigid parts** (a head, a butterfly wing) get a 2 by 2 matrix about a pivot: turn, squash along an axis, or hinge.
4. **Chains** (a neck, a tail, a wing seen from below, a leg) are ribbons of triangles hung on a centre line. The model bends the line, slides points along it, or swells it; each cross-section turns with the line. The triangles are filled with the sprite as a canvas pattern under each triangle's own affine map, with edges pushed out by 0.7 px so no seams show.
5. **Legs** are chains with `leg: true`. The model says where the foot should be; a two-bone solver folds the leg to reach it from wherever the body has put the hip. While a foot is on the ground it moves back under the body at exactly body speed, which is what `creature.speed` reports.
6. **Models** are small functions that set those turns, bends and foot targets from the time, the behaviour and the rig's numbers.

Everything is Canvas 2D. Nothing reads pixels, because a page opened from disk may not (the canvas is tainted); that is also why rigs carry outlines instead of the code finding them.

## Light and shadow

`light` is a direction on screen: `from` is -1 (light from the left) to 1 (from the right), `elevation` is the sun's height in degrees, `front` says whether the light is on the viewer's side (positive) or behind the animal (negative), `color` is `[r, g, b]`, `strength` 0 to 1. Presets: `morning`, `noon`, `evening`, `overcast`.

Shading is two passes over the drawn animal: a gradient that darkens the side away from the light and warms the lit side, and a rim made from a low-resolution silhouette shifted along the light direction (a soft dark band inside the far edge, a light band inside the near edge). It gives a sense of roundness; it does not know the animal's real form.

`shadow: {type: 'cast'}` flattens the animal's own moving silhouette onto the ground line (`ground` in the rig), sliding it away from the light. Its reach is capped so it stays inside the canvas, so a low sun gives a shorter shadow than it should. `shadow: {type: 'blob'}` is a soft ellipse, better for animals lying on the ground. Fliers get no shadow; the host would have to place one on the ground far below.

## Rig format

A rig is JSON. All coordinates are pixels in the cutout.

```json
{
  "id": "great-blue-heron",
  "image": "assets/wildlife/great-blue-heron.webp",
  "size": [616, 503],
  "faces": "right",
  "model": "wader",
  "metres": 1.2,
  "ground": 499,
  "behaviours": ["stand", "walk"],
  "params": {},
  "parts": {
    "body": {"pivot": [290, 200]},
    "legN": {"z": -1, "leg": true, "chain": [[297, 240], [305, 345], [420, 458], [480, 493]], "poly": [[289, 238], "..."]},
    "neck": {"chain": [[432, 164], [488, 132], [496, 96], [452, 74], [416, 52]], "poly": ["..."], "cut": ["..."]},
    "head": {"parent": "neck", "pivot": [424, 48], "overlap": 20, "poly": ["..."]}
  }
}
```

Top level:

| Field | Meaning |
| --- | --- |
| `id`, `image`, `size` | Cutout id, path from the repository root, and `[width, height]` the coordinates refer to. |
| `faces` | `left`, `right` or `front`, as in the cutout manifest. |
| `model` | `butterfly`, `dragonfly`, `flyer`, `wader`, `percher`, `quadruped`, `crocodilian`, `lizard`, `turtle`, `snake`, `generic`. |
| `metres` | Real length of the picture's longer side. Used to report ground speed. |
| `ground` | y of the line the feet stand on, for the shadow. |
| `axis` | `[[head], [tail]]` for butterflies and birds seen from above or below. |
| `behaviours`, `default` | What this photo can support, and which to play when none is asked for. |
| `params` | Overrides of the model's numbers. |
| `pad` | Extra canvas round the box: `[sides, top, bottom]` as fractions of the box. Models set a default. |
| `notes` | What the photo can and cannot do. |

Parts are drawn in the order listed. The names matter: models look for `body`, `head`, `neck`, `tail`, `wingL`, `wingR`, `wing`, `hand`, `wingF`, `legN`, `legF`, `legFN`, `legFF`, `legHN`, `legHF`, `legs`, `earN`, `earF`, `whiskers`, `antL`, `antR`, `tailA`, `tailB`. Other names are allowed for erasing or patching.

| Part field | Meaning |
| --- | --- |
| `parent` | Name of the part this rides on. Default: the first part. |
| `poly` | Outline `[[x, y], ...]`. Draw it a few pixels outside the animal's edge. The first part needs none. |
| `chain` | Centre line from root to tip. With `poly` the ribbon is made wide enough to carry the outline; without, give `width` (half-width, one number or one per point) and the part is the strip around the line. |
| `segments` | How many pieces to cut a smooth chain into (default by length). |
| `leg` | `true`: the chain's points are joints (hip or knee, next joint, foot, toe tip). |
| `home` | `[x, y]` where the foot rests under the hip in a neutral stance, if the photo's pose is mid-stride. |
| `toeAngle` | Angle of the toe bone when flat on the ground, degrees in picture space, if the photo has the foot lifted. |
| `bend` | 1: the middle joint points backwards when folded; -1: forwards. Only needed when the photo's leg is straight and the model's default is wrong. |
| `pivot` | Point a rigid part turns about. Default: the chain's first point, or the outline's centre. |
| `overlap` | Radius of the disc of parent pixels kept at the pivot. |
| `z` | Draw order override. Negative draws behind the body. |
| `cut` | `false`: leave the parent whole underneath. An outline: remove only that from the parent. |
| `hide` | `true`: erase these pixels from the parent and draw nothing (stray grass, a leg to be replaced). |
| `clone` | `[dx, dy]`: fill the part with the picture shifted by that much. A far leg is the near leg cloned a few pixels over. |
| `fill`, `tint` | A flat colour instead of pixels; a colour laid over the part (darken a far leg). |
| `tip`, `hinge` | For side-view wings: the wing tip, and the line the wing hinges on. |
| `bill` | For a head: the bill tip, so a turn can be suggested by squeezing along it. |
| `feather` | Softness of the part's edge in pixels (default 1). |

## How to rig a new cutout

1. **Look at it large with a grid.** Decide what the pose can support. A photo has one view: a bird photographed from the side cannot turn to face you, and a leg hidden behind the body does not exist.
2. **Pick the model** and the behaviours the pose supports. Write them in `behaviours`.
3. **Body first.** The first part is `body` with a `pivot` (for animals that hop or tip forward, put it at the feet).
4. **Add parts from the body outwards.** Legs, neck and tail are usually chains; heads and insect wings are outlines with a pivot. Draw each outline three or more pixels outside the silhouette, and exactly along the line where it meets its parent. Put pivots on that line.
5. **Deal with what the photo lacks.** Erase clutter with a `hide` part. Stand in for a hidden far leg with a `clone` of the near one, tinted darker, with a negative `z`. Where a part lies over the body, give it a `cut` that covers only the piece outside the body.
6. **Rebuild and look.** `node tests/creature-motion.cjs --bundle`, open `tests/creature-motion.html`, tick "show mesh and bones", slow the time, and watch joints, thin legs and wing tips. A sliver left hanging in place when a limb moves means an outline is too tight there.
7. **Say what it cannot do** in `notes`, and remove behaviours that look wrong.
8. Run `node tests/creature-motion.cjs`.

## First-guess rigs

`CreatureMotion.autoRig(image, {pose, faces, kind})` reads the picture's alpha mask and returns a rig object to start from. `pose` and `faces` are the manifest's fields; `kind` (`bird`, `butterfly`, `dragonfly`, `mammal`, `reptile`, `snake`) is optional and helps a lot. It has to read pixels, so it only works for a same-origin image on a page served over http(s); from disk it throws with that explanation.

What it does: finds the silhouette's long axis; for flying poses splits the picture into two wings about a body through the middle; for standing side views looks for thin rows at the bottom and follows them up as legs; puts a box round whatever sticks out furthest in the facing direction and calls it the head; for long bodies runs a spine through the middle.

Tried on all 30 Everglades cutouts with only `pose` and `faces`:

- **About nine give a usable start**: the long-legged standing birds (great blue heron, green heron, white ibis, wood stork: two legs found, roughly placed), the birds with wings spread (black vulture, both kites), and long bodies (gar, anole, swimming softshell).
- **About eight are harmless but nearly useless**: a body with a head box that does little.
- **About thirteen are wrong**: the head box lands on a wing tip or a claw (anhinga, softshell turtle), insects are treated as birds, the alligator is given two bird legs, the side-on flying ibis is split as if seen from below.

With `kind` given, insects and reptiles are sorted correctly and a deer gets four legs, but a coiled snake is not followed. In every case joints are not at real joints, crossed legs confuse it, and it never finds a neck or tail, clones a far leg, or erases clutter. Treat the result as a sketch.

## Motion models

Numbers marked **sourced** come from the papers listed under Sources, read for this work. Numbers marked **estimate** are mine, chosen by eye; they are exposed as `params` so they can be corrected. The web fetch quota ran out part-way through the research, so fewer are sourced than I wanted.

### butterfly

Top view (`view: "top"`): each wing is squashed towards the body axis by the cosine of the stroke angle, with a slight shear so the wings seem to tilt. Side view (`view: "side"`): the closed wing hinges on the body line by the sine of the stroke angle and shows below the body on the downstroke. The body rides up as the wings press down. Flight is bursts of beats with short glides. At rest the wings ease open and shut.

| Param | Default | Status |
| --- | --- | --- |
| `flapHz` | 11 | **Sourced.** Mean of free-flying Neotropical butterflies is 11 Hz, range about 6 to 14 (Dudley 1990). Heliconiine and ithomiine mimicry groups average 9.5 to 14.3 Hz (Page et al. 2024). |
| `amp` | 103 degrees | **Sourced.** Mean stroke amplitude 103 degrees (Dudley 1990). |
| `mid`, `glideAngle` | 16, 22 degrees | Estimate. |
| `glide`, `burst` | 0.3 of the time, 7 beats | Estimate. Set per group: swallowtails and morphos glide more, whites and skippers hardly at all. Not sourced. |
| `tilt`, `bob` | 0.2, 0.035 | Estimate. |

### dragonfly

Wings are stiff. In flight each wing is drawn as nine faint copies fanned about its root and reshuffled every frame, because the real beat is faster than the screen. The body jitters and drifts; the head swivels in quick steps; perched, the wings sit still.

| Param | Default | Status |
| --- | --- | --- |
| `flapHz` | 39 | **Sourced.** *Sympetrum sanguineum*, 38.7 Hz forewing and 39.2 Hz hindwing (Wakeling and Ellington 1997). It only sets the shimmer; the beat itself cannot be shown at 60 frames a second. |
| `amp` | 38 degrees | Estimate of how wide the blur looks on screen. The measured stroke amplitude is 90 to 102 degrees in the stroke plane (same paper). |
| `jitter`, `lookHz`, `abdomenHz` | 0.012, 1.2, 1.1 | Estimate. |

### flyer (birds on the wing)

Seen from below or above (`view: "below"`): each wing is a chain from shoulder to tip. Flapping shortens the span, the outer wing lagging the inner, and the hand sweeps back on the upstroke. Soaring is a slow roll that shortens one wing and lengthens the other, wingtips flexing in the air, a steering tail (a forked tail scissors) and the head looking about. `hover` beats all the time with the tail fanned and the head still; `glide` sets the wings, drawn in a little, tail closed. Side view (`view: "side"`): the near wing hinges on the body line and swings through it, the outer wing folds on the way up and opens on the way down, and the body pitches against the beat.

| Param | Default | Status |
| --- | --- | --- |
| `flapHz` | set per rig | **Sourced** (Pennycuick 1990, observed wingbeat frequencies): black vulture 4.53 Hz, white ibis 4.65, American kestrel 5.70; also great blue heron 2.55, great egret 2.79, anhinga 5.07, double-crested cormorant 5.03, turkey vulture 2.99 for future rigs. |
| `burst`, `every` | 4 beats every 7 s | Estimate. Black vultures do flap in short bursts between glides, but the count and spacing are not sourced. |
| `amp`, `fold`, `lag`, `tipFlex`, `bank` | 34, 26 degrees, 0.18, 7 degrees, 0.07 | Estimate. |
| `hoverRate`, `hoverAmp`, `fan` | 1.3 times `flapHz`, 24 degrees, 0.4 | Estimate. I found no measured hovering wingbeat for kestrels. |

For the host: soaring vultures circle at bank angles of 25 to 35 degrees and airspeeds of 13 to 14 m/s, with a tightest turn radius of about 13.7 m (griffon vultures, Williams et al. 2018). That works out at roughly six seconds a circle at the tightest; the paper does not give a time.

### wader (herons, egrets, ibises, storks)

Two legs with solved knees. The trunk sinks as the legs spread and rises over the standing leg. Head-bobbing: the head is held still in space while the body moves on, then thrust forward, once per step, through the neck chain. Standing: weight shifts, breathing, the head snaps to small new angles. `forage` adds probing with the bill.

| Param | Default | Status |
| --- | --- | --- |
| one bob per step | fixed | **Sourced.** Most common pattern in eight heron species (Fujita and Kawakami 2003). |
| thrust starts as the swinging foot lands | fixed | **Sourced** for walking quail (Nyakatura and Andrada 2014); assumed to hold for herons. |
| `headHold` | 0.62 of the step | Estimate. |
| `strideHz`, `duty`, `step`, `lift` | 0.8 Hz, 0.7, 0.36, 0.2 of leg length | Estimate. I did not find stride timing for herons. |

### percher (small birds, and anhingas drying their wings)

The head holds, then snaps to a new angle; squeezing it along the bill reads as a turn towards the viewer. The tail flicks, the body bobs. `hop` is short runs of low hops with the legs tucked; `peck` tips the whole bird forward from the feet for a few quick jabs; a folded `wing` part lifts now and then. Spread wings ease in and out and shiver.

All timings (`lookHz` 1.1, `flickEvery` 3.2 s, `hopHz` 3.5, `peckAngle` 40 degrees, `wingEvery` 4.5 s) are estimates.

### quadruped (mammals)

Up to four legs with solved joints. `walk` is the lateral-sequence walk: a hind foot lands, then the fore foot on the same side a quarter of a stride later, then the other side. `bound` lands both hind feet, then both fore feet, with the back flexing and the body in the air between. The trunk sinks and rocks so every foot reaches; the head counter-moves and nods; ears flick singly; the tail sways. `graze` swings the neck down to the ground with the muzzle working, lifting to look now and then. `sit` is breathing, looks, ear and whisker movement; `hop` is a short whole-body spring for animals whose legs are tucked out of sight.

The footfall order is the standard textbook description of the walk (Hildebrand's lateral sequence); I could not open a source to quote for it. Every number (`strideHz` 1.1, `duty` 0.64, `boundHz` 2.6, `hopEvery` 1.3 s, `grazeAngle` 95 degrees, `breathHz`) is an estimate. Breathing rate does fall with body mass, with a slope of about -0.3 on log axes in terrestrial mammals (Fahlman et al. 2025); the values here only follow that direction.

### crocodilian

A walking trot on the near legs, far legs rocking, the trunk yawing a little, a wave running down the tail and the head counter-swinging. Basking is slow breathing with the odd shift of tail and head.

| Param | Default | Status |
| --- | --- | --- |
| gait | `highwalk` | **Sourced.** A walking trot with no aerial phase; the fore foot lands 46.5% of a stride after the hind foot on its side (Willey et al. 2004). |
| `duty` | 0.78 | **Sourced.** 0.73 to 0.83 (same paper). |
| `strideHz` | 0.32 | **Sourced.** Mean step 1.54 s, two steps to a stride, at 0.16 m/s, in animals of 2 to 4 kg (same paper). Adults may differ. |
| `step` | 0.34 of leg length | Estimate, and too short: those animals covered about 0.49 m a stride, more than a body length of leg swing in this flat view can show. The reported `speed` is therefore lower than a real alligator's. |
| `tailWave`, `yaw`, `breathHz` | 9 degrees, 1.6 degrees, 0.1 Hz | Estimate. The paper notes the tail is dragged and its sideways force is negligible, so the wave here is kept small. |

### lizard

`dart` is a dash of about half a second every two to three seconds, with a body and tail wave (and trotting legs if the rig has them), and stillness between. At rest: quick flank breathing and, now and then, a run of head-bobs.

Small lizards do run in bursts with pauses, and sprint fast: *Sceloporus woodi* (51 mm body) reached 2.8 to 4.1 m/s on the level and paused during runs (Higham et al. 2011). Burst and pause lengths, `strideHz` 9 and the head-bob pattern are estimates.

### turtle

The neck slides out along its own line and draws back towards the shell (`hide`), and the head looks about slowly. With legs rigged it walks with each foot on the ground most of the time (`duty` 0.8). All numbers are estimates; I could not open Jayes and Alexander (1980) on tortoise gaits.

### snake

One chain from head to tail. A sideways wave runs from head to tail along the body as it lies in the photo; the head stays steadier than the body.

| Param | Default | Status |
| --- | --- | --- |
| reported speed equals wave speed | fixed | **Sourced.** On land, where the body does not slip, the wave runs back as fast as the snake goes forward (Jayne 2020). |
| `waveHz`, `waves`, `amp` | 1 Hz, 1.6 along the body, 0.035 of the picture | Estimate. |

### generic

Breathing, a slow sway of a `tail` part and small looks of a `head` part. Used by first-guess rigs.

## What is rigged, and how it looks

Judged from rendered frame sequences. "Convincing" reads as that animal moving; "passable" is acceptable at the sizes the trail shows them; "poor" should not be used.

| Cutout | Behaviour | Verdict |
| --- | --- | --- |
| white-peacock (top view) | flutter, glide, rest | Convincing. From straight above, the beat is the wings narrowing and tilting. |
| white-peacock-2 (side) | rest | Convincing. |
| | flutter | Passable. One wing stands for both and it shows under the body on the downstroke. |
| eastern-pondhawk | perch | Passable (head turns, small wing shifts). |
| | hover, dart | Passable. The blur reads as wings in motion; the abdomen is hidden in this photo. |
| black-vulture | soar | Convincing. |
| | flap | Passable. From below a flap can only shorten and sweep the wing. |
| swallow-tailed-kite | soar | Convincing. |
| white-ibis-2 (side) | flap | Passable. The wing was caught swept back at the top of the stroke, so it looks thin on the way down; the bird's back, hidden in the photo, is a patch of cloned feathers. |
| great-blue-heron | stand, walk | Convincing. The two legs touch at the thigh in the photo and share a few pixels. |
| great-egret | stand, walk | Passable. The photo has no feet; the walk is a wade with a cloned second leg. |
| white-ibis | forage, walk | Passable. The head stays down, as photographed. |
| anhinga | perch, alert | Passable. |
| red-winged-blackbird | perch, alert | Convincing. |
| alligator | walk, bask | Convincing for the near legs and tail. The far legs only rock. |
| alligator-2 | bask | Passable. Subtle by design. |
| red-bellied-cooter | bask, hide | Passable. Neck only; it cannot walk. |
| brown-anole | rest, dart | Passable at small size. No legs to step. |
| white-tailed-deer | walk, stand | Passable. Three-quarter view; legs cross plausibly. |
| bolivian-squirrel | bound, stand | Passable. Three feet; a dark gap shows at the thigh in mid-bound. |
| oxyrhopus-erdisii | slither, rest | Passable. |
| mountain-viscacha | sit, hop | Sit convincing; hop passable (the whole body springs, no legs). |
| llama | graze, walk | Passable. 115-pixel picture; grazing stretches the neck. |
| rufous-collared-sparrow | perch, peck, hop | Peck convincing; hop passable. |
| american-kestrel | hover, glide | Passable. |

The last seven use Machu Picchu pack pictures that are not on this branch. They were checked against copies read from `origin/machu-picchu-assets`; the demo shows empty cards for them here.

## Performance

Measured by `tests/creature-motion.cjs` in headless Chromium, which draws on the CPU. **This is not a real GPU figure**; a browser with a graphics card should do better, and I could not measure one.

- 70 animals at once (60 to 150 px each, about 3,200 mesh triangles): 19 to 21 frames a second, of which 4 to 5 ms per frame is this library's JavaScript. The rest is the browser painting 70 canvases in software on a shared two-core machine.
- 140 animals: about 10 frames a second, 9 ms of JavaScript per frame.
- An animal has 0 to about 120 mesh triangles (the snake is the largest) and 2 to 12 sprites. Light and shadow add a handful of small canvas copies each and are skipped below 20 px.

Sprites are cut once per cutout and rig and shared by every instance.

## Known limits

- One photo is one view. Nothing can turn to face another way, and what was hidden in the photo stays hidden or is faked with a clone or a patch.
- Parts that move far from the photo's pose stretch: a grazing neck, a wing on the downstroke.
- Wingbeats faster than about ten a second cannot be shown frame by frame at 60 frames a second; insects rely on blur.
- Shading is a gradient and a rim, not real form. Cast shadows are capped in length.
- Opened from disk, rigs must come from `rigs.js`, and `autoRig` cannot run.
- Canvas 2D pattern fills carry the mesh. Where that is slow, lower the count or the size; there is no WebGL path.
- Many timings are estimates (see each model).

## Proposed integration into `js/immersive.js`

Not done on this branch. The smallest change that keeps today's placement:

1. In `index.html`, before `js/immersive.js`:
   ```html
   <script src="js/creature-motion.js"></script>
   <script src="assets/creature-rigs/rigs.js"></script>
   ```
2. In `castActors`, make the element with the library when a rig exists, and keep the `<img>` otherwise:
   ```js
   const rigged = CreatureMotion.rigs[m.id];
   const c = rigged ? CreatureMotion.create({image: 'assets/wildlife/' + m.file, rig: m.id, seed: Math.random() * 1000}) : null;
   const el = c ? c.el : document.createElement('img');
   if (c) el.classList.add('fx'); else { el.src = 'assets/wildlife/' + m.file; el.className = 'fx'; }
   const a = {m, el, c, mode, len: K[0], ph: Math.random() * 6.283, flip: Math.random() < .5 ? 1 : -1};
   ```
3. In `tick`, where the size and transform are set:
   ```js
   if (a.c) {
     a.c.setSize(w, h);                                   // instead of el.style.width / height
     a.c.update(t, {behaviour: BEHAVIOUR[a.mode], facing: face, speed: 1});
     a.el.style.transform = `translate(${X - w / 2}px,${Y - h * anchor}px) rotate(${rot}deg)`;   // no scale(): the library mirrors and breathes
   } else { /* today's lines */ }
   ```
   with `BEHAVIOUR = {stand: 'stand', bask: 'bask', soar: 'soar', fly: 'flap', near: 'rest', dart: 'hover', flutter: 'flutter'}`; a behaviour a rig does not offer falls back to its default.
4. Drop `rotateY(tilt)` for rigged butterflies (the wingbeat replaces it) and the CSS `drop-shadow` for rigged ground animals (use `shadow`).
5. To let ground animals walk, move `a.lat, a.lng` along a heading by `a.c.speed * dt` metres.

The `.fx` rule sets `transform-origin: 50% 60%`; the wrapper is the same size as the old `<img>`, so that still holds.

## Sources

Read for this work (through a web fetch tool that answers from the page; quotes above are as it reported them):

- Dudley, R. (1990). Biomechanics of flight in Neotropical butterflies: morphometrics and kinematics. *Journal of Experimental Biology* 150, 37-53. https://cob.silverchair.com/jeb/article-pdf/150/1/37/2640156/jexbio_150_1_37.pdf
- Page, E. et al. (2024). Pervasive mimicry in flight behavior among aposematic butterflies. *PNAS* 121(11), e2300886121. https://pmc.ncbi.nlm.nih.gov/articles/PMC10945825
- Wakeling, J. M. and Ellington, C. P. (1997). Dragonfly flight. II. Velocities, accelerations and kinematics of flapping flight. *Journal of Experimental Biology* 200, 557-582. https://cob.silverchair.com/jeb/article-pdf/200/3/557/3403905/jexbio_200_3_557.pdf
- Pennycuick, C. J. (1990). Predicting wingbeat frequency and wavelength of birds. *Journal of Experimental Biology* 150, 171-185 (Table 3). https://cob.silverchair.com/jeb/article-pdf/150/1/171/2640396/jexbio_150_1_171.pdf
- Nyakatura, J. A. and Andrada, E. (2014). On vision in birds: coordination of head-bobbing and gait stabilises vertical head position in quail. *Frontiers in Zoology* 11, 27. https://pmc.ncbi.nlm.nih.gov/articles/PMC3987125/
- Fujita, M. and Kawakami, K. (2003). Head-bobbing patterns, while walking, of Black-winged Stilts and various herons. *Ornithological Science* 2, 59-63. https://www.jstage.jst.go.jp/article/osj/2/1/2_1_59/_article
- Willey, J. S., Biknevicius, A. R., Reilly, S. M. and Earls, K. D. (2004). The tale of the tail: limb function and locomotor mechanics in *Alligator mississippiensis*. *Journal of Experimental Biology* 207, 553-563. https://cob.silverchair.com/jeb/article/207/3/553/15304/The-tale-of-the-tail-limb-function-and-locomotor (the page did not show its own citation; authors and pages are from memory of the reference and should be checked)
- Williams, H. J. et al. (2018). Vultures respond to challenges of near-ground thermal soaring by varying bank angle. *Journal of Experimental Biology* 221, jeb174995. https://cronfa.swansea.ac.uk/Record/cronfa45287/Download/0045287-29102018182650.pdf
- Jayne, B. C. (2020). What defines different modes of snake locomotion? *Integrative and Comparative Biology* 60, 156-170. https://pmc.ncbi.nlm.nih.gov/articles/PMC7391877
- Higham, T. E., Korchari, P. and McBrayer, L. D. (2011). How to climb a tree: lizards accelerate faster, but pause more, when escaping on vertical surfaces. *Biological Journal of the Linnean Society* 102, 83-90. https://biomechanics.ucr.edu/Higham_Korchari_McBrayer_2011.pdf
- Fahlman, A. et al. (2025). Phylogenetic allometric scaling of near basal breathing frequency in terrestrial, semi-aquatic and aquatic mammals. *Experimental Physiology* 110, 1349-1357. https://pmc.ncbi.nlm.nih.gov/articles/PMC12400827/

Looked for but not read (paywalled, blocked, or the fetch quota had run out), so nothing here rests on them: Hildebrand on quadrupedal gaits; Jayes and Alexander (1980) on tortoise gaits; Frappell et al. (2001) on bird breathing rates; Reilly and Elias (1998) on alligator kinematics.
