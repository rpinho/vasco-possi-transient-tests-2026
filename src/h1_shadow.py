"""H1: Earth-shadow deficit. See FREEZE.md section H1.

python src/h1_shadow.py controls   -> results/h1_controls.json   (C1a, C1b, C1c; no real transients used)
python src/h1_shadow.py primary    -> results/h1_primary.json
python src/h1_shadow.py variants   -> results/h1_variants.csv
"""
import os, sys, csv, json, time, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as G

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 20261213
OFF_CENTRE = {'XE284', 'XE509', 'XE541', 'XE543', 'XE574'}


# ------------------------------------------------------------------------------------------- data
def load():
    from astropy.time import Time
    import astropy.units as u
    plates = {r['region']: r for r in csv.DictReader(open(f'{ROOT}/data/plates.csv'))}
    T = collections.defaultdict(list)
    for x in list(csv.reader(open(f'{ROOT}/data/raw/vanish-bruehl26.txt')))[1:]:
        T[x[3]].append((float(x[0]), float(x[1]), float(x[5])))
    C = collections.defaultdict(list); ctime = {}
    for x in list(csv.reader(open(f'{ROOT}/data/raw/vanish-bruehl26-controlsample.txt')))[1:]:
        C[x[3]].append((float(x[0]), float(x[1]))); ctime[x[3]] = x[4].replace(' ', 'T')
    P = []
    for reg in sorted(T):
        p = plates[reg]
        ra0, dec0 = float(p['ra_c_hdr']), float(p['dec_c_hdr'])
        c = np.array(C[reg]); xi, eta = G.to_plane(c[:, 0], c[:, 1], ra0, dec0)
        cx, cy = (xi.max() + xi.min()) / 2, (eta.max() + eta.min()) / 2
        h = max(np.abs(xi - cx).max(), np.abs(eta - cy).max())
        t = np.array(T[reg])
        # A5: corrected UT dates by default; VASCO_DATES=dss reproduces v1.0 (DSS dates)
        dss = os.environ.get('VASCO_DATES', 'corrected') == 'dss'
        t0 = Time(p['t_decoded_utc'] if dss else p['t_utc'], scale='utc'); E = float(p['exposure_min'])
        shift = 0 if dss else int(p['day_shift'])
        P.append(dict(reg=reg, ra0=ra0, dec0=dec0, cx=cx, cy=cy, h=h, E=E,
                      ra=t[:, 0], dec=t[:, 1], prob=t[:, 2], cra=c[:, 0], cdec=c[:, 1],
                      clock=dict(start=t0.isot, mid=(t0 + E / 2 * u.min).isot, end=(t0 + E * u.min).isot,
                                 ctrl=(Time(ctime[reg], scale='utc') + shift * u.day).isot)))
    return P


def plane_local(pl, ra, dec):
    xi, eta = G.to_plane(ra, dec, pl['ra0'], pl['dec0'])
    return xi - pl['cx'], eta - pl['cy']


def sky(pl, x, y):
    return G.from_plane(x + pl['cx'], y + pl['cy'], pl['ra0'], pl['dec0'])


def flags(pl, ra, dec, geo):
    O, S = G.ephem(pl['clock'][geo['clock']])
    return G.shadow_flags(ra, dec, O, S, r=geo['r'], re=geo.get('re', G.R_E), model=geo['model'])


def image_flags(pl, ra, dec, geo):
    """(8, n) shadow flags of the 8 dihedral images of the points about the footprint centre (row 0 = identity)."""
    x, y = plane_local(pl, ra, dec)
    out = np.zeros((8, len(ra)), bool)
    for k in range(8):
        a, b = G.dihedral(x, y, k)
        r2, d2 = sky(pl, a, b)
        out[k] = flags(pl, r2, d2, geo)
    return out


def uniform_pts(pl, n, rng, disk=False):
    if disk:   # disk circumscribing the footprint, for relevance screening
        rr = pl['h'] * np.sqrt(2) * np.sqrt(rng.uniform(0, 1, n)) + 0.0
        th = rng.uniform(0, 2 * np.pi, n)
        return sky(pl, rr * np.cos(th), rr * np.sin(th))
    x = rng.uniform(-pl['h'], pl['h'], n); y = rng.uniform(-pl['h'], pl['h'], n)
    return sky(pl, x, y)


def relevant(pl, geo, rng, n=4000):
    ra, dec = uniform_pts(pl, n, rng, disk=True)
    O, S = G.ephem(pl['clock'][geo['clock']])
    # screen with a slightly larger shadow (penumbra, +2% radius) so umbra/cylinder plates are never missed
    return bool(G.shadow_flags(ra, dec, O, S, r=geo['r'], re=geo.get('re', G.R_E) * 1.02, model='penumbra').any())


