"""Post-hoc diagnostic (not frozen): does the published plate-based shadow deficit come from comparing the
transient in-shadow fraction with an *unweighted* random-point fraction (equal points per plate), while transient
counts per plate vary by orders of magnitude? Uses the SVO control sample's own published in_earth_shadow flags
(their geometry and clock) and the same geometry for transients."""
import os, sys, csv, json, collections, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geom as G, h1_shadow as H
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = H.load()
flag = collections.defaultdict(list)
for x in list(csv.reader(open(f'{ROOT}/data/raw/vanish-bruehl26-controlsample.txt')))[1:]:
    flag[x[3]].append(int(x[5]))
out = {}
N = sum(len(pl['ra']) for pl in P)
for clock in ('ctrl', 'start', 'mid'):
    for model in ('cylinder', 'umbra'):
        geo = dict(r=G.R_GEO, model=model, clock=clock)
        O = 0; Ew = 0.0; Eu_w = 0.0; fsum = 0.0; per = []
        rng = np.random.default_rng(1)
        for pl in P:
            n = len(pl['ra'])
            if clock == 'ctrl' and model == 'cylinder':
                k = np.mean(flag[pl['reg']])            # their published flags
            else:
                k = H.flags(pl, pl['cra'], pl['cdec'], geo).mean()
            o = int(H.flags(pl, pl['ra'], pl['dec'], geo).sum()) if k > 0 or H.relevant(pl, geo, rng) else 0
            O += o; Ew += n * k; fsum += k
            if k > 0 or o > 0: per.append(dict(reg=pl['reg'], n=n, ctrl_frac=float(k), O=o))
        out[f'{clock}/{model}'] = dict(O=O, N=N, frac_obs=O / N, ctrl_frac_unweighted=fsum / len(P),
                                       E_unweighted=N * fsum / len(P), E_weighted=Ew,
                                       ratio_unweighted=O / (N * fsum / len(P)), ratio_weighted=O / Ew if Ew else None,
                                       shadow_plates=per)
        if clock == 'ctrl' and model == 'cylinder' and os.environ.get('VASCO_DATES', 'corrected') != 'dss':
            out[f'{clock}/{model}']['note'] = ('A5: mixed dates. The expectation uses the archive in_earth_shadow flags, computed at '
                                               'the DSS dates; the observed count uses UT dates. Not comparable; not quoted.')
        print(clock, model, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in out[f'{clock}/{model}'].items() if k != 'shadow_plates'}, flush=True)
json.dump(out, open(f"{ROOT}/results/diag_weighting{'_dss' if os.environ.get('VASCO_DATES') == 'dss' else ''}.json", 'w'), indent=1)
