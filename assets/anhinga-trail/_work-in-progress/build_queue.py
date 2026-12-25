import json,re
W='/home/claude/packs/anhinga-trail/work/'
P=json.load(open(W+'cut_priority.json'))
gm=json.load(open('/home/claude/globe/assets/wildlife/manifest.json'))
M={'cormorant':'double-crested-cormorant','alligator':'american-alligator','red-bellied-cooter':'florida-red-bellied-cooter','softshell-turtle':'florida-softshell-turtle','lubber-grasshopper':'eastern-lubber-grasshopper'}
have={M.get(re.sub(r'-2$','',g['id']),re.sub(r'-2$','',g['id'])) for g in gm}
none=[s for s in P if s not in have]
T1=[(s,k) for s in none for k in P[s][:2]]
T2=[('anhinga',21),('anhinga',18),('purple-gallinule',19),('double-crested-cormorant',21),('double-crested-cormorant',25),('great-blue-heron',15),('great-egret',22),('great-egret',21),
    ('green-heron',24),('green-heron',4),('black-vulture',5),('wood-stork',16),('wood-stork',13),('white-ibis',15),('tricolored-heron',1),('tricolored-heron',25),
    ('american-alligator',2),('american-alligator',18),('american-alligator',21),('american-alligator',6),('florida-red-bellied-cooter',1),('florida-softshell-turtle',18),
    ('florida-gar',19),('florida-gar',22),('florida-gar',0),('eastern-lubber-grasshopper',16),('eastern-lubber-grasshopper',15),('halloween-pennant',3),('eastern-pondhawk',8),('eastern-pondhawk',18),
    ('white-peacock',5),('brown-anole',0),('red-winged-blackbird',12),('swallow-tailed-kite',23),('little-blue-heron',9),('turkey-vulture',4),('red-shouldered-hawk',19),('red-shouldered-hawk',24)]
T3=[(s,k) for s in none for k in P[s][2:4]]
T4=[(s,k) for i in range(0,14,2) for s in P for k in P[s][i:i+2]]
EXTRA=json.load(open(W+'cut_queue_front.json')) if __import__('os').path.exists(W+'cut_queue_front.json') else []
out=[];seen=set()
for x in [tuple(e) for e in EXTRA]+T1+T2+T3+T4:
    if x not in seen: seen.add(x); out.append(list(x))
json.dump(out,open(W+'cut_queue.json','w'))
print('queue',len(out),'tiers',len(T1),len(T2),len(T3),len(T4))