# ------------------------------------------------------------------------------------------- statistics
def n1_test(cnt, ndraw, rng):
    """cnt: (nplates, 8) counts in shadow per dihedral image. Returns dict with O, null mean/sd, R1, p1."""
    O = cnt[:, 0].sum()
    if cnt.shape[0] == 0:
        return dict(O=0, null_mean=0.0, null_sd=0.0, R1=float('nan'), p1_deficit=1.0, p1_two=1.0, R1_lo=float('nan'), R1_hi=float('nan'))
    k = rng.integers(0, 8, size=(ndraw, cnt.shape[0]))
    null = cnt[np.arange(cnt.shape[0])[None, :], k].sum(1)
    m, s = null.mean(), null.std()
    p_def = (1 + (null <= O).sum()) / (1 + ndraw)
    p_exc = (1 + (null >= O).sum()) / (1 + ndraw)
    q_lo, q_hi = np.percentile(null, [2.5, 97.5])
    # exact null: convolution of the per-plate uniform distributions over the 8 images (R1)
    pmf = np.array([1.0])
    for row in cnt.astype(int):
        q = np.zeros(row.max() + 1); np.add.at(q, row, 1 / 8); pmf = np.convolve(pmf, q)
    p_exact = float(pmf[:int(O) + 1].sum())
    return dict(O=int(O), null_mean=float(m), null_sd=float(s), z1=float((O - m) / s) if s > 0 else float('nan'),
                R1=float(O / m) if m > 0 else float('nan'),
                R1_lo=float(O / q_hi) if q_hi > 0 else float('nan'), R1_hi=float(O / q_lo) if q_lo > 0 else float('inf'),
                p1_deficit=float(p_def), p1_two=float(min(1.0, 2 * min(p_def, p_exc))), p1_exact_deficit=p_exact)


