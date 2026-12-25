"""My viewing notes for Commons site photos: index in data/commons_index.json -> (category, folder, location slug, subject, what the photo shows, note). Writes data/commons_choice.json."""
import json
W = '/home/claude/packs/sungei-buloh/work/'
idx = json.load(open(W + 'data/commons_index.json'))
F, E = 'features', 'environment'
C = {
 0: (F, 'johor-strait-view', 'johor-strait-view', 'Kelong and mangrove on the Johor Strait', 'A lone mangrove tree with exposed prop roots at the water edge and a kelong (offshore fishing platform on stilts) beyond, on the Johor Strait', 'Black-and-white photograph.'),
 1: (F, 'kingfisher-pod', 'kingfisher-pod', 'Kingfisher Pod', 'The Kingfisher Pod on the Coastal Trail: a teardrop-shaped slatted timber shelter on steel columns, reached by a raised walkway, with the Johor Strait behind', None),
 3: (F, 'visitor-centre', 'visitor-centre', 'Freshwater pond by the Visitor Centre', 'Shallow pond with water lilies beside a curving path near the Visitor Centre on Kranji Way', None),
 4: (F, 'coastal-trail', 'coastal-trail', 'Observation pod on the Coastal Trail', 'Close view of one of the woven-timber, teardrop-shaped observation pods among trees', 'The Commons page does not say which pod this is.'),
 5: (F, 'wetland-centre', 'wetland-centre', 'Entrance sign', 'The carved green "Sungei Buloh Wetland Reserve" sign set in planting at the entrance', None),
 6: (F, 'main-bridge', 'main-bridge', 'View from the Main Bridge', 'Looking along the tidal river Sungei Buloh Besar from the Main Bridge: brown water at high tide between mangrove banks, with buildings across the strait in the distance', None),
 7: (F, 'wetland-centre', 'wetland-centre', 'Wetland Centre entrance', 'The timber-and-tile Wetland Centre building with its boardwalk approach and railings', None),
 8: (F, 'wetland-centre', 'wetland-centre', 'Boardwalk path by the entrance', 'A timber boardwalk path curving into trees past a small sign', None),
 9: (F, 'buloh-tidal-ponds', 'buloh-tidal-ponds', 'Tidal pond with the Aerie tower beyond', 'A tidal pond at high water under cumulus cloud, mangrove on the far bank and the Aerie observation tower rising above the trees', None),
 11: (E, 'mangrove-and-tides', None, 'Mangrove at high tide', 'A mangrove-lined channel at high tide: water up to the leaves, no mud showing, clouds reflected', None),
 12: (E, 'landscape', None, 'Wetland vegetation from above', 'View across mangrove crowns and a weed-covered pond', None),
 13: (E, 'landscape', None, 'Tidal pond among mangroves from above', 'Raised view of a tidal pond ringed by mangrove, clouds reflected in brown water', None),
 14: (F, 'johor-strait-view', 'johor-strait-view', 'Tree-top view to Johor Bahru', 'View over mangrove crowns and a mudflat to the Johor Bahru skyline across the strait', None),
 15: (E, 'mangrove-and-tides', None, 'Mangrove at low tide', 'A mangrove creek at low tide: exposed grey mud and a shallow channel under overhanging trees', None),
 16: (F, 'johor-strait-view', 'johor-strait-view', 'Johor Bahru across the strait', 'Green water of the Johor Strait under heavy cloud with the Johor Bahru waterfront towers on the horizon', None),
 17: (F, 'johor-strait-view', 'johor-strait-view', 'Johor Bahru across the strait', 'The Johor Strait with the Johor Bahru skyline, broken cloud and a patch of blue sky', None),
 18: (F, 'buloh-tidal-ponds', 'buloh-tidal-ponds', 'Tidal pond framed by trees', 'A still tidal pond reflecting the mangrove on its far bank, framed by overhanging branches', None),
 19: (E, 'mudflats', None, 'Tidal creek at low tide', 'A winding drainage channel cut through bare mud at low tide between mangrove stands', 'Black-and-white photograph.'),
}
import sys
exec(open(W + 'scripts/sb_site_choice_more.py').read()) if __import__('os').path.exists(W + 'scripts/sb_site_choice_more.py') else None
out = {}
for i, (cat, fol, loc, subj, seen, note) in sorted(C.items()):
    out[idx[i]] = {'cat': cat, 'folder': fol, 'location': loc, 'subject': subj, 'seen': seen, 'note': note}
json.dump(out, open(W + 'data/commons_choice.json', 'w'), indent=1, ensure_ascii=False); print(len(out), 'site photos chosen')
