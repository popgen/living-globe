import json
W='/home/claude/packs/plitvice-lakes/work/commons/'
T = {
'veliki-slap': ["Aerial view of the Big Waterfall at Plitvica stream in Croatia (48607659011).jpg","Plitvice, veliki slap.jpg","Lika-Senj (HR), Plitvicer Seen, Veliki Slap -- 2022 -- 0285.jpg","Canyon of the Lower Lakes with Veliki Slap, Plitvice Lakes (IMG 5269).jpg","Veliki vodopad Plitvička jezera.jpg"],
'lower-lakes': ["PlitvicerSeenUntereSeen.jpg","Plitvice lakes waterfalls from top.jpg","Plitvice Lakes, Canyon, Lower Lakes.JPG","Lika-Senj (HR), Plitvicer Seen, Milanovac -- 2022 -- 0257.jpg","Emerald lake with a duck and a cave in the cliff, Plitvice Lakes (IMG 5299).jpg","Velike Kaskade near cave.jpg","Plitvice Lakes, Barrier between Gavanovac and Kaluderovac.JPG","Gavanovac Lake, September 2023.jpg","Pogled na Plitvice.jpg","Lower lakes, Plitvice national park.jpg"],
'supljara-cave': ["J32 115 Špilija Šupljara.jpg","J32 081 Špilija Šupljara, Velike Kaskade.jpg","Cave Šupljara.jpg","Plitvice cave.jpg","K00 047 Špilija Šupljara.jpg","Kaluđerovac Lake and Cave.jpg"],
'kozjak-and-boat': ["Electric boat crossing Lake Kozjak, Plitvice Lakes (IMG 5319).jpg","Ferry crossing on Plitvice lakes.jpg","Lika-Senj (HR), Plitvicer Seen, Kozjak -- 2022 -- 0248.jpg","Pleasure boats in the park.jpg","Pier and transparent lake in the park.jpg","Pleasure ferry.jpg"],
'upper-lakes': ["Lika-Senj (HR), Plitvicer Seen, Galovac -- 2022 -- 0166.jpg","Lika-Senj (HR), Plitvicer Seen, Gradinsko -- 2022 -- 0038.jpg","Panorama of the upper lake.jpg","Lake with a row of waterfalls, Plitvice Lakes (IMG 5311).jpg","Curtain of waterfalls over a clear pool, Plitvice Lakes (IMG 5345).jpg","Batinovac Lake.jpg","GORNJA JEZERA PLITVICKA JEZERA.jpg","Kleiner Wasserfall am See Gradinsko Jezero im Nationalpark Plitvicer Seen, Kroatien (48670451072).jpg","Cascades among the trees by a turquoise lake, Plitvice Lakes (IMG 5312).jpg"],
'boardwalks': ["Boardwalk over cascades.jpg","Boardwalk over barrier between lakes.jpg","Wooden path along the lake Galovac.jpg","Boardwalk along a cliff over a blue pool, Plitvice Lakes (IMG 5309).jpg","Boardwalk over waterfall.jpg","Boardwalk past a cave and rushing water, Plitvice Lakes (IMG 5304).jpg","Wooden path over lake in Plitvice Lakes National Park.jpg","Mass of tourists on boardwalk near waterfalls.jpg","Croatie, Plitvice (Plitvička jezera), Sentier au-dessus des eaux vives entre les lacs Galovac et Gradinsko (39727793333).jpg","Boardwalk at Velike Kaskade.jpg","Walking across the turquoise pond (Unsplash).jpg"],
'travertine': ["Travertine - Calcium-carbonate-encrusted, Plitvice Lakes National Park.jpg","Tufa in Plitvice.jpg","Cascade over mossy travertine, Plitvice Lakes (IMG 5282).jpg","20130608 Plitvice Lakes National Park 287.jpg","Nahaufnahme von kleinem Wasserfall im Nationalpark Plitvicer Seen, Kroatien (48669960638).jpg","20130608 Plitvice Lakes National Park 289.jpg","Fallen tree (739753395).jpg","Waterfall in plitvicka romanceor 3.jpg"],
'clear-water': ["Crystal-clear water beside the boardwalk, Plitvice Lakes (IMG 5327).jpg","Croatia-00868 - Crystal Clear Waters (9453291906).jpg","Forest lagoon with a crystal clear water in Plitvice Lakes National Park, Croatia (48670452377).jpg","Cristal clear water in Lake Plitvica.jpg","Patka - Nacionalni park Plitvička jezera.jpg","Duck on the lake.jpg"],
'autumn': ["Autumn Colors at Plitvice Lakes.jpg","Plitvica in Autumn 1459.JPG","Autumn at Plitvice Lakes.jpg","Plitvica in Autumn 1245.JPG","Plitvica in Autumn 1416.JPG","Colorful lake shore (Unsplash).jpg","Plitvica in Autumn 1398.JPG","Plitvice Lakes National Park BW 2014-10-13 13-27-52 stitch.jpg"],
'snow-and-ice': ["Plitvice lakes in winter time.jpg","Plitvička jezera-zamrznuti slapovi.jpg","Nationalpark Plitvicer Seen Schnee.JPG","Frozen by Plitvice Lakes National Park.jpg","Plitvice zimi.jpg","Galerija ledenih umjetnina.jpg","Winterwonderland.jpg","Veliki slap in late March.jpg","Plitvice.zima.jpg","RAPH2893-Edit.jpg"],
'spring-high-water': ["Fifty shades of green - Spring at Plitvice laked 01.jpg","Plitvička Jezera, 21.04.2013 - panoramio (21).jpg","Velike Kaskade late March.jpg","Sastavci and Veliki slap late March.jpg","Plitvička Jezera, 21.04.2013 - panoramio (30).jpg"],
'mist-and-light': ["Misty big Lake (42602580482).jpg","Plitvice magla.jpg","Rainbow at Plitvice Lakes.jpg","Morning mood.jpg","Mirror of all.jpg"],
'forest-and-trails': ["Plitvice forest.jpg","Trails in the Plitvice Lakes National Park.jpg","Walkway between trees in the Plitvice Lakes National Park.jpg","Trees in Plitvice late March.jpg","Bosque en Plitvice.jpg"],
'landscape': ["Luftbild von Plitvicer Seen in Kroatien (48607638371).jpg","Aerial view of Plitvice Lakes National Park, Croatia (48607279018).jpg","Plitvicer Seeen Übersicht in Kroatien (48669921353).jpg","Plitvice Lake Pano 4a.jpg"],
'streams-and-rivers': ["Water flowing through a narrow passage at Plitvice Lakes National Park in Croatia (DSC 0348).jpg","Plitvice Lakes, Croatia, Korana Canyon.JPG","Creek in Plitvice Lakes National Park, Croatia (48669946558).jpg","The river Plitvica.jpg"],
'transport': ["Mercedes Unimog tourist transportation vehicles in Plitvice Lakes National Park, Croatia (48670425762).jpg"],
}
# round-robin so every topic gets its first picks early
out=[]; i=0
while True:
    row=[(k,v[i]) for k,v in T.items() if i<len(v)]
    if not row: break
    out+= [{'title':t,'topic':k} for k,t in row]; i+=1
import os
p=W+'select.json'
old=json.load(open(p)) if os.path.exists(p) else []
have={s['title'] for s in old}
old+=[s for s in out if s['title'] not in have]
json.dump(old,open(p,'w'),indent=1,ensure_ascii=False); print(len(old),'selected')