def _clean(o):
    """NaN/inf -> null so the JSON is standard (R1: XE422 wrote NaN)."""
    if isinstance(o, dict): return {k: _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [_clean(v) for v in o]
    if isinstance(o, (float, np.floating)): return float(o) if np.isfinite(o) else None
    if isinstance(o, np.integer): return int(o)
    return o


def geom_primary():
    return dict(r=G.R_GEO, model='umbra', clock='mid')


def analyse(P, geo, cut=None, ndraw=20000, nunif=20000, rng=None, boot=10000, with_ctrl=True, support=None):
    """support(pl, ra, dec) -> bool: for a spatial cut, N2 uniform points and N3 controls are restricted to the
    same sky region as the selected transients (R1). None = whole footprint."""
    rng = rng or np.random.default_rng(SEED)
    cnts, n_list, f_list, o_list, kc, regs = [], [], [], [], [], []
    nrel = 0
    for pl in P:
        sel = np.ones(len(pl['ra']), bool) if cut is None else cut(pl)
        if sel.sum() == 0:
            continue
        if not relevant(pl, geo, rng):
            continue
        nrel += 1; regs.append(pl['reg'])
        ra, dec = pl['ra'][sel], pl['dec'][sel]
        imf = image_flags(pl, ra, dec, geo)
        cnts.append(imf.sum(1))
        ur, ud = uniform_pts(pl, nunif, rng)
        if support is not None:
            m = support(pl, ur, ud); ur, ud = ur[m], ud[m]
        f = flags(pl, ur, ud, geo).mean() if len(ur) else 0.0
        n_list.append(sel.sum()); f_list.append(f); o_list.append(imf[0].sum())
        if with_ctrl:
            cr, cd = pl['cra'], pl['cdec']
            if support is not None:
                m = support(pl, cr, cd); cr, cd = cr[m], cd[m]
            kc.append(flags(pl, cr, cd, geo).mean() if len(cr) else 0.0)
    cnt = np.array(cnts).reshape(-1, 8)
    res = n1_test(cnt, ndraw, rng)
    n = np.array(n_list, float); f = np.array(f_list); o = np.array(o_list, float)
    Eu = float((n * f).sum())
    res.update(n_relevant_plates=nrel, E_unif=Eu, R2=float(res['O'] / Eu) if Eu > 0 else float('nan'))
    if boot and len(n):
        idx = rng.integers(0, len(n), size=(boot, len(n)))
        num = o[idx].sum(1); den = (n * f)[idx].sum(1)
        ok = den > 0
        res['R2_lo'], res['R2_hi'] = [float(v) for v in np.percentile(num[ok] / den[ok], [2.5, 97.5])]
    if with_ctrl:
        Ec = float((n * np.array(kc)).sum()); res.update(E_ctrl=Ec, R3=float(res['O'] / Ec) if Ec > 0 else float('nan'))
    res['per_plate'] = [dict(reg=pl, n=int(a), f_unif=float(b), O=int(c), null_mean=float(d.mean()), img_counts=[int(v) for v in d])
                        for pl, a, b, c, d in zip(regs, n, f, o, cnt)]
    return res, cnt


# ------------------------------------------------------------------------------------------- controls
def sunlit_pts(pl, ng, geo, rng):
    """ng uniform footprint points that are sunlit. On a plate with (almost) no sunlit area the glints that
    cannot be placed are dropped: a glint population is invisible where the whole field is in shadow."""
    gr, gd = np.array([]), np.array([])
    for _ in range(20):
        if len(gr) >= ng: break
        ur, ud = uniform_pts(pl, max(256, 4 * ng), rng)
        ok = ~flags(pl, ur, ud, geo); gr = np.r_[gr, ur[ok]]; gd = np.r_[gd, ud[ok]]
    return gr[:ng], gd[:ng]


def thomas(pl, n, rng, nchild=4, sig_arcsec=30.0):
    """Edge-weighted Thomas cluster process in the footprint (no shadow dependence)."""
    h = pl['h']; npar = max(1, int(np.ceil(n / nchild)))
    px, py = [], []
    while len(px) < npar:
        x = rng.uniform(-h, h, 4 * npar); y = rng.uniform(-h, h, 4 * npar)
        w = 1 + np.maximum(np.abs(x), np.abs(y)) / h
        keep = rng.uniform(0, 2, len(x)) < w
        px += list(x[keep]); py += list(y[keep])
    px = np.array(px[:npar]); py = np.array(py[:npar])
    s = sig_arcsec / 3600
    cx = np.repeat(px, nchild)[:n] + rng.normal(0, s, n); cy = np.repeat(py, nchild)[:n] + rng.normal(0, s, n)
    return sky(pl, cx, cy)


def controls(P, out):
    rng = np.random.default_rng(SEED)
    geo = geom_primary()
    rel = [pl for pl in P if relevant(pl, geo, rng)]
    res = dict(geometry=geo, n_relevant_plates=len(rel), relevant=[pl['reg'] for pl in rel])
    # ---- C1a planted glints (base = shadow-blind dihedral draw of the real positions)
    base_imgs = {}
    for pl in rel:
        x, y = plane_local(pl, pl['ra'], pl['dec'])
        base_imgs[pl['reg']] = (x, y)
    c1a = {}
    for g in (0.0, 0.1, 0.2, 0.33, 0.5):
        rows = []
        for rep in range(200):
            cnt = []; exp_num = 0.0; exp_den = 0.0
            for pl in rel:
                x, y = base_imgs[pl['reg']]
                k = rng.integers(0, 8); a, b = G.dihedral(x, y, k)
                n = len(a); m = rng.uniform(0, 1, n) < g
                ra, dec = sky(pl, a[~m], b[~m])
                # glints: uniform in footprint, sunlit
                ng = int(m.sum()); gr, gd = sunlit_pts(pl, ng, geo, rng)
                ra = np.r_[ra, gr]; dec = np.r_[dec, gd]
                cnt.append(image_flags(pl, ra, dec, geo).sum(1))
            t = n1_test(np.array(cnt), 1000, rng)
            rows.append((t['R1'], t['p1_deficit']))
        R = np.array([r[0] for r in rows]); p = np.array([r[1] for r in rows])
        c1a[str(g)] = dict(mean_R1=float(np.nanmean(R)), sd_R1=float(np.nanstd(R)), det_rate=float((p < 0.05).mean()),
                           expected_R1_approx=1 - g)
        print('C1a g', g, c1a[str(g)], flush=True)
    res['C1a'] = c1a
    # analytic injected expectation with glint image probability (phi): computed per plate from uniform points
    phi = {}
    for pl in rel:
        ur, ud = uniform_pts(pl, 20000, rng)
        lit = ~flags(pl, ur, ud, geo)
        imf = image_flags(pl, ur[lit], ud[lit], geo)
        phi[pl['reg']] = float(imf[1:].mean())  # images other than identity (identity is sunlit by construction)
    res['C1a_glint_image_shadow_prob'] = phi
    # ---- C1b defect-only Thomas catalogs
    pv = []
    for rep in range(400):
        cnt = []
        for pl in rel:
            ra, dec = thomas(pl, len(pl['ra']), rng)
            cnt.append(image_flags(pl, ra, dec, geo).sum(1))
        pv.append(n1_test(np.array(cnt), 1000, rng)['p1_deficit'])
    pv = np.array(pv)
    res['C1b'] = dict(fp_rate_005=float((pv < 0.05).mean()), fp_rate_two_sided=None, n=400,
                      p_quantiles=[float(q) for q in np.percentile(pv, [5, 25, 50, 75, 95])])
    print('C1b', res['C1b'], flush=True)
    # ---- C1c clock sensitivity: glints planted at mid, evaluated at mid +/- 20 min
    from astropy.time import Time
    import astropy.units as u
    c1c = {}
    for shift in (-20, 0, 20):
        rows = []
        for rep in range(100):
            cnt = []
            for pl in rel:
                x, y = base_imgs[pl['reg']]
                k = rng.integers(0, 8); a, b = G.dihedral(x, y, k)
                n = len(a); m = rng.uniform(0, 1, n) < 0.33
                ra, dec = sky(pl, a[~m], b[~m]); ng = int(m.sum()); gr, gd = sunlit_pts(pl, ng, geo, rng)
                ra = np.r_[ra, gr]; dec = np.r_[dec, gd]
                pl2 = dict(pl); pl2['clock'] = dict(pl['clock']); pl2['clock']['mid'] = (Time(pl['clock']['mid']) + shift * u.min).isot
                cnt.append(image_flags(pl2, ra, dec, geo).sum(1))
            t = n1_test(np.array(cnt), 1000, rng); rows.append((t['R1'], t['p1_deficit']))
        R = np.array([r[0] for r in rows]); p = np.array([r[1] for r in rows])
        c1c[str(shift)] = dict(mean_R1=float(np.nanmean(R)), det_rate=float((p < 0.05).mean()))
        print('C1c shift', shift, c1c[str(shift)], flush=True)
    res['C1c'] = c1c
    res['pass'] = dict(C1a=bool(c1a['0.33']['det_rate'] >= 0.8), C1b=bool(0.02 <= res['C1b']['fp_rate_005'] <= 0.08))
    json.dump(_clean(res), open(out, 'w'), indent=1, allow_nan=False)
    print('PASS', res['pass'])


# ------------------------------------------------------------------------------------------- main runs
def primary(P, out):
    rng = np.random.default_rng(SEED)
    geo = geom_primary()
    res, cnt = analyse(P, geo, rng=rng)
    res['geometry'] = geo
    json.dump(_clean(res), open(out, 'w'), indent=1, allow_nan=False)
    print(json.dumps({k: v for k, v in res.items() if k != 'per_plate'}, indent=1))


def cuts():
    return {
        'all': None,
        'prob>0.5': lambda pl: pl['prob'] > 0.5,
        'prob>0.7': lambda pl: pl['prob'] > 0.7,
        'prob<=0.5': lambda pl: pl['prob'] <= 0.5,
        'within2deg': lambda pl: np.max(np.abs(np.array(plane_local(pl, pl['ra'], pl['dec']))), axis=0) < 2.0,
        'dec>0': lambda pl: pl['dec'] > 0,
        'drop_offcentre5': lambda pl: np.full(len(pl['ra']), pl['reg'] not in OFF_CENTRE),
        'drop_biggest_plate': None,  # filled in variants()
        'V26_quality': lambda pl: (pl['prob'] > 0.7) & (pl['ra'] > 100) & (pl['ra'] < 250) & (pl['dec'] > 3),
    }


def _sq2(pl, ra, dec): return np.max(np.abs(np.array(plane_local(pl, ra, dec))), axis=0) < 2.0
def _disk2(pl, ra, dec):
    x, y = plane_local(pl, ra, dec); return np.hypot(x, y) < 2.0
def _v26sky(pl, ra, dec): return (ra > 100) & (ra < 250) & (dec > 3)


SPATIAL = {   # name: (transient selection, support for N2/N3)
    'within2deg': (lambda pl: _sq2(pl, pl['ra'], pl['dec']), _sq2),
    'within2deg_disk': (lambda pl: _disk2(pl, pl['ra'], pl['dec']), _disk2),
    'dec>0': (lambda pl: pl['dec'] > 0, lambda pl, ra, dec: dec > 0),
    'V26_quality': (lambda pl: (pl['prob'] > 0.7) & _v26sky(pl, pl['ra'], pl['dec']), _v26sky),
}


def variants_spatial(P, out):
    """R1: spatial-cut rows recomputed with N2/N3 on the same support, plus a disk version of 'within 2 deg'.
    Replaces those cuts' rows in h1_variants.csv. Same radii/models/clocks/draws as variants()."""
    rng = np.random.default_rng(SEED + 11); rows = []; t0 = time.time()
    for r in (G.R_GEO, G.R_E + 25000):
        for model in ('umbra', 'cylinder', 'penumbra'):
            for clock in ('start', 'mid', 'end', 'ctrl'):
                for cname, (cf, sup) in SPATIAL.items():
                    geo = dict(r=r, model=model, clock=clock)
                    res, _ = analyse(P, geo, cut=cf, ndraw=2000, nunif=5000, rng=rng, boot=1000, support=sup)
                    rows.append(dict(r_km=round(r), alt_km=round(r - G.R_E), model=model, clock=clock, cut=cname,
                                     **{k: res.get(k) for k in ('n_relevant_plates', 'O', 'null_mean', 'null_sd', 'z1', 'R1', 'R1_lo', 'R1_hi',
                                                               'p1_deficit', 'p1_exact_deficit', 'p1_two', 'E_unif', 'R2', 'R2_lo', 'R2_hi', 'E_ctrl', 'R3')}))
                    print(f"{time.time()-t0:7.0f}s", rows[-1], flush=True)
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def variants(P, out):
    rng = np.random.default_rng(SEED)
    big = max(P, key=lambda pl: len(pl['ra']))['reg']
    C = cuts(); C['drop_biggest_plate'] = lambda pl: np.full(len(pl['ra']), pl['reg'] != big)
    rs = [G.R_E + 1000, G.R_E + 5000, 15000, 20000, 25000, G.R_E + 25000, 35000, G.R_GEO, 60000, 80000, 120000]
    rows = []
    t0 = time.time()
    for r in rs:
        for model in ('umbra', 'cylinder', 'penumbra'):
            for clock in ('start', 'mid', 'end', 'ctrl'):
                for cname, cf in C.items():
                    # full cut grid only at GEO and 25,000 km altitude; elsewhere cut 'all' only
                    if cname != 'all' and r not in (G.R_GEO, G.R_E + 25000):
                        continue
                    geo = dict(r=r, model=model, clock=clock)
                    res, _ = analyse(P, geo, cut=cf, ndraw=2000, nunif=5000, rng=rng, boot=1000)
                    row = dict(r_km=round(r), alt_km=round(r - G.R_E), model=model, clock=clock, cut=cname,
                               **{k: res.get(k) for k in ('n_relevant_plates', 'O', 'null_mean', 'null_sd', 'z1', 'R1', 'R1_lo', 'R1_hi',
                                                         'p1_deficit', 'p1_two', 'E_unif', 'R2', 'R2_lo', 'R2_hi', 'E_ctrl', 'R3')})
                    rows.append(row)
                    print(f"{time.time()-t0:7.0f}s", row, flush=True)
    # mixed clock: transients at start (decoded), expectation from controls/uniform at the control clock
    for r in (G.R_GEO, G.R_E + 25000):
        for model in ('umbra', 'cylinder'):
            O = 0; Ec = 0.0; Eu = 0.0
            for pl in P:
                geo_s = dict(r=r, model=model, clock='start'); geo_c = dict(r=r, model=model, clock='ctrl')
                if not (relevant(pl, geo_s, rng) or relevant(pl, geo_c, rng)):
                    continue
                O += flags(pl, pl['ra'], pl['dec'], geo_s).sum()
                Ec += len(pl['ra']) * flags(pl, pl['cra'], pl['cdec'], geo_c).mean()
                ur, ud = uniform_pts(pl, 5000, rng); Eu += len(pl['ra']) * flags(pl, ur, ud, geo_c).mean()
            rows.append(dict(r_km=round(r), alt_km=round(r - G.R_E), model=model, clock='MIXED start-vs-ctrl', cut='all',
                             O=int(O), E_ctrl=Ec, R3=O / Ec if Ec else None, E_unif=Eu, R2=O / Eu if Eu else None))
            print(rows[-1], flush=True)
    keys = sorted({k for r in rows for k in r}, key=lambda k: list(rows[0]).index(k) if k in rows[0] else 99)
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)


if __name__ == '__main__':
    mode = sys.argv[1]
    P = load()
    os.makedirs(f'{ROOT}/results', exist_ok=True)
    {'controls': lambda: controls(P, f'{ROOT}/results/h1_controls.json'),
     'primary': lambda: primary(P, f'{ROOT}/results/h1_primary.json'),
     'variants': lambda: variants(P, f'{ROOT}/results/h1_variants.csv'),
     'spatial': lambda: variants_spatial(P, f'{ROOT}/results/h1_variants_spatial.csv')}[mode]()
