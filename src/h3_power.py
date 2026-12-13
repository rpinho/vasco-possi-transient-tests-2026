"""A2 (pre-outcome): power of the H3 statistics vs number of planted glint lines."""
import os, sys, json, numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import h3_align as H
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def job(args):
    seed, m, cat, hs = args
    rng = np.random.default_rng(seed)
    base = H.null_rotate(cat, rng); c, pl = H.plant_lines(base, hs, rng, m, 'glint')
    A, mx = H.stats(c)
    return A[4], A[5], max(mx)

if __name__ == '__main__':
    P = H.load(); cat, hs = H.real_catalog(P)
    ref = H.null_dist(cat, hs, 'b', 200, seed0=1000)          # same seeds as the controls' reference
    r4 = np.array([r[0][4] for r in ref]); r5 = np.array([r[0][5] for r in ref]); rm = np.array([r[1] for r in ref])
    out = dict(ref=dict(A4=[float(r4.mean()), float(r4.std())], A5=[float(r5.mean()), float(r5.std())],
                        maxline_q=[float(q) for q in np.percentile(rm, [50, 95, 99])]))
    for m in (20, 50, 100, 200):
        with ProcessPoolExecutor(4) as ex:
            res = list(ex.map(job, [(H.SEED + 9000 + 100 * m + i, m, cat, hs) for i in range(50)]))
        a4 = np.mean([H.ptail(x[0], r4) < 0.05 for x in res]); a5 = np.mean([H.ptail(x[1], r5) < 0.05 for x in res])
        mx = np.mean([H.ptail(x[2], rm) < 0.05 for x in res])
        out[str(m)] = dict(A4=float(a4), A5=float(a5), maxline=float(mx)); print(m, out[str(m)], flush=True)
    json.dump(out, open(f'{ROOT}/results/h3_power.json', 'w'), indent=1)
