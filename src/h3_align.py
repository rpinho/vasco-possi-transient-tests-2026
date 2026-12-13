"""H3: aligned multiple-transient groups. See FREEZE.md section H3.

python src/h3_align.py controls  -> results/h3_controls.json  (no real-catalog statistic is computed)
python src/h3_align.py primary   -> results/h3_primary.json
python src/h3_align.py variants  -> results/h3_variants.csv
"""
import os, sys, json, time, csv
import numpy as np
from scipy.spatial import cKDTree
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as G
from h1_shadow import load, plane_local, SEED

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AS = 3600.0
PRIMARY = dict(smin=10.0, D=600.0, w=3.0)


def lines_on_plate(x, y, smin=10.0, D=600.0, w=3.0, kmin=3):
    """Maximal collinear sets (as sorted index tuples) of size >= kmin. x, y in arcsec."""
    n = len(x)
    if n < kmin: return []
    pts = np.c_[x, y]; tree = cKDTree(pts)
    pairs = tree.query_pairs(D, output_type='ndarray')
    if len(pairs) == 0: return []
    d = np.hypot(*(pts[pairs[:, 0]] - pts[pairs[:, 1]]).T)
    pairs = pairs[d >= smin]
    sets = set()
    half = D / 2
    for i, j in pairs:
        p, q = pts[i], pts[j]; m = (p + q) / 2; u = (q - p) / np.linalg.norm(q - p)
        cand = tree.query_ball_point(m, half + w)
        if len(cand) < kmin: continue
        c = np.array(cand); v = pts[c] - m
        al = v @ u; pe = np.abs(v[:, 0] * u[1] - v[:, 1] * u[0])
        ok = (np.abs(al) <= half) & (pe <= w)
        if ok.sum() < kmin: continue
        c = c[ok]; al = al[ok]
        o = np.argsort(al); c = c[o]; al = al[o]
        keep = [0]
        for t in range(1, len(c)):
            if al[t] - al[keep[-1]] >= smin: keep.append(t)
        if len(keep) >= kmin:
            sets.add(tuple(sorted(c[keep].tolist())))
    # maximal sets only
    S = sorted(sets, key=len, reverse=True); out = []
    for s in S:
        ss = set(s)
        if not any(ss <= set(o) for o in out): out.append(s)
    return out


def stats(cat, par=PRIMARY):
    """cat: list of (x, y) arrays per plate (arcsec). Returns A3, A4, A5 and per-plate max line size."""
    A = {3: 0, 4: 0, 5: 0}; mx = []
    for x, y in cat:
        L = lines_on_plate(x, y, **par)
        for k in A: A[k] += sum(1 for s in L if len(s) >= k)
        mx.append(max((len(s) for s in L), default=0))
    return A, mx


def real_catalog(P, cut=None):
    cat, hs = [], []
    for pl in P:
        sel = np.ones(len(pl['ra']), bool) if cut is None else cut(pl)
        x, y = plane_local(pl, pl['ra'][sel], pl['dec'][sel])
        cat.append((x * AS, y * AS)); hs.append(pl['h'] * AS)
    return cat, hs


def null_uniform(cat, hs, rng):
    return [(rng.uniform(-h, h, len(x)), rng.uniform(-h, h, len(x))) for (x, y), h in zip(cat, hs)]


def fof(x, y, link):
    n = len(x); parent = np.arange(n)
    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    for i, j in cKDTree(np.c_[x, y]).query_pairs(link):
        ri, rj = find(i), find(j)
        if ri != rj: parent[ri] = rj
    return np.array([find(i) for i in range(n)])


def null_rotate(cat, rng, link=600.0, groups=None):
    out = []
    for k, (x, y) in enumerate(cat):
        g = fof(x, y, link) if groups is None else groups[k]
        nx, ny = x.copy(), y.copy()
        for lab in np.unique(g):
            m = g == lab
            if m.sum() < 2: continue
            cx, cy = x[m].mean(), y[m].mean(); r = np.hypot(x[m] - cx, y[m] - cy)
            th = rng.uniform(0, 2 * np.pi, m.sum())
            nx[m] = cx + r * np.cos(th); ny[m] = cy + r * np.sin(th)
        out.append((nx, ny))
    return out


