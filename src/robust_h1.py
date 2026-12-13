"""Post-hoc robustness of the H1 primary (not frozen): (a) dihedral centre = DSS header centre instead of the
control-point midrange; (b) Earth radius 6378.137 km and 6371+100 km (atmosphere); (c) leave-one-plate-out over the
relevant plates."""
import os, sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as G, h1_shadow as H
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = H.load(); out = {}
rng = np.random.default_rng(H.SEED)
P2 = [dict(pl, cx=0.0, cy=0.0) for pl in P]
r, _ = H.analyse(P2, H.geom_primary(), rng=rng, boot=0); out['header_centre'] = {k: r[k] for k in ('O', 'null_mean', 'R1', 'R1_lo', 'R1_hi', 'p1_deficit')}
for re in (6378.137, 6471.0):
    g = dict(H.geom_primary(), re=re); r, _ = H.analyse(P, g, rng=rng, boot=0)
    out[f're_{re}'] = {k: r[k] for k in ('O', 'null_mean', 'R1', 'R1_lo', 'R1_hi', 'p1_deficit')}
r, cnt = H.analyse(P, H.geom_primary(), rng=rng, boot=0)
regs = [p['reg'] for p in r['per_plate']]
loo = {}
for i, reg in enumerate(regs):
    c = np.delete(cnt, i, axis=0); t = H.n1_test(c, 20000, rng)
    loo[reg] = {k: t[k] for k in ('O', 'null_mean', 'R1', 'p1_deficit')}
out['leave_one_plate_out'] = loo
out['per_plate_primary'] = r['per_plate']
json.dump(out, open(f'{ROOT}/results/h1_robust_posthoc.json', 'w'), indent=1)
for k, v in out.items():
    if k != 'per_plate_primary': print(k, v)
