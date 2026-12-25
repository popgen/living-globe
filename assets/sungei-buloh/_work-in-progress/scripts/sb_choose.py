"""Record choices made by eye from the contact sheets. Usage: choose.py slug 'idx:pose:faces[:note];...' 'refs comma list'"""
import sys, json, os
P = '/home/claude/packs/sungei-buloh/work/data/choices.json'
ch = json.load(open(P)) if os.path.exists(P) else {}
args = sys.argv[1:]
for i in range(0, len(args), 3):
    slug, cuts, refs = args[i], args[i + 1], args[i + 2]
    cl = []
    for c in [x for x in cuts.split(';') if x.strip()]:
        parts = c.split(':'); cl.append({'idx': int(parts[0]), 'pose': parts[1], 'faces': parts[2], 'note': (parts[3] or None) if len(parts) > 3 else None, 'erase': parts[4] if len(parts) > 4 and parts[4] else None})
    ch[slug] = {'cutouts': cl, 'refs': [int(x) for x in refs.split(',') if x.strip()]}
json.dump(ch, open(P, 'w'), indent=1)
print(len(ch), 'species chosen')
