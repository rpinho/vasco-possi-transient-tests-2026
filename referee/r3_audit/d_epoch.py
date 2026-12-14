"""STScI plate-list Epoch column as a third, independent date check (decimal year, 3 decimals)."""
import os, re, numpy as np, pandas as pd, datetime as D
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ep = {}
for l in open(f'{ROOT}/data/raw/SurveyPlateList.utf8.txt'):
    m = re.search(r'POSSI-E\s+(XE\d+[AB]?)\s+\S+\s+\S+\s.*?(\d{4}\.\d+)\s+\d{4}-', l)
    if m: ep[m.group(1)] = float(m.group(2))
p = pd.read_csv(f'{ROOT}/data/plates.csv')
def dy(t):  # calendar decimal year
    t = pd.Timestamp(t); y0 = pd.Timestamp(year=t.year, month=1, day=1); y1 = pd.Timestamp(year=t.year + 1, month=1, day=1)
    return t.year + (t - y0) / (y1 - y0)
p['ep'] = p.region.map(ep)
p['e_dss'] = [(e - dy(t)) * 365.25 for e, t in zip(p.ep, p.t_decoded_utc)]
p['e_cor'] = [(e - dy(t)) * 365.25 for e, t in zip(p.ep, p.t_utc)]
print('plates with epoch', p.ep.notna().sum())
print('Epoch - date (days), median |.|: DSS %.2f corrected %.2f' % (p.e_dss.abs().median(), p.e_cor.abs().median()))
for s in (-1, 0, 1):
    q = p[p.day_shift == s]; print('shift', s, 'n', len(q), 'median Epoch-DSS %.2f, Epoch-corrected %.2f' % (q.e_dss.median(), q.e_cor.median()),
                                   'corrected closer:', int((q.e_cor.abs() < q.e_dss.abs()).sum()))
print(p[p.e_cor.abs() > 1.5][['region', 'dss_date_obs', 't_utc', 'day_shift', 'ep', 'e_cor']].to_string())
for r in ('XE010', 'XE255', 'XE321', 'XE389', 'XE464', 'XE468', 'XE471', 'XE472', 'XE541', 'XE562', 'XE574', 'XE584', 'XE587', 'XE636'):
    x = p[p.region == r].iloc[0]; print(r, 'shift', x.day_shift, 'Epoch-DSS %.2f d, Epoch-corrected %.2f d' % (x.e_dss, x.e_cor))
