"""A5 cross-check of the DSS plate dates against the 1960 Palomar plate catalogue (VizieR VI/25).
Input: data/raw/vizier_VI25/VI_25_nposs.tsv, fetched 2026-12-14 with
  curl 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=VI/25/nposs&-out.max=unlimited&-out.all'
VI/25 gives the night's starting date (Obs) and the red-plate start time (ObsE) in Pacific Standard Time.
UT start = Obs + ObsE (+1 day if ObsE < 12 h, i.e. after local midnight) + 8 h.
Writes results/date_check_VI25.csv (per plate: VI/25 UT start minus decoded DSS time, hours) and
results/VI25_selfcheck.csv (VI/25's own hour angle vs its own time under date shifts -1/0/+1)."""
import os, sys, warnings, datetime as D
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
from astropy.time import Time
from astropy.coordinates import SkyCoord, FK4, FK5
import astropy.units as u
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datefix import PAL
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def hm(s):
    h, m = s.split(':'); return int(h) + int(m) / 60


def ut_start(obs, obse):
    t = D.datetime.combine(D.date.fromisoformat(obs), D.time(0)) + D.timedelta(hours=hm(obse))
    if hm(obse) < 12: t += D.timedelta(days=1)
    return t + D.timedelta(hours=8)


v = pd.read_csv(f'{ROOT}/data/raw/vizier_VI25/VI_25_nposs.tsv', sep='\t', comment='#', dtype=str).iloc[2:]
v.columns = [c.strip() for c in v.columns]
for c in v.columns: v[c] = v[c].str.strip()
v['POSSn'] = v.POSS.str.lstrip('0')

# 1. per catalogue plate
p = pd.read_csv(f'{ROOT}/data/plates.csv', dtype=str); p['poss'] = p.label.str.replace('E', '', regex=False).str.lstrip('0')
m = p.merge(v, left_on='poss', right_on='POSSn', how='left')
m['ut_vi'] = [ut_start(o, e) if isinstance(o, str) and e else pd.NaT for o, e in zip(m.Obs, m.ObsE)]
m['dt_h'] = (pd.to_datetime(m.ut_vi) - pd.to_datetime(m.t_decoded_utc)).dt.total_seconds() / 3600
m['best'] = np.minimum((m.dt_h - 24).abs(), m.dt_h.abs())          # some POSS numbers have >1 VI/25 row
mm = m.sort_values('best').groupby('region', as_index=False).first()
days = np.round(mm.dt_h / 24); res = (mm.dt_h - 24 * days) * 60
print('plates', len(mm), 'day offset (VI/25 UT date - DSS date):', days.value_counts().to_dict())
print('time-of-day residual: median |.| %.2f min' % res.abs().median())
mm[['region', 'label', 't_decoded_utc', 'Obs', 'fObs', 'ObsE', 'EHA', 'EHAew', 'Eexp', 'ut_vi', 'dt_h']].to_csv(
    f'{ROOT}/results/date_check_VI25.csv', index=False)

# 2. VI/25 self-consistency: its hour angle vs its own time
w = v[(v.ObsE != '') & (v.EHA != '') & (v.RA1950 != '')]
ra = [15 * (int(a.split()[0]) + int(a.split()[1]) / 60 + int(a.split()[2]) / 3600) for a in w.RA1950]
de = []
for d in w.DE1950:
    sg = -1 if d.startswith('-') else 1; x = d.lstrip('+-').split(); de.append(sg * (int(x[0]) + int(x[1]) / 60 + int(x[2]) / 3600))
ha = np.array([hm(a) * (1 if e == 'W' else -1) for a, e in zip(w.EHA, w.EHAew)])
base = [ut_start(o, e) for o, e in zip(w.Obs, w.ObsE)]
cj = SkyCoord(np.array(ra) * u.deg, np.array(de) * u.deg, frame=FK4(equinox='B1950')).transform_to(FK5(equinox='J2000'))
R = {}
for dd in (-1, 0, 1):
    T = Time([(b + D.timedelta(days=dd)).isoformat() for b in base], scale='utc', location=PAL)
    c = cj.transform_to(FK5(equinox=T))
    h = (T.sidereal_time('apparent').hour - c.ra.hour + 12) % 24 - 12
    R[dd] = ((h - ha + 12) % 24 - 12) * 60
R = pd.DataFrame(R); R['POSS'] = w.POSSn.values; R['Obs'] = w.Obs.values; R['ObsE'] = w.ObsE.values
print('VI/25 self-check, median |HA - EHA| (min) at date shift -1/0/+1:', {k: round(float(np.median(np.abs(R[k]))), 2) for k in (-1, 0, 1)})
R.to_csv(f'{ROOT}/results/VI25_selfcheck.csv', index=False)
