# Research brief: nature site packs for "Living globe"

You are one of several researchers preparing a sourced reference pack about one nature site. The pack will be used to build a realistic, immersive experience: real panoramas of the site with native wildlife and plants shown at true scale, behaving as they really do. Someone will animate and place these organisms from your notes, so natural behaviour, true size, and where and when each is actually seen matter most.

Your task message names the site, your topic, the file listing your species, and your output file.

## Rules
- Use WebSearch and WebFetch. Every factual claim (sizes, weights, behaviour, seasons, status, dates, measurements) must come from a page you actually fetched and must carry that page's URL. Do not write numbers from memory. If you cannot find a sourced value, write null and say so in `confidence_notes`. A shorter, fully sourced entry beats a long unsourced one.
- Prefer authoritative sources: IUCN Red List, Birds of the World / eBird, Animal Diversity Web, FishBase, Kew Plants of the World Online, national park and conservation agency pages, the site's own management pages, peer-reviewed papers, iNaturalist taxon pages, Wikipedia (acceptable; note it). Note when a source is a tour operator or blog, and avoid relying on those for numbers.
- Say explicitly when a fact is about the species in general versus about this site.
- Do not copy passages. Write facts in your own words, one or two sentences each.
- Do NOT call the iNaturalist API or download images: other processes do that, and the API is rate limited for the whole team. The record counts in your species file are research-grade iNaturalist observations near the site; cite them as "iNaturalist records near the site" with source https://www.inaturalist.org/taxa/<inat_taxon_id>.
- Do not use curl, wget or Python to reach websites: the shell's network is restricted. Use WebFetch.
- Write ONLY your output file. Do not touch any git repository or any other folder.
- Budget: about 2 to 4 fetched sources per item. If a site blocks fetching, move on to another source.
- Validate your output parses with python3 before finishing.
- Final report: at most 150 words, plain text: how many entries, the main gaps, anything the coordinator must know. Put the detail in `confidence_notes` in the file, not in the report.

## Habitat zones (use these exact strings in `habitat_zones`)
`open-water`, `underwater`, `water-edge`, `mudflat-or-beach`, `rocks-and-cliffs`, `ground-and-leaf-litter`, `grass-and-low-plants`, `shrubs-and-understorey`, `tree-trunks-and-branches`, `canopy`, `air-low`, `air-high`, `boardwalk-and-trail-edge`, `buildings-and-structures`

## Species entry schema (JSON object; output file is a JSON array of these)
{
  "slug": "the slug given in your species file",
  "common_name": "", "scientific_name": "", "inat_taxon_id": 0,
  "group": "bird | mammal | reptile | amphibian | fish | insect | arachnid | marine invertebrate | plant | fungus | lichen | alga",
  "local_names": [{"name": "", "language": "", "source": "url"}],
  "status_at_site": "how common it is at this site, resident or seasonal, native or introduced; say if the evidence is only the iNaturalist record count",
  "where_seen": ["named spots at the site, as free text, only if sourced"],
  "habitat_zones": ["from the list above: where an animator should place it"],
  "habitat": "", "elevation_or_depth_range": "or null",
  "size": {"length_cm": null, "height_cm": null, "wingspan_cm": null, "weight": null, "notes": ""},
  "appearance": "what a viewer would notice; sexes, juveniles and seasonal plumage if different",
  "behaviour": ["short sourced points: time of day, how it moves, feeding, social habits and group size, sounds, typical perch or substrate"],
  "seasonality": "months present, breeding, flowering or fruiting, if sourced; else null",
  "conservation_status": "IUCN category and year if found",
  "animation_notes": "YOUR interpretation for an animator, based on the sourced behaviour: where to place it, how it should move, how many together, what a loop of its behaviour looks like. Start with the word INTERPRETATION.",
  "facts": [{"text": "", "source": "url"}],
  "sources": ["every url used"],
  "confidence_notes": "gaps, conflicts between sources, taxonomy issues"
}
For plants, `behaviour` holds what an animator needs: how it moves in wind or water, whether flowers hang or stand, seasonal change, which animals visit it.
