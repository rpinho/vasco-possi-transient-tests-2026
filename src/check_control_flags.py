"""Pre-freeze calibration on the SVO *control* sample only (no transients): which time and shadow model
reproduce the published in_earth_shadow flags and angular_dist_from_antisolar_deg?"""
import os, sys, csv, numpy as np, collections
sys.path.insert(0, os.path.dirname(__file__)); import geom as G
from astropy.time import Time; import astropy.units as u
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = {r['region']: r for r in csv.DictReader(open(f'{ROOT}/data/plates.csv'))}
C = list(csv.reader(open(f'{ROOT}/data/raw/vanish-bruehl26-controlsample.txt')))[1:]
by = collections.defaultdict(list)
for x in C: by[x[3]].append(x)
res = collections.defaultdict(lambda: [0, 0, 0, 0])  # agree, n, our_in, their_in
adist = collections.defaultdict(list)
for reg, xs in by.items():
    p = P[reg]; ra = np.array([float(x[0]) for x in xs]); dec = np.array([float(x[1]) for x in xs])
    flag = np.array([int(x[5]) for x in xs]); dA = np.array([float(x[6]) for x in xs])
    t_ctrl = Time(xs[0][4].replace(' ', 'T')); t0 = Time(p['t_decoded_utc']); e = float(p['exposure_min'])
    for tl, t in (('ctrl_listed', t_ctrl), ('start', t0), ('mid', t0 + e/2*u.min)):
        O, S = G.ephem(t.isot)
        ras, decs = G.radec(-S)  # geocentric antisolar
        ang = np.degrees(np.arccos(np.clip(G.unitvec(ra, dec) @ G.unitvec(ras, decs), -1, 1)))
        adist[tl].append(ang - dA)
        rc, dc = G.shadow_centre(O, S)
        angt = np.degrees(np.arccos(np.clip(G.unitvec(ra, dec) @ G.unitvec(rc, dc), -1, 1)))
        adist[tl + '_topo'].append(angt - dA)
        for model, kw in (('umbra', {}), ('penumbra', {'penumbra': True}), ('umbra_geocentric_obs', {'geo': True})):
            if kw.get('geo'):
                f = G.shadow_flags(ra, dec, np.zeros(3), S)
            else:
                f = G.shadow_flags(ra, dec, O, S, **kw)
            k = (tl, model); res[k][0] += (f == flag).sum(); res[k][1] += len(f); res[k][2] += f.sum(); res[k][3] += flag.sum()
for k, v in sorted(res.items()):
    print(k, 'agree %.4f n %d ours_in %d theirs_in %d' % (v[0]/v[1], v[1], v[2], v[3]))
for k, v in adist.items():
    v = np.concatenate(v); print('antisolar-dist residual', k, 'median %.3f  p5 %.3f  p95 %.3f' % (np.median(v), *np.percentile(v, [5, 95])))
# confusion for main candidates
for tl in ('ctrl_listed', 'start', 'mid'):
    for pen in (False, True, 'cylinder'):
        tp = fp = fn = 0
        for reg, xs in by.items():
            p = P[reg]; ra = np.array([float(x[0]) for x in xs]); dec = np.array([float(x[1]) for x in xs]); flag = np.array([int(x[5]) for x in xs]) == 1
            t0 = Time(p['t_decoded_utc']); e = float(p['exposure_min'])
            t = {'ctrl_listed': Time(xs[0][4].replace(' ', 'T')), 'start': t0, 'mid': t0 + e/2*u.min}[tl]
            O, S = G.ephem(t.isot); f = G.shadow_flags(ra, dec, O, S, model='cylinder') if pen == 'cylinder' else G.shadow_flags(ra, dec, O, S, penumbra=pen)
            tp += (f & flag).sum(); fp += (f & ~flag).sum(); fn += (~f & flag).sum()
        print('confusion', tl, {False:'umbra',True:'penumbra','cylinder':'cylinder'}[pen], 'both', tp, 'ours_only', fp, 'theirs_only', fn)
