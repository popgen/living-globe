# Research brief: Machu Picchu pack for "Living globe"

You are one of several researchers preparing a sourced reference pack about the Historic Sanctuary of Machu Picchu (Cusco, Peru). The pack will be used to build a realistic, immersive nature experience: real panoramas of the site with native wildlife and plants shown at true scale, behaving as they really do. Someone will animate and place these organisms from your notes, so natural behaviour, true size and where/when each is actually seen matter most.

## Rules
- Use WebSearch and WebFetch. Every factual claim (sizes, weights, elevation ranges, behaviour, seasons, status, dates, measurements) must come from a page you actually fetched, and must carry that page's URL. Do not write numbers from memory. If you cannot find a sourced value, write null and say so in `confidence_notes`. A shorter, fully sourced entry beats a long unsourced one.
- Prefer authoritative sources: IUCN Red List, Birds of the World / eBird species pages, Animal Diversity Web, Kew Plants of the World Online, iNaturalist taxon pages, Wikipedia (acceptable; note it), SERNANP / Peruvian Ministry of Culture / UNESCO for the site, peer-reviewed papers. Note when a source is a tour operator or blog (lower confidence), and avoid relying on them for numbers.
- Say explicitly when a fact is about the species in general versus specifically about Machu Picchu.
- Do not copy long passages. Write facts in your own words, one or two sentences each. No quotes longer than a short phrase.
- Do not download images; another process handles photos.
- Write ONLY to the output file named in your task (and nothing else on disk). Do not touch /home/claude/globe or any git repository.
- Budget: aim for roughly 2 to 4 fetched sources per item. If a site blocks fetching, move on to another source rather than retrying.

## Location slugs (use these exact strings in `where_seen`)
- `citadel-guardhouse-viewpoint` : Guardhouse / Casa del Guardián and the classic postcard viewpoint above the terraces
- `agricultural-terraces` : eastern and upper agricultural terraces
- `main-plaza` : central plaza lawns between the urban sectors
- `temple-of-the-sun` : Torreón and Royal Tomb
- `intihuatana` : Intihuatana stone and pyramid
- `temple-of-three-windows` : Sacred Plaza, Principal Temple, Temple of the Three Windows
- `temple-of-the-condor` : Temple of the Condor and lower urban sector
- `sacred-rock` : Sacred Rock and the Huayna Picchu trailhead
- `huayna-picchu` : Huayna Picchu peak, trail and Temple of the Moon
- `machu-picchu-mountain` : Machu Picchu Mountain (Montaña) trail and summit
- `inti-punku-sun-gate` : Sun Gate and the trail to it
- `inca-bridge` : Inca Bridge trail
- `winay-wayna` : Wiñay Wayna ruins and the last stretch of the Inca Trail (cloud forest)
- `hiram-bingham-road-forest` : forested slope between Puente Ruinas and the citadel (zigzag road and footpath)
- `aguas-calientes-urubamba-river` : Machu Picchu Pueblo, the Urubamba / Vilcanota river and its banks
- `mandor-gardens` : Jardines de Mandor and the railway-side forest downstream
- `sanctuary-wide` : seen throughout the sanctuary

## Species entry schema (JSON object)
{
  "slug": "kebab-case-common-name",
  "common_name": "", "scientific_name": "", "inat_taxon_id": 0,
  "group": "bird | mammal | reptile | amphibian | insect | arachnid | orchid | plant",
  "local_names": [{"name": "", "language": "Spanish | Quechua", "source": "url"}],
  "status_at_machu_picchu": "how common it is there and in what setting; say if the evidence is only iNaturalist record counts",
  "where_seen": ["location slugs"],
  "habitat": "", "elevation_range_m": "e.g. 1500-3500 or null",
  "size": {"length_cm": null, "height_cm": null, "wingspan_cm": null, "weight": null, "notes": ""},
  "appearance": "what a viewer would notice, sexes if different",
  "behaviour": ["short sourced points: time of day, how it moves, feeding, social habits, sounds, typical perch or substrate"],
  "seasonality": "breeding / flowering / presence by month if sourced, else null",
  "conservation_status": "IUCN category and year if found",
  "animation_notes": "YOUR interpretation for an animator, based on the sourced behaviour above: where to place it in a scene, how it should move, how many together. Label clearly as interpretation.",
  "facts": [{"text": "", "source": "url"}],
  "sources": ["every url used"],
  "confidence_notes": "gaps, conflicts between sources, taxonomy issues"
}
