"""Write references/research-notes.md: the lead's summary (work/data/notes_summary.md, hand-written) followed by every researcher's confidence note."""
import sys, os
sys.path.insert(0, '/home/claude/packs/zealandia/work/scripts')
from common import *
R = PACK + 'references/research/'
def md(s): return (str(s) if s is not None else '').replace('\n', ' ').strip()
out = [open(DATA + 'notes_summary.md', encoding='utf-8').read().rstrip(), '', '# Researchers\' notes, entry by entry', '',
       'Copied from the `confidence_notes` field of each research entry. Entries with no note are left out.', '']
T = [('birds', 'Birds'), ('animals_vertebrates', 'Mammals, reptiles, amphibians and fish'), ('animals_invertebrates', 'Invertebrates and marine animals'), ('plants', 'Plants and fungi'), ('lead_supplement', 'Signature species added by the pack lead'), ('place', 'The place and its features')]
n = 0
for f, title in T:
    p = R + f + '.json'
    if not os.path.exists(p): continue
    ents = [e for e in json.load(open(p)) if isinstance(e, dict) and e.get('confidence_notes')]
    if not ents: continue
    out += [f'## {title}', '']
    for e in ents:
        out.append(f"- **{md(e.get('common_name') or e.get('name') or e.get('slug'))}**: {md(e['confidence_notes'])}"); n += 1
    out.append('')
p = R + 'atmosphere.json'
if os.path.exists(p):
    at = json.load(open(p)); rows = [(k, v.get('confidence_notes')) for k, v in at.items() if isinstance(v, dict) and v.get('confidence_notes')]
    if isinstance(at.get('confidence_notes'), str): rows.append(('overall', at['confidence_notes']))
    if rows:
        out += ['## Climate, light, seasons and sound', ''] + [f"- **{k.replace('_', ' ')}**: {md(v)}" for k, v in rows] + ['']; n += len(rows)
open(PACK + 'references/research-notes.md', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('research-notes.md written with', n, 'notes')
