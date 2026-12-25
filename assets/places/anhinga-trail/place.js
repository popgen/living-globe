// Anhinga Trail, Everglades National Park. Flat boardwalk and paved path beside Taylor Slough.
// Cutouts and their credits are in assets/wildlife/manifest.json and assets/wildlife/CREDITS.md.
LivingPlaces.define('anhinga-trail', {
  name: 'Anhinga Trail', sub: 'Everglades National Park, Florida', lat: 25.3823, lng: -80.6094,
  terrain: 'flat',          // ground animals stand at the exact coordinates where one was recorded
  radiusKm: 0.9,            // how far around the start to look for recorded sightings
  base: 'assets/wildlife/', manifest: 'assets/wildlife/manifest.json',
  // slug: [longest body dimension in metres, how it behaves, how many to place]
  kinds: {
    'anhinga': [0.9, 'stand', 5], 'purple-gallinule': [0.33, 'stand', 4], 'cormorant': [0.8, 'stand', 4], 'great-blue-heron': [1.2, 'stand', 3],
    'great-egret': [1.0, 'stand', 3], 'green-heron': [0.45, 'stand', 3], 'black-vulture': [1.5, 'soar', 4], 'swallow-tailed-kite': [1.2, 'soar', 2],
    'white-ibis': [0.65, 'stand', 4], 'tricolored-heron': [0.65, 'stand', 2], 'wood-stork': [1.1, 'stand', 2], 'red-winged-blackbird': [0.22, 'stand', 3],
    'alligator': [2.6, 'bask', 8], 'red-bellied-cooter': [0.33, 'bask', 5], 'softshell-turtle': [0.45, 'bask', 3], 'brown-anole': [0.18, 'near', 2],
    'lubber-grasshopper': [0.08, 'near', 3], 'halloween-pennant': [0.07, 'dart', 2], 'white-peacock': [0.07, 'flutter', 4], 'eastern-pondhawk': [0.06, 'dart', 2], 'florida-gar': [0.6, 'bask', 0]
  },
  notes: {
    anhinga: 'Look for a long, pointed bill. Anhingas spear fish underwater and often swim with just their slender neck above the surface.',
    'purple-gallinule': 'Exceptionally long toes spread its weight across floating plants. Watch it step from leaf to leaf in search of seeds and insects.',
    cormorant: 'This diving bird propels itself with webbed feet and catches fish with a hooked bill.',
    'great-blue-heron': 'Watch the folded neck. It straightens in a sudden strike when a fish comes within reach.',
    'great-egret': 'Look for a yellow bill and black legs. This tall white heron often stands motionless before striking at prey.',
    'green-heron': 'This small heron sometimes drops insects or twigs onto the water to lure fish within reach.',
    'black-vulture': 'Look for pale patches near the wingtips. Short bursts of flapping interrupt its glides.',
    'swallow-tailed-kite': 'The deeply forked tail twists as this kite steers. It can catch and eat insects in flight.',
    'white-ibis': 'The curved bill probes soft mud for crayfish and other small prey by touch.',
    'tricolored-heron': 'Look for the white belly beneath a blue-gray neck. It often runs through shallow water after small fish.',
    'wood-stork': 'It sweeps a partly open bill through shallow water and snaps it shut when prey touches it.',
    'red-winged-blackbird': 'Males flash red shoulder patches when defending a territory. Females are streaked brown.',
    alligator: 'Eyes and nostrils sit high on the head, letting the animal see and breathe while almost completely submerged.',
    'red-bellied-cooter': 'Look for this freshwater turtle sunning on logs. Adults feed mainly on aquatic plants.',
    'softshell-turtle': 'A long snout lets this flat, leathery-shelled turtle breathe near the surface while keeping its body underwater.',
    'brown-anole': 'Watch for a throat fan called a dewlap. Males extend it during courtship and territorial displays.',
    'lubber-grasshopper': 'This large grasshopper has short wings and cannot fly. Look for it climbing slowly through low vegetation.',
    'halloween-pennant': 'Look for orange wings with dark bands. This dragonfly often perches on the tips of grasses.',
    'white-peacock': 'Look for dark eyespots and orange edging on pale wings. These butterflies often fly low along wetland edges.',
    'eastern-pondhawk': 'This dragonfly hunts other insects. Females are bright green and mature males develop a powdery blue color.',
    'florida-gar': 'This elongated fish ambushes prey among aquatic plants and can gulp air at the surface.'
  }
});
