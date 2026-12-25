"""Native / endemic / introduced status for every species in the pack.
Basis: iNaturalist's establishment means for New Zealand, as returned with the observations (harvest.json), with the
corrections and gap-fills listed here. Gap-fills are the pack lead's own classification and are flagged as such."""
# slug: (status, note)   status in: introduced | native | endemic | hybrid
OVERRIDE = {
    # iNaturalist lists takahe as 'introduced' for the Wellington place, because the birds here were translocated.
    'takahe': ('endemic', 'Endemic to New Zealand. The birds at Zealandia are a translocated advocacy pair, outside the species\' natural South Island range; iNaturalist flags the Wellington records as introduced for that reason.'),
    'pacific-black-duck-mallard': ('hybrid', 'Hybrid between the native grey duck (parera, Anas superciliosa) and the introduced mallard.'),
}
# Species with no establishment flag on iNaturalist for New Zealand: filled in by the pack lead (well-known status, not separately sourced).
GAPFILL = {
    'new-zealand-pigeon': 'endemic', 'tui': 'endemic', 'red-crowned-kakariki': 'native', 'new-zealand-red-admiral': 'endemic',
    'new-zealand-common-cushion-star': 'native', 'kawakawa': 'endemic', 'hounds-tongue-fern': 'native', 'hangehange': 'endemic',
    'wellington-green-gecko': 'endemic',
}


def origin(slug, est):
    est = est or {}
    if slug in OVERRIDE:
        st, note = OVERRIDE[slug]
        return {'status': st, 'introduced': False if st != 'hybrid' else None, 'basis': 'pack lead correction of the iNaturalist flag', 'note': note}
    if est.get('introduced'):
        return {'status': 'introduced', 'introduced': True, 'basis': 'iNaturalist establishment means for New Zealand', 'note': None}
    if est.get('endemic'):
        return {'status': 'endemic', 'introduced': False, 'basis': 'iNaturalist establishment means for New Zealand', 'note': None}
    if est.get('native'):
        return {'status': 'native', 'introduced': False, 'basis': 'iNaturalist establishment means for New Zealand', 'note': None}
    if slug in GAPFILL:
        return {'status': GAPFILL[slug], 'introduced': False, 'basis': 'not flagged on iNaturalist; classified by the pack lead from general knowledge', 'note': None}
    return {'status': 'unknown', 'introduced': None, 'basis': 'no establishment flag found', 'note': None}