def thomas_cat(cat, hs, rng, nchild=4, sig=30.0):
    out = []
    for (x, y), h in zip(cat, hs):
        n = len(x); npar = max(1, int(np.ceil(n / nchild))); px, py = [], []
        while len(px) < npar:
            a = rng.uniform(-h, h, 4 * npar); b = rng.uniform(-h, h, 4 * npar)
            keep = rng.uniform(0, 2, len(a)) < 1 + np.maximum(np.abs(a), np.abs(b)) / h
            px += list(a[keep]); py += list(b[keep])
        px = np.repeat(np.array(px[:npar]), nchild)[:n]; py = np.repeat(np.array(py[:npar]), nchild)[:n]
        out.append((px + rng.normal(0, sig, n), py + rng.normal(0, sig, n)))
    return out


def plant_lines(cat, hs, rng, m=20, kind='glint'):
    cat = [(x.copy(), y.copy()) for x, y in cat]; planted = []
    for t in range(m):
        k = rng.integers(len(cat)); x, y = cat[k]; h = hs[k]
        if kind == 'glint':
            npt = int(rng.choice([4, 5])); jit = 1.0
            sp = rng.uniform(10, 120, npt - 1)
        else:   # scratch-like
            npt = int(rng.integers(6, 21)); jit = 2.0; sp = rng.uniform(10, 40, npt - 1)
        al = np.r_[0, np.cumsum(sp)]; al -= al.mean()
        th = rng.uniform(0, np.pi); c = rng.uniform(-h * 0.9, h * 0.9, 2)
        px = c[0] + al * np.cos(th) + rng.normal(0, jit, npt); py = c[1] + al * np.sin(th) + rng.normal(0, jit, npt)
        idx = np.arange(len(x), len(x) + npt)
        cat[k] = (np.r_[x, px], np.r_[y, py]); planted.append((k, idx))
    return cat, planted


def recovered(cat, planted, par=PRIMARY):
    rec = 0
    byplate = {}
    for k, idx in planted: byplate.setdefault(k, []).append(set(idx.tolist()))
    for k, sets in byplate.items():
        L = [set(s) for s in lines_on_plate(*cat[k], **par)]
        for s in sets:
            if any(len(s & l) >= 4 for l in L): rec += 1
    return rec / len(planted)


def _null_job(args):
    kind, seed, cat, hs, par = args
    rng = np.random.default_rng(seed)
    c = null_uniform(cat, hs, rng) if kind == 'a' else null_rotate(cat, rng)
    A, mx = stats(c, par)
    return A, max(mx)


def null_dist(cat, hs, kind, n, par=PRIMARY, seed0=0, workers=4):
    jobs = [(kind, SEED + seed0 + i, cat, hs, par) for i in range(n)]
    with ProcessPoolExecutor(workers) as ex:
        return list(ex.map(_null_job, jobs, chunksize=4))


def _c3b_job(args):
    seed, cat, hs = args
    rng = np.random.default_rng(seed)
    c = thomas_cat(cat, hs, rng); A, _ = stats(c)
    nd = [stats(null_rotate(c, rng))[0][4] for _ in range(20)]
    return ptail(A[4], nd) < 0.05


def ptail(obs, null):
    null = np.asarray(null); return float((1 + (null >= obs).sum()) / (1 + len(null)))


