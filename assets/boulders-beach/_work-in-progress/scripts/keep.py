#!/usr/bin/env python3
"""Approve site photos by index (position among ok downloads in site.json). Usage: keep.py idx=topic idx=topic ...   (topic '-' = drop)"""
import sys, json
W = '/home/claude/packs/boulders-beach/work/commons'
st = json.load(open(W + '/site.json', encoding='utf-8')); ok = [t for t, r in st.items() if r.get('ok')]
keep = json.load(open(W + '/keep.json', encoding='utf-8'))
try: drop = json.load(open(W + '/drop.json', encoding='utf-8'))
except Exception: drop = {}
for a in sys.argv[1:]:
    i, tp = a.split('=', 1); t = ok[int(i)]; note = None
    if ':' in tp: tp, note = tp.split(':', 1)
    if tp == '-': keep.pop(t, None); drop[t] = note or 'dropped on viewing'
    else: keep[t] = {'topic': tp, **({'note': note} if note else {})}; drop.pop(t, None)
json.dump(keep, open(W + '/keep.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False); json.dump(drop, open(W + '/drop.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('keep', len(keep), 'drop', len(drop), 'downloaded', len(ok))
