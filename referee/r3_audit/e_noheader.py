"""H2 plates without a DSS header: day shift chosen from the plate-list HA, with residuals; first/last corrected dates."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{ROOT}/src')
import csv, numpy as np, h2_nuclear as N
from datefix import day_shift
P = N.load_plates('dss'); hdr = {r['region'] for r in csv.DictReader(open(f'{ROOT}/data/plates.csv'))}
rest = [r for r in P if r['reg'] not in hdr and 1 <= r['num'] <= 643]
sh, res = day_shift([r['t'].isoformat() for r in rest], [r['ra'] for r in rest], [r['dec'] for r in rest], [r['ha'] for r in rest], 'J2000')
for r, s, e in zip(rest, sh, res): print(r['reg'], r['t'], 'shift', s, 'resid %.2f' % e)
C = N.load_plates()
U = sorted(p['date'] for p in C if 1 <= p['num'] <= 643)
print('corrected first/last POSSI-E 1..643 dates', U[0], U[-1], 'n', len(U))
# also: plate-list HA rule on ALL 644 vs header rule
allsh, allres = day_shift([r['t'].isoformat() for r in P if 1 <= r['num'] <= 643], [r['ra'] for r in P if 1 <= r['num'] <= 643],
                          [r['dec'] for r in P if 1 <= r['num'] <= 643], [r['ha'] for r in P if 1 <= r['num'] <= 643], 'J2000')
H = {r['region']: int(r['day_shift']) for r in csv.DictReader(open(f'{ROOT}/data/plates.csv'))}
regs = [r['reg'] for r in P if 1 <= r['num'] <= 643]
print('plate-list rule vs header rule disagreements:', [(g, s, H[g]) for g, s in zip(regs, allsh) if g in H and s != H[g]])
