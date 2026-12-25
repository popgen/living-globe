# Place and atmosphere brief

First read /home/claude/packkit/RESEARCH-BRIEF.md and follow its Rules section (sourcing, no copying, WebFetch only, no iNaturalist API, write only your output files, short final report). Its species schema does not apply to you; use the schemas below. Your task message names the site and gives its centre coordinates.

The result will be used to build realistic, immersive scenes of this site, so physical description, layout, dimensions, materials, and what a visitor sees and hears from each spot matter most.

## Part A: `research/place.json` (a JSON array)
Entries, in this order:
1. One entry with slug `site-overview`: what the site is, its protection status and managing body, area, elevation or depth range, geology and landform, hydrology (and tides if coastal), habitats present, history of the site and of its famous wildlife (for example when a colony was founded, when a sanctuary was fenced), visitor numbers, and total species counts reported for the site.
2. One entry for each distinct place a visitor can stand or walk: trails, boardwalks, hides, viewing platforms, beaches, lakes, waterfalls, visitor centres, named landmarks. Aim for 8 to 16. Choose short kebab-case slugs; they become the location names for the whole pack.
3. Feature entries for notable built or natural features (a boardwalk's construction, a predator-proof fence, a dam, a hut, a waterfall, a rock formation).

Schema per entry:
{
  "slug": "", "name": "", "other_names": [], "type": "overview | location | feature",
  "parent_location": "location slug or null",
  "coordinates": {"lat": null, "lng": null, "source": "url"},
  "elevation_m": null,
  "description": "what it is and what it physically looks like: surfaces, materials, colours, vegetation structure, water, dimensions",
  "dimensions": "sourced measurements (trail length, boardwalk width, lake area, fall height) or null",
  "what_you_see_from_here": "the view and surroundings of a person standing there",
  "access": "open to visitors? hours, fees, permits, one-way routes, closures by season (with the date of the source)",
  "light_and_season": "anything sourced about light, season, tide or water level effects at this spot",
  "wildlife_and_plants_here": "anything sourced about animals or plants at this exact spot, else null",
  "facts": [{"text": "", "source": "url"}],
  "sources": [], "confidence_notes": ""
}

## Part B: `research/atmosphere.json` (a JSON object)
Keys, each holding {"summary": "", "facts": [{"text": "", "source": "url"}], "scene_notes": "your interpretation for a scene builder, starting with the word INTERPRETATION"}:
- "climate": monthly temperature and rainfall (a `monthly_table` with station, source and a list of months if a source has one), seasons, humidity, snow or ice
- "water": tides and tidal range, water levels, flow, flooding and dry seasons, sea or lake temperature, clarity; whichever apply
- "sky_and_weather": typical cloud, mist or fog, wind, storms, how conditions change through the day
- "sun_and_light": sunrise and sunset times at the solstices and equinoxes from a sourced sun table for the nearest listed place, day length, polar day or night if relevant, direction of first and last light, golden-hour character. Put anything you calculate yourself under a separate "computed_not_sourced" key.
- "seasonal_calendar": what changes month by month: breeding, migration arrivals and departures, flowering, leaf colour, ice, water level, and when the site's signature wildlife is present
- "sound": what is heard (surf, river, waterfalls, bird colonies, insects, wind, people); thin sources are fine, say so
- "visitor_conditions": opening hours, fees, crowding, rules about distance from wildlife, with source dates