def controls(P, out):
    rng = np.random.default_rng(SEED)
    cat, hs = real_catalog(P)
    t0 = time.time()
    # reference null: N-b draws of the real catalog (stat on nulls only; real A_k not computed here)
    ref = null_dist(cat, hs, 'b', 200, seed0=1000)
    refA4 = np.array([r[0][4] for r in ref])
    print('ref N-b A4 mean %.1f sd %.1f (%.0fs)' % (refA4.mean(), refA4.std(), time.time() - t0), flush=True)
    res = dict(ref_Nb_A4=dict(mean=float(refA4.mean()), sd=float(refA4.std()), q=[float(q) for q in np.percentile(refA4, [2.5, 50, 97.5])]))
    # C3a planted glint lines on N-b catalogs
    rec, sig = [], []
    for rep in range(100):
        base = null_rotate(cat, rng); c, pl = plant_lines(base, hs, rng, 20, 'glint')
        A, _ = stats(c); rec.append(recovered(c, pl)); sig.append(ptail(A[4], refA4) < 0.05)
    res['C3a'] = dict(recovery=float(np.mean(rec)), det_rate=float(np.mean(sig)))
    print('C3a', res['C3a'], flush=True)
    # C3b Thomas isotropic defects vs N-b null of themselves (20 null draws each, for cost)
    with ProcessPoolExecutor(4) as ex:
        fp = list(ex.map(_c3b_job, [(SEED + 5000 + r, cat, hs) for r in range(100)]))
    res['C3b'] = dict(fp_rate=float(np.mean(fp)), null_draws_per_rep=20)
    print('C3b', res['C3b'], flush=True)
    # C3c scratch-like streaks (expected to trigger)
    sc = []
    for rep in range(30):
        base = null_rotate(cat, rng); c, pl = plant_lines(base, hs, rng, 5, 'scratch')
        A, _ = stats(c); sc.append(ptail(A[4], refA4) < 0.05)
    res['C3c'] = dict(trigger_rate=float(np.mean(sc)), n_streaks=5)
    res['pass'] = dict(C3a=bool(res['C3a']['recovery'] >= 0.8 and res['C3a']['det_rate'] >= 0.8), C3b=bool(res['C3b']['fp_rate'] <= 0.08))
    json.dump(res, open(out, 'w'), indent=1); print(res)


def primary(P, out, cut=None, par=PRIMARY, nnull=200, tag='primary'):
    cat, hs = real_catalog(P, cut)
    A, mx = stats(cat, par)
    na = null_dist(cat, hs, 'a', nnull, par, seed0=2000)
    nb = null_dist(cat, hs, 'b', nnull, par, seed0=3000)
    res = dict(tag=tag, params=par, n=int(sum(len(x) for x, _ in cat)), obs=A, obs_max_line=int(max(mx)),
               plates_with_4plus=[P[i]['reg'] for i, m in enumerate(mx) if m >= 4] if cut is None else None)
    for lab, nd in (('Na', na), ('Nb', nb)):
        for k in (3, 4, 5):
            v = np.array([r[0][k] for r in nd])
            res[f'{lab}_A{k}'] = dict(mean=float(v.mean()), sd=float(v.std()), p=ptail(A[k], v))
        res[f'{lab}_maxline_p'] = ptail(max(mx), [r[1] for r in nd])
    if out: json.dump(res, open(out, 'w'), indent=1)
    print(json.dumps(res), flush=True)
    return res


if __name__ == '__main__':
    P = load(); os.makedirs(f'{ROOT}/results', exist_ok=True)
    mode = sys.argv[1]
    if mode == 'controls': controls(P, f'{ROOT}/results/h3_controls.json')
    elif mode == 'primary_sealed': primary(P, f'{ROOT}/results/sealed/h3_primary.json')
    elif mode == 'primary': primary(P, f'{ROOT}/results/h3_primary.json')
    elif mode == 'variants':
        rows = []
        for cname, cut in (('all', None), ('prob>0.5', lambda pl: pl['prob'] > 0.5), ('prob>0.7', lambda pl: pl['prob'] > 0.7)):
            for par in (dict(smin=10.0, D=600.0, w=2.0), dict(smin=10.0, D=600.0, w=3.0), dict(smin=10.0, D=600.0, w=5.0),
                        dict(smin=10.0, D=300.0, w=3.0), dict(smin=10.0, D=1200.0, w=3.0)):
                if cname == 'all' and par == PRIMARY: continue
                r = primary(P, None, cut, par, nnull=100, tag=cname)
                rows.append(dict(cut=cname, **par, n=r['n'], A3=r['obs'][3], A4=r['obs'][4], A5=r['obs'][5], maxline=r['obs_max_line'],
                                 **{f'{l}_A{k}_{s}': r[f'{l}_A{k}'][s] for l in ('Na', 'Nb') for k in (3, 4, 5) for s in ('mean', 'p')}))
        with open(f'{ROOT}/results/sealed/h3_variants.csv', 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
