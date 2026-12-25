"""Background removal for animal candidates (site: plitvice-lakes).
Which candidates to cut comes from data/cut_select.json {slug: [1-based candidate indexes]}, written after viewing the photos,
so the shared CPU is spent only on promising photos. Species cut before this file existed (first 12 candidates each) count as done.
Takes the machine-wide heavy_cpu lock for at most 60 images at a time, decides the batch only once it holds the lock,
and runs it in a short-lived worker so no model memory is held while waiting."""
import sys, json, os, time, subprocess
sys.path.insert(0, '/home/claude/packkit')
from ratelimit import heavy_cpu
W = '/home/claude/packs/plitvice-lakes/work/'
HJ = W + 'data/harvest.json'; CJ = W + 'data/cut.json'; SJ = W + 'data/cut_select.json'
cut = json.load(open(CJ)) if os.path.exists(CJ) else {}
BATCH = 60
def pending():
    h = json.load(open(HJ)); sel = json.load(open(SJ)) if os.path.exists(SJ) else {}
    pend = []; unscreened = 0
    for slug, v in h.items():
        if not v['folder'].startswith('wildlife'): continue
        if slug not in sel:
            if len(cut.get(slug, {})) < 12: unscreened += 1
            continue
        for n in sel[slug]:
            r = v['candidates'][n - 1]
            if str(r['photo_id']) not in cut.get(slug, {}): pend.append([slug, r['large_file'], r['photo_id']])
    return pend, unscreened
while True:
    pend, unscreened = pending()
    if not pend:
        if unscreened == 0: break
        time.sleep(15); continue
    t0 = time.time()
    with heavy_cpu():
        t1 = time.time()
        pend, unscreened = pending()          # include anything screened while waiting
        batch = pend[:BATCH]
        json.dump(batch, open(W + 'data/cut_jobs.json', 'w'))
        if os.path.exists(W + 'data/cut_res.json'): os.remove(W + 'data/cut_res.json')
        if batch: subprocess.run([sys.executable, '-I', W + 'scripts/plitvice_cut_worker.py', W + 'data/cut_jobs.json', W + 'data/cut_res.json'], timeout=1500)
    try: res = json.load(open(W + 'data/cut_res.json'))
    except Exception: res = []
    for slug, rec in res: cut.setdefault(slug, {})[str(rec['photo_id'])] = rec
    if batch and not res:
        for slug, lf, pid in batch: cut.setdefault(slug, {})[str(pid)] = {'photo_id': pid, 'ok': False, 'err': 'worker produced nothing'}
    json.dump(cut, open(CJ + '.tmp', 'w'), indent=1); os.replace(CJ + '.tmp', CJ)
    print(f'{time.strftime("%H:%M:%S")} batch {len(batch)} imgs ({len(res)} done), waited {t1 - t0:.0f}s for lock, ran {time.time() - t1:.0f}s; species so far {len(cut)}; still pending {len(pend) - len(batch)}; unscreened species {unscreened}', flush=True)
    time.sleep(3)
open(W + 'data/cut.DONE', 'w').write('done')
print('DONE')
