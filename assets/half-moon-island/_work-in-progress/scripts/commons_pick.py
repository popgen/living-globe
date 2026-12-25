"""Candidate Commons files (titles from the Half Moon Island category pages), in download priority order."""
import json,re,html,glob
P=[
# features first
"Half Moon Island boat wreck.jpg","Whaling Dory (52005117834).jpg","Whaler & Chinstraps (3433510531).jpg","Whaler & Discovery (3434319078).jpg",
"Base Cámara.jpg","Cámara Base on the Half Moon Island.jpg","Cámara-Base.jpg","Cámara Base in South Shetland.jpg","Antarctic Majesty (24822579812).jpg","Descarga para la base Cámara.jpg","Repliege de la Base Cámara.jpg",
"Menguante Cove (52004246021).jpg","Rocky Beach (52015865080).jpg","Parallel gravel bars of Half Moon Island.jpg",
"Antarctic Majesty (24572912769).jpg","Antarctic Majesty (24914240526).jpg","Antarctic Majesty (24940512075).jpg","Half Moon Island, Antarctica. (24313656613).jpg","Half Moon Island, Antarctica. (24313663373).jpg","Half Moon Island, Antarctica. (24572875549).jpg",
"Chinstrap Penguin Colony (52011633465).jpg","Chinstrap Penguins (52006459212).jpg","Chinstrap Penguins (52008742843).jpg","Chinstrap Penguins (52010798176).jpg","Penguin Chick (52013718381).jpg","Penguin Chicks Begging (52013522599).jpg","Penguin Feeding Chick (52011716094).jpg","Penguins Moulting (52010688931).jpg","Penguins Trumpeting (52005146956).jpg",
"Fur Seals (52016434117).jpg","Fur Seals (52016556245).jpg","Igneous Rock Outcrop (52005785132).jpg","Igneous Rock Outcrop (52006567544).jpg","Burgas Peninsula (52014948975).jpg","Greenwich Island (52016654952).jpg","Half Moon Island (52015871109).jpg",
"Pygoscelis antarcticus on the Half Moon Island - 53601423993.jpg","Pygoscelis antarcticus on the Half Moon Island 01.jpg","Pygoscelis antarcticus on the Half Moon Island 02.jpg","Pygoscelis antarcticus on the Half Moon Island 03.jpg",
"Halfmoon Island 2023-12 a.jpg","Halfmoon Island 2023-12 b.jpg","00 2023 Antarktis Südshetlandinseln - Half Moon Island.jpg","A Half Moon Island.jpg","2024 Half Moon Island - by 2eight - 9SC4668.jpg","1 Pinguine auf Half Moon Island.jpg",".00 1405 Pinguins in der Antarktis.jpg","0046 Tiere der Antarktis.jpg",".00 8021 Icebergs in Antarctica.jpg",
"Half-Moon-Island.jpg","Half-Moon.jpg","Huron.jpg","Kukeri.jpg","Nestinari-Livingston.jpg","Varna-Livingston.jpg","Parvomay-Greenwich.jpg","Greenwich.jpg",
"Isla de la Media Luna 2.jpg","Isla de la Media Luna 8.jpg","Isla de la Media Luna 1.jpg","Isla de la Media Luna 3.jpg","Isla de la Media Luna 6.jpg","Isla de la Media Luna 10.jpg","Isla de la Media Luna 14.jpg","Isla Media Luna, 1960.jpg",
"Half Moon Bay Antarctica (33460789318).jpg","Half Moon Bay Antarctica 2 (46613345474).jpg","Half Moon Bay 02 23a (3434300548).jpg","Half Moon Bay 02 24a (3434300776).jpg",
"Chinstrap Penguins Half Moon Island Antarctica (46421797415).jpg","Chinstrap Penguins Half Moon Island Antarctica 10 (32394789727).jpg","Chinstrap Penguins Half Moon Island Antarctica 11 (40371513433).jpg","Chinstrap Penguins Half Moon Island Antarctica 4 (40371520443).jpg","Chinstrap Penguins Half Moon Island Antarctica 9 (40371515083).jpg","Chinstrap Seal Half Moon Island Antarctica (47284180972).jpg",
"HM Sunset HDR (3433520715).jpg","HM2 Sunset 02 (3434311564).jpg","HM2 Sunset 03 (3434312366).jpg","HM2 Sunset 05 (3434316332).jpg","HM2 03 Glacier Calving (3434319972).jpg","HM2 01 (3433509955).jpg","HM2 07aHDR (3434328826).jpg","HM2 10 (3433513161).jpg","HM2 12 HDR (3433521861).jpg","HM2 14 (3434321854).jpg","HM2 16 (3434322210).jpg","HM2 18 (3433515293).jpg","HM2 23 (3434324962).jpg",
"Half Moon Island 01 HDR (3403931429).jpg","Half Moon Island 02 HDR (3404743080).jpg","Half Moon Island 03 HDR (3404732686).jpg","Half Moon Island 06 (3403547695).jpg","Half Moon Island 15 (3404359958).jpg","Half Moon Island 22 (3404361340).jpg","Half Moon Island 24 (3403550811).jpg","Half Moon Island 30 (3403551769).jpg","Half Moon Island 34a HDR (3404793752).jpg","Half Moon Island 37 (3403552361).jpg","Half Moon Island 45 (3404789814).jpg","Half Moon Island 48.jpg","Half Moon Island 5 HDR (3404739840).jpg","Evidence that people did go ashore (3403553199).jpg",
"Half Moon Island, Antarctica. (24309905734).jpg","Half Moon Island, Antarctica. (24309906464).jpg","Half Moon Island, Antarctica. (24309908324).jpg","Half Moon Island, Antarctica. (24313662113).jpg","Half Moon Island, Antarctica. (24645017860).jpg","Half Moon Island, Antarctica. (24645027160).jpg","Half Moon Island, Antarctica. (24822550182).jpg","Half Moon Island, Antarctica. (24847180821).jpg","Half Moon Island, Antarctica. (24914212366).jpg","Half Moon Island, Antarctica. (24914215426).jpg",
"Antarctic Majesty (24572895969).jpg","Antarctic Majesty (24645049490).jpg","Antarctic Majesty (24822576862).jpg","Antarctic Majesty (24847209261).jpg","Antarctic Majesty (24940521495).jpg",
"Half Moon Island, Antarctica. Chinstrap Penguin (24309897274).jpg","Half Moon Island, Antarctica. Chinstrap Penguin (24572870139).jpg","Half Moon Island, Antarctica. Chinstrap Penguin (24914205456).jpg",
"Chinstraps 01 (3434292696).jpg","Chinstraps 04 (3433489037).jpg","Gentoo Penguin 01 (3433487941).jpg","Snowy Sheathbill 06 (3434320574).jpg","South Polar Skua 01 (3434319336).jpg","Watership Down 20161215 221258.jpg",
]
# raw (percent-encoded) thumb paths straight from the gallery HTML
raw={}
for fn in sorted(glob.glob('/home/claude/packs/half-moon-island/work/commons/Category_*.html')):
    h=open(fn).read().replace('&#95;','_')
    for m in re.finditer(r'<li class="gallerybox".*?</li>',h,re.S):
        b=m.group(0); t=re.search(r'class="galleryfilename[^"]*"[^>]*title="File:([^"]+)"',b)
        s=re.search(r'src="https://(?:upload|thumb)\.wikimedia\.org/wikipedia/commons/thumb/([0-9a-f]/[0-9a-f]{2}/[^/"]+)/',b)
        w=re.search(r'data-file-width="(\d+)"',b); hh=re.search(r'data-file-height="(\d+)"',b)
        if t and s: raw.setdefault(html.unescape(t.group(1)),{'rawpath':s.group(1),'w':int(w.group(1)),'h':int(hh.group(1))})
if __name__=='__main__':
    miss=[t for t in P if t not in raw]; print(len(P),len(set(P)),'missing',miss)
