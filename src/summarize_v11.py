"""Summary numbers for the v1.1 correction (A5): the same counts REPORT.md gives for v1.0, computed on results/ (corrected
dates) and on results/v1.0_dss_dates/ (DSS dates), so the two can be compared line by line. Writes results/v11_summary.json."""
import os, json, numpy as np, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPATIAL = {'within2deg', 'within2deg_disk', 'dec_pos', 'V26_quality'}


def h1_cells(d):
    v = pd.read_csv(f'{d}/h1_variants.csv'); s = pd.read_csv(f'{d}/h1_variants_spatial.csv')
    v = v[~v.cut.isin(set(s.cut))]                  # spatial rows superseded by the same-support rows (R1)
    a = pd.concat([v, s], ignore_index=True)
    a = a[~a.clock.astype(str).str.startswith('MIXED')]
    p = a['p1_exact_deficit'].fillna(a['p1_deficit']) if 'p1_exact_deficit' in a else a['p1_deficit']
    sig = a[p < 0.05]
    geo = a.r_km.round() == 42164
    return dict(cells=len(a), sig=int(len(sig)), sig_at_geo=int((p[geo] < 0.05).sum()),
                sig_by_alt=sig.alt_km.value_counts().to_dict(), min_p=float(p.min()),
                min_p_cell=a.loc[p.idxmin(), ['alt_km', 'model', 'clock', 'cut']].astype(str).to_dict(),
                geo_R1_range=[float(a[geo].R1.min()), float(a[geo].R1.max())], cells_at_geo=int(geo.sum()),
                excess_two_sided=int(((a.p1_two < 0.05) & (a.R1 > 1)).sum()))


def h2_cells(d):
    v = pd.read_csv(f'{d}/h2_variants.csv')
    w = pd.read_csv(f'{d}/h2_variants_within2.csv')
    a = pd.concat([v, w], ignore_index=True)
    pc = 'p_shift' if 'p_shift' in a else [c for c in a.columns if c.startswith('p')][0]
    t = a[a[pc].notna()]
    return dict(cells=len(a), testable=len(t), sig=int((t[pc] < 0.05).sum()), min_p=float(t[pc].min()), cols=list(a.columns))


out = {}
for lab, d in (('v1.1_corrected', f'{ROOT}/results'), ('v1.0_dss', f'{ROOT}/results/v1.0_dss_dates')):
    o = {}
    o['h1_primary'] = json.load(open(f'{d}/h1_primary.json'))
    o['h1_cells'] = h1_cells(d)
    o['h2_cells'] = h2_cells(d)
    o['h1_controls'] = json.load(open(f'{d}/h1_controls.json'))
    out[lab] = o
out['diag_weighting_corrected'] = json.load(open(f'{ROOT}/results/diag_weighting.json'))
out['diag_weighting_dss'] = json.load(open(f'{ROOT}/results/diag_weighting_dss.json'))
json.dump(out, open(f'{ROOT}/results/v11_summary.json', 'w'), indent=1, default=str)
for lab in ('v1.0_dss', 'v1.1_corrected'):
    print(lab, 'H1 cells', out[lab]['h1_cells']); print(lab, 'H2 cells', {k: v for k, v in out[lab]['h2_cells'].items() if k != 'cols'})
