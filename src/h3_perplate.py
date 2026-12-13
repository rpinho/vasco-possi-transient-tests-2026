"""Descriptive per-plate H3 counts on the real catalog (after unsealing; R1 asked for per-plate contributions).
python src/h3_perplate.py -> results/h3_per_plate.csv. No null, no p-value: H3 is INCONCLUSIVE (FREEZE_AMENDMENTS A3)."""
import os, sys, csv
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from h1_shadow import load
from h3_align import real_catalog, lines_on_plate, PRIMARY

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = load(); cat, hs = real_catalog(P)
rows = []
for pl, (x, y) in zip(P, cat):
    L = lines_on_plate(x, y, **PRIMARY)
    rows.append(dict(reg=pl['reg'], n=len(x), A3=sum(len(s) >= 3 for s in L), A4=sum(len(s) >= 4 for s in L),
                     A5=sum(len(s) >= 5 for s in L), max_line=max((len(s) for s in L), default=0)))
with open(f'{ROOT}/results/h3_per_plate.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
A4 = np.array([r['A4'] for r in rows]); n = np.array([r['n'] for r in rows])
o = np.argsort(-A4)
print('totals', {k: sum(r[k] for r in rows) for k in ('A3', 'A4', 'A5')})
print('top A4 plates', [(rows[i]['reg'], int(A4[i]), int(n[i])) for i in o[:10]])
print('share of A4 in top 10 plates', A4[o[:10]].sum() / A4.sum())
print('spearman A4 vs n', __import__('scipy.stats', fromlist=['spearmanr']).spearmanr(A4, n)[0])
