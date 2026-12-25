"""Download the iNaturalist 'large' (1024 px) size of every chosen candidate and reference photo."""
import sys,json,os,concurrent.futures as cf
sys.path.insert(0,'/home/claude/packkit'); sys.path.insert(0,'/home/claude/packs/half-moon-island/work/scripts')
from ratelimit import inat_photo
from picks import CUT,REF
W='/home/claude/packs/half-moon-island/work/'; C=json.load(open(W+'data/cands.json'))
jobs=[]
for slug in set(CUT)|set(REF):
    os.makedirs(f'{W}large/{slug}',exist_ok=True)
    for i in sorted(set(CUT.get(slug,[]))|set(REF.get(slug,[]))):
        fn=f'{W}large/{slug}/{i:03d}.jpg'
        if not os.path.exists(fn): jobs.append((fn,C[slug]['cands'][i]['url_square'].replace('/square.','/large.')))
def get(j):
    try: open(j[0],'wb').write(inat_photo(j[1])); return 1
    except Exception as e: print('ERR',j[0],repr(e)[:80],flush=True); return 0
with cf.ThreadPoolExecutor(3) as ex: n=sum(ex.map(get,jobs))
print('downloaded',n,'of',len(jobs))
