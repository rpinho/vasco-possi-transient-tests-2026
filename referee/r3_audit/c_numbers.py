"""R3 (c): recompute the comparison numbers quoted in README/REPORT/LAUNCH_FACTS from results/ and results/v1.0_dss_dates/."""
import json, os, numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for lab, d in (('v1.1', f'{ROOT}/results'), ('v1.0', f'{ROOT}/results/v1.0_dss_dates')):
    print('=' * 20, lab)
    a = json.load(open(f'{d}/h1_primary.json'))
    print('H1 O %d null %.2f R1 %.3f lo %.3f hi %.3f p_exact %.3f R2 %.3f R3 %.3f nrel %d' % (a['O'], a['null_mean'], a['R1'], a['R1_lo'], a['R1_hi'], a['p1_exact_deficit'], a['R2'], a['R3'], a['n_relevant_plates']))
    pp = pd.DataFrame(a['per_plate'])
    pp['var'] = [np.var(x) for x in pp.img_counts]; tot = pp['var'].sum()
    sh = (pp['var'] / tot).sort_values(ascending=False); pp['share'] = pp['var'] / tot
    print('plates with shadow area (f_unif>0):', int((pp.f_unif > 0).sum()), 'with O>0:', int((pp.O > 0).sum()), 'changing (var>0):', int((pp['var'] > 0).sum()))
    print('variance shares:', pp.sort_values('share', ascending=False)[['reg', 'n', 'O', 'null_mean', 'share']].head(4).round(3).values.tolist())
    print('effective plates 1/sum s^2 = %.2f' % (1 / (sh ** 2).sum()))
    c = json.load(open(f'{d}/h1_controls.json'))
    print('C1 keys', [k for k in c if k.startswith('C1')], {k: c[k] for k in c if k.startswith('C1b') or k.startswith('C1c')})
    r = json.load(open(f'{d}/h1_robust_posthoc.json'))['leave_one_plate_out']
    R = {k: v['R1'] for k, v in r.items()}; print('LOO R1 min %s %.3f max %s %.3f' % (min(R, key=R.get), min(R.values()), max(R, key=R.get), max(R.values())))
    # H1 variants
    v = pd.read_csv(f'{d}/h1_variants.csv'); s = pd.read_csv(f'{d}/h1_variants_spatial.csv')
    mixed = v.clock.astype(str).str.startswith('MIXED'); print('mixed rows', mixed.sum(), 'spatial-cut rows in old file', v.cut.isin(set(s.cut)).sum())
    A = pd.concat([v[~v.cut.isin(set(s.cut)) & ~mixed], s], ignore_index=True)
    p = A.p1_exact_deficit.fillna(A.p1_deficit) if 'p1_exact_deficit' in A else A.p1_deficit
    sig = A[p < .05]
    print('cells', len(A), 'sig', len(sig), 'by alt', sig.alt_km.value_counts().to_dict(), 'min p %.4f' % p.min())
    print(sig.assign(p=p[p < .05])[['alt_km', 'r_km', 'model', 'clock', 'cut', 'R1', 'p']].round(4).to_string())
    geo = A.r_km.round() == 42164
    print('GEO cells', geo.sum(), 'sig', int((p[geo] < .05).sum()), 'R1 range %.3f-%.3f' % (A[geo].R1.min(), A[geo].R1.max()))
    print('excess two-sided', int(((A.p1_two < .05) & (A.R1 > 1)).sum()))
    # H2
    h = json.load(open(f'{d}/h2_primary.json')); s2 = h['S2a_primary']
    print('H2 plates %d nights %d RR %.3f p %.2f lunar %.2f year %.2f block %.2f inwin %d (%d)' % (h['universe_plates'], h['observing_days'], s2['RR'], s2['p_shift'], s2['p_lunar'], s2['p_year'], s2['p_block'], s2['n_days_in_window'], s2['n_plates_in_window']))
    for k in ('S2a_any', 'S2a_median_split'): print(k, round(h[k]['RR'], 3), round(h[k]['p_shift'], 2))
    for k in ('S2b_replication', 'S2b_replication_dayafter'): print(k, {x: (round(y, 3) if isinstance(y, float) else y) for x, y in h[k].items()})
    V = pd.concat([pd.read_csv(f'{d}/h2_variants.csv'), pd.read_csv(f'{d}/h2_variants_within2.csv')], ignore_index=True)
    T = V[V.p_shift.notna()]; S = T[T.p_shift < .05]
    print('H2 variants', len(V), 'testable', len(T), 'sig', len(S), 'min p %.3f' % T.p_shift.min())
    print(S[['cut', 'tests', 'stat', 'window', 'RR', 'n_plates_in_window', 'p_shift']].round(3).to_string())
for f in ('diag_weighting.json', 'diag_weighting_dss.json'):
    w = json.load(open(f'{ROOT}/results/{f}')); print(f)
    for k, x in w.items(): print(' ', k, {a: (round(b, 2) if isinstance(b, float) else b) for a, b in x.items() if a != 'shadow_plates'})
