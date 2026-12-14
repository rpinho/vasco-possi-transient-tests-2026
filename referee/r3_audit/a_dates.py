"""Referee R3 (a): independent recomputation of day offsets from raw DSS headers, plate list and VI/25."""
import os, re, glob, warnings, datetime as D
import numpy as np, pandas as pd
warnings.filterwarnings('ignore')
from astropy.time import Time
from astropy.coordinates import SkyCoord, EarthLocation, FK4, FK5
import astropy.units as u
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
PAL = EarthLocation(lat=33.3563*u.deg, lon=-116.8650*u.deg, height=1712*u.m)
def card(txt, k):
    m = re.search(r"^%-8s=\s*'?([^'/]*)" % k, txt, re.M); return m.group(1).strip() if m else None
rows = []
for f in sorted(glob.glob(f'{ROOT}/data/raw/dss_headers/*.hdr')):
    h = open(f, errors='replace').read()
    h = '\n'.join(h[i:i+80] for i in range(0, len(h), 80)) if '\n' not in h[:200] else h
    reg = os.path.basename(f)[:-4]
    do = card(h, 'DATE-OBS'); d, tm = do.split('T'); hh, mm = tm.split(':')[:2]
    t = D.datetime.fromisoformat(d) + D.timedelta(hours=int(hh) + int(mm)/100)
    pra = 15*(float(card(h,'PLTRAH'))+float(card(h,'PLTRAM'))/60+float(card(h,'PLTRAS'))/3600)
    sg = -1 if '-' in card(h,'PLTDECSN') else 1
    pde = sg*(float(card(h,'PLTDECD'))+float(card(h,'PLTDECM'))/60+float(card(h,'PLTDECS'))/3600)
    rows.append(dict(reg=reg, dss=do, t=t, obsha=float(card(h,'OBSHA')), pra=pra, pde=pde,
                     ra2000=float(card(h,'PLATERA')), de2000=float(card(h,'PLATEDEC'))))
P = pd.DataFrame(rows); print('headers', len(P))
def resid(times, c, obsha):
    T = Time([x.isoformat() for x in times], scale='utc', location=PAL)
    cc = c.transform_to(FK5(equinox=T))
    ha = (T.sidereal_time('apparent').hour - cc.ra.hour + 12) % 24 - 12
    return ((ha + obsha + 12) % 24 - 12)*60
cJ = SkyCoord(P.ra2000.values*u.deg, P.de2000.values*u.deg, frame=FK5(equinox='J2000'))
cB = SkyCoord(P.pra.values*u.deg, P.pde.values*u.deg, frame=FK4(equinox='B1950')).transform_to(FK5(equinox='J2000'))
cPJ = SkyCoord(P.pra.values*u.deg, P.pde.values*u.deg, frame=FK5(equinox='J2000'))
print('sep PLTRA(as B1950)->J2000 vs PLATERA: median arcmin', np.median(cB.separation(cJ).arcmin))
print('sep PLTRA(as J2000) vs PLATERA: median arcmin', np.median(cPJ.separation(cJ).arcmin))
for name, c in (('PLATERA J2000', cJ), ('PLTRA as B1950', cB), ('PLTRA as J2000 (bundle)', cPJ)):
    R = np.array([resid(P.t + D.timedelta(days=d), c, P.obsha.values) for d in (-1, 0, 1)])
    k = np.argmin(np.abs(R), 0); best = R[k, np.arange(len(P))]
    P['sh_'+name[:5]] = k-1
    print(f'{name}: shifts', dict(zip(*np.unique(k-1, return_counts=True))), 'median|best| %.2f' % np.median(np.abs(best)),
          '>30min:', list(P.reg[np.abs(best) > 30]), 'median|R0| %.2f median|R+1| %.2f' % (np.median(np.abs(R[1])), np.median(np.abs(R[2]))))
    P['R-1_'+name[:5]], P['R0_'+name[:5]], P['R1_'+name[:5]] = R
b = pd.read_csv(f'{ROOT}/data/plates.csv', dtype={'day_shift': int})
M = P.merge(b[['region', 'day_shift', 'ha_resid_min', 't_utc']], left_on='reg', right_on='region')
for name in ('PLATE', 'PLTRA'):
    print(name, 'disagreements with bundle day_shift:', list(M.reg[M['sh_'+name] != M.day_shift]))
# residual stats on bundle's sets
sh1 = M.day_shift == 1
print('bundle +1 plates: median |R0| (PLATERA) %.2f, median |R+1| %.2f; others median|R0| %.2f' % (
    np.median(np.abs(M['R0_PLATE'][sh1])), np.median(np.abs(M['R1_PLATE'][sh1])), np.median(np.abs(M['R0_PLATE'][~sh1]))))
for r in ('XE217', 'XE389'):
    x = M[M.reg == r].iloc[0]; print(r, x.dss, x.day_shift, [round(x[f'R{k}_PLATE'], 1) for k in ('-1', '0', '1')])
M.to_csv(f'{ROOT}/_referee_audit/a_dates_headers.csv', index=False)

# VI/25
v = pd.read_csv(f'{ROOT}/data/raw/vizier_VI25/VI_25_nposs.tsv', sep='\t', comment='#', dtype=str).iloc[2:]
v.columns = [c.strip() for c in v.columns]
for c in v.columns: v[c] = v[c].str.strip()
v['n'] = v.POSS.str.lstrip('0')
lab = b.set_index('region').label.str.replace('E', '').str.lstrip('0')
def hm(s): a, c = s.split(':'); return int(a) + int(c)/60
out = []
for _, x in M.iterrows():
    cand = v[(v.n == lab[x.reg]) & (v.ObsE != '')]
    best = None
    for _, y in cand.iterrows():
        loc = D.datetime.fromisoformat(y.Obs) + D.timedelta(hours=hm(y.ObsE))
        if hm(y.ObsE) < 12: loc += D.timedelta(days=1)
        ut = loc + D.timedelta(hours=8)
        dt = (ut - x.t).total_seconds()/3600
        if best is None or abs(dt - 24*round(dt/24)) + abs(round(dt/24))*1e-3 < abs(best - 24*round(best/24)) + abs(round(best/24))*1e-3: best = dt
    out.append(dict(reg=x.reg, ncand=len(cand), dt_h=best))
V = pd.DataFrame(out).merge(M[['reg', 'day_shift', 'dss']], on='reg')
V['vday'] = np.round(V.dt_h/24); V['tod_min'] = (V.dt_h - 24*V.vday)*60
print('VI/25 matched', V.dt_h.notna().sum(), 'day offsets', V.vday.value_counts().to_dict())
print('|tod| max (min) among |offset|<=1:', V.tod_min[V.vday.abs() <= 1].abs().max(), 'n with |tod|>0.2:', (V.tod_min.abs() > 0.2).sum())
V['yr'] = V.dss.str[:4]
print(pd.crosstab(V.yr, V.vday))
dis = V[(V.vday != V.day_shift)]
print('header rule vs VI/25 disagree:', len(dis)); print(dis.to_string())
V.to_csv(f'{ROOT}/_referee_audit/a_dates_vi25.csv', index=False)
