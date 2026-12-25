# Walkable places

Each folder here is one place you can step into from the globe. The viewer (`js/immersive.js`) reads the place as data, so adding a place does not touch any file in `js/`.

## Adding a place

1. Create `assets/places/<id>/place.js` that calls `LivingPlaces.define('<id>', {...})`.
2. Add one line for it in `assets/places/index.js`.

Place files are loaded with a script tag, not `fetch`, so the page still works when opened straight from disk.

## Fields

| Field | Meaning |
| --- | --- |
| `name`, `sub`, `lat`, `lng` | Title, subtitle and centre of the place |
| `start` | `{pano, lat, lng, heading, pitch}`. The panorama id is tried first; if Google has retired it, the nearest official panorama to the coordinates is used |
| `terrain` | `'flat'`: ground animals stand at the exact coordinates of a recorded sighting. `'steep'`: coordinates cannot say which terrace or wall an animal was on, so ground animals are put on the path between this panorama and the next two, or at viewpoints |
| `pathAt` | `'viewpoints'` limits path animals to viewpoints marked `path: true`. Use it where stairs and drops make the ground ahead of the camera unknowable |
| `miniZoom`, `miniMaxZoom` | Zoom of the corner map, and the deepest zoom at which satellite tiles exist for the place |
| `radiusKm` | How far around the place to look for accurately located iNaturalist sightings (used for placement on flat ground and for the "nearest recorded sighting" line on every card) |
| `base` | Prefix for cutout file paths |
| `manifest` or `cutouts` | Cutout list: a JSON file to fetch, or the list inline. Each entry: `id`, `slug` (optional; otherwise the id without a trailing number), `file`, `w`, `h`, `common`, `sci`, `taxon_id`, `faces` (`left`, `right`, `front`), `pose`, `photo_id`, `license`, `attribution`, `obs`, optional `local` (local name), `taken` (where the photo was taken) and `len` (this cutout's own longest dimension in metres, when its pose makes it differ from the kind's) |
| `kinds` | `slug: [longest dimension in metres, behaviour, how many, options]`. Behaviours: `stand`, `bask`, `near` (on the ground), `soar`, `fly` (birds overhead), `dart`, `flutter` (insects near you). A count of 0 means the kind appears only where a viewpoint places it |
| `kinds` options | `rate` share of panoramas where the kind turns up on the path, `group` most at once, `move` `{every, air, reach, lift, peck}` for hops between resting spots or `{glide}` for a slow slide, `far` and `pitch` for distant soaring birds, `chance` odds that the kind appears at all in a visit |
| `notes` | `slug: text` shown on the animal's card |
| `caption` | Line under the place name while walking |
| `stations` | Viewpoints set up by hand, below |

## Viewpoints

A viewpoint ties hand-placed animals and environment layers to one panorama. While walking, "Next viewpoint" and the arrow beside it step through them in the order they are listed, so the list doubles as a short tour. Optional `about` holds a longer description than `name`.

```js
{id: 'main-plaza', name: 'Main Plaza', pano: '...', lat: -13.16331, lng: -72.54555, pov: [20, -5],
 cast: [{kind: 'llama', at: [38, -9, 14], faces: 'left'},              // heading, pitch, metres away, of the animal's feet
        {kind: 'mountain-viscacha', at: [120, -3, 7], to: [131, -2, 8], n: 2, act: 'perch'}],   // spread along a wall top
 layers: [{src: 'places/machu-picchu/mist-1.webp', kind: 'mist', heading: 350, pitch: 4, width: 40, height: 12, drift: 6}]}
```

Add `path: true` to a viewpoint whose surroundings are level, to let path animals appear there in a place with `pathAt: 'viewpoints'`; `clearPath: true` does the opposite in other places.

`layers` are passed to `LivingEnvironment.mount` (`js/environment.js`) with the viewpoint's panorama id filled in.

To set one up, open the site with `?grid` added to the address. A labelled heading,pitch grid is drawn over the panorama. In the browser console, `placeDebug.here()` gives the panorama id, position and view, and `placeDebug.put('llama', 38, -9, 14)` tries a placement before it is written into the place file. `placeDebug.clear()` removes the trials.
