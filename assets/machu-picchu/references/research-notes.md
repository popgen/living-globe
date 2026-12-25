# Research notes: doubts, gaps and conflicts

Read this before treating any single number in the pack as settled. Each research file's `confidence_notes` fields hold the detail; this is the summary.

## How the research was done

- Six researchers each covered one topic and wrote the JSON files in `references/research/`. Every fact carries the URL of a page that was fetched during the research.
- Pages were read through a fetch tool that returns a summarised reading, not raw text. Long PDFs (for example the sanctuary master plan) were read only in part. Spot-check numbers against the linked source before publishing them.
- Three facts were re-checked against their sources after the research and matched: the SENAMHI climate table for the Machu Picchu station, the size and elevation of the Andean cock-of-the-rock, and the size of the spectacled bear.
- `where_seen` values are approximate. Sources and iNaturalist records rarely resolve individual monuments, so a citadel slug usually means "inside the citadel area". Several researchers binned iNaturalist coordinates by distance from the citadel centre to assign slugs; each entry says when that was done.
- iNaturalist record counts are research-grade observations within 8 km of the citadel on 2026-12-24. They are biased toward visitor hours, visitor paths and the tourist season.
- Animation notes are the researchers' interpretation and are labelled as such.

## Species that should not be placed at the citadel without care

- **Andean condor:** no dated record at the citadel was found. Birding reports see condors at Abra Málaga, outside the sanctuary. Treat as a rare, distant event, more plausible along the Inca Trail. None of the condor photos in the pack were taken at Machu Picchu.
- **Mountain caracara:** a high puna bird. Not established at the citadel; the research advises against placing it in citadel scenes.
- **Polylepis (queuña):** grows in the sanctuary only at about 3,100 m and above. Research entry only, no photo folder, and it should not appear in citadel-level scenes.
- **Spectacled bear:** about 70 in the sanctuary, with documented citadel appearances in 2015, 2017, 2020 and 2021, but a daytime visitor should not expect one.
- **Nocturnal or rarely seen mammals** (opossum, pacarana, agouti, otter, coatis): present, seldom seen by day.
- **River species** (torrent duck, white-capped dipper, torrent tyrannulet, fasciated tiger-heron, otter): Urubamba river and its banks only, not up at the ruins.
- **Brugmansia arborea:** listed as Extinct in the Wild by the IUCN, so plants here are probably cultivated or persisting from cultivation.
- **Butterfly house:** many monarch records, and some Heliconius, Caligo and Battus records, sit at the Mariposario by Puente Ruinas and may be reared stock.

## Naming and identification issues

- **Viscacha:** iNaturalist files the Machu Picchu animal as *Lagidium viscacia*; many other sources call it *Lagidium peruanum* (northern viscacha). Unresolved.
- **"Wiñay Wayna" orchid:** sources give this name to *Epidendrum* (aff.) *secundum*, not to *Masdevallia veitchiana*, whose Quechua name is waqanki. The *Epidendrum secundum* folder holds photos of the *Epidendrum secundum* complex from elsewhere in Peru, because the local plants are a species complex with few local records under that name.
- **White-bellied and green-and-white hummingbirds** are near-identical; local iNaturalist records of each probably include the other.
- **Gould's Inca** is treated by some authorities as a subspecies of collared Inca.
- **Mountain caracara** is now *Daptrius megalopterus* on iNaturalist; older sources use *Phalcoboenus megalopterus*.
- **Bolivian squirrel:** the species name rests on iNaturalist identifications; the park's own first squirrel record (December 2023) was named only to genus.
- **Mountain coati** in southern Peru may be an undescribed form. The mountain coati is the more plausible one at and above the citadel, the South American coati lower down by the river.
- **Chusquea bamboo:** the genus is confirmed; sources give three different species names.
- **Monarch:** which form occurs at Machu Picchu was not established.
- **Spiny whorltail iguana:** the published upper elevation limit is just below the citadel, so the identification at the ruins rests on iNaturalist; it can be confused with the Ochoa whorltail.
- **Peruphasma stick insect:** almost nothing is published at species level. Size and habits are taken from a related species.

## Numbers where sources disagree

| Topic | Values found |
|---|---|
| Orchid species in the sanctuary | over 200; over 300; 340; about 388 to 400; 420; 423; 425; 436; estimates of 600 to 1,000 |
| Butterfly species | 377 (Lamas 2003); 365 (SERNANP, 2024) |
| Plant species | about 2,350 to about 3,400 |
| Citadel elevation | 2,430 m (UNESCO); 2,438 m; 2,435 m; 2,450 m; 2,460 to 2,468 m (handheld GPS) |
| Machu Picchu Mountain | 3,051 m; 3,061 m; 3,082 m (no authoritative source fetched) |
| Huayna Picchu | 2,693 m; 2,698 m |
| Sanctuary area | 32,592 ha; 37,302.58 ha; 38,160.87 ha; 38,448 ha |
| Annual rainfall | 1,940 to 1,960 mm; 2,010 mm; 2,116 mm (SENAMHI 1991 to 2020) |
| Construction | about 1450; 1430 to 1450; radiocarbon occupation about 1420 to 1530 |
| Buildings | about 200 (UNESCO); about 172 (Wright) |

## Gaps

- **Wingspans and standing heights** are missing for most birds; only kestrel, condor and caracara wingspans were sourced.
- **Flower colour** was not found in text for several orchids (*Epidendrum syringothyrsus*, *Cyrtochilum minax*, *Prosthechea crassilabia*, *Pleurothallis cordata*, *Comparettia falcata*, *Pleurothallis machupicchuensis*) or for *Centropogon urubambae*. Use the photos.
- **No openly licensed photo exists** on iNaturalist for Kalinowski's agouti, pacarana or *Pleurothallis machupicchuensis*. Their folders hold facts only.
- **Coordinates** were sourced for only 13 of 34 place and feature entries; **dimensions** are missing for 8 features, including the Intihuatana stone and the Torreón.
- **Llama herd:** no authoritative source for its size, origin or management.
- **Mist:** no measured cloud-base height or fog frequency for Machu Picchu itself. Timing comes from photographers and travel writers; the mechanism from a study in a neighbouring valley.
- **Sun times:** June and equinox sunrise times and all azimuths were calculated, not sourced. They are held separately under `computed_not_sourced` and matched the fetched February and December tables to within a minute.
- **Sound, wind and night sky** are thinly sourced. No source says whether the river can be heard from the ruins.
- **Visitor rules** (daily caps, circuits, hours) have changed several times; each figure carries its source date.
- **Astronomy:** Wikipedia's Intihuatana zenith dates do not fit the latitude and were flagged, not repeated. Sources disagree on whether the Temple of the Moon faces the June solstice sunset or the equinox sunset.

## Photos

- Species photos come from research-grade iNaturalist observations, ranked by community favourites, preferring ones taken within 12 km of the citadel. Many are field record shots: some are distant, at feeders, or partly hidden. Each manifest entry says where and when the photo was taken and whether it was taken near Machu Picchu.
- Three Wikimedia files chosen for the pack could not be downloaded (rate limiting) and were left out; five others were dropped after viewing because they did not show what their title suggested.
- Cutouts were made automatically and chosen by eye from small previews. Inspect edges at full size before use.
