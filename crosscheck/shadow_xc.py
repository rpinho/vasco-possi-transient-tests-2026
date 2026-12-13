# Independent cross-check: Earth-shadow test at r=42164 km (geocentric) along topocentric LOS.
# Sun ephemeris: astropy get_body('sun') (built-in ephemeris), geocentric GCRS cartesian.
import sys, re, numpy as np, pandas as pd
from astropy.time import Time
from astropy.coordinates import get_body, EarthLocation
import astropy.units as u
import os
B=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'data','raw')+os.sep
RE, RS, R = 6371.0, 695700.0, 42164.0
LOC = EarthLocation.from_geodetic(-116.8650*u.deg, 33.3563*u.deg, 1712*u.m)

def rd(f):
    d = pd.read_csv(f); d.columns=[c.lstrip('#') for c in d.columns]; return d
T = rd(B+'vanish-bruehl26.txt'); C = rd(B+'vanish-bruehl26-controlsample.txt')
exp = {}
for reg in pd.unique(pd.concat([T.name, C.name])):
    txt = open(B+f'dss_headers/{reg}.hdr').read()
    m = re.search(r'EXPOSURE=\s*([0-9.]+)', txt); exp[reg] = float(m.group(1))

def geom(times):
    t = Time(list(times), scale='utc')
    sun = get_body('sun', t).cartesian.xyz.to_value(u.km).T  # GCRS geocentric
    obs = LOC.get_gcrs(t).cartesian.xyz.to_value(u.km).T
    return dict(zip(times, zip(sun, obs)))

def flags(ra, dec, sun, obs):
    ra, dec = np.radians(ra), np.radians(dec)
    uu = np.stack([np.cos(dec)*np.cos(ra), np.cos(dec)*np.sin(ra), np.sin(dec)], 1)
    b = uu@obs; s = -b + np.sqrt(b*b - obs@obs + R*R)
    P = obs + s[:,None]*uu
    d = np.linalg.norm(sun); sh = sun/d
    x = -(P@sh)                      # distance along anti-sun axis
    rho = np.linalg.norm(P + x[:,None]*sh, axis=1)
    cyl = (x > 0) & (rho < RE)
    sa = (RS-RE)/d; L = RE/sa; ta = sa/np.sqrt(1-sa*sa)   # apex distance, tan half-angle
    umb = (x > 0) & (x < L) & (rho < (L - x)*ta)
    return cyl, umb

def run(df, tcol_fn):
    out = {k: np.zeros(len(df), bool) for k in ['cyl','umb']}
    tt = tcol_fn(df); G = geom(sorted(set(tt)))
    for tv in set(tt):
        m = (tt == tv).values; sun, obs = G[tv]
        c, uo = flags(df.RA.values[m], df.DEC.values[m], sun, obs)
        out['cyl'][m] = c; out['umb'][m] = uo
    return out

def tstart(df): return df.ut_observation.str.replace(' ','T')
def tmid_from(plate_start):
    def f(df):
        st = df.name.map(plate_start)
        return pd.Series([ (Time(s)+exp[n]/2*u.min).isot for s,n in zip(st, df.name)], index=df.index) if False else df.name.map(midmap)
    return f
pstart = T.groupby('name').ut_observation.first().str.replace(' ','T')
assert (T.groupby('name').ut_observation.nunique()==1).all()
midmap = {n: (Time(s)+exp[n]/2*u.min).isot for n,s in pstart.items()}
startmap = dict(pstart.items())
plates = sorted(set(T.name)|set(C.name))
missing = [p for p in set(C.name) if p not in startmap]

res = {}
for when, mp in [('start', startmap), ('mid', midmap)]:
    f = lambda df: df.name.map(mp)
    res[('T',when)] = run(T, f); res[('C',when)] = run(C, f)
resCown = run(C, tstart)

L = []; pr = lambda s='': (print(s), L.append(s))
pr('# Independent shadow cross-check (r = 42,164 km, Palomar topocentric LOS)')
pr('Sun: astropy get_body("sun") builtin ephemeris, GCRS geocentric; observer via EarthLocation.get_gcrs. RA/Dec taken as GCRS directions.')
pr(f'Transients {len(T)}, plates with transients {T.name.nunique()}, control plates {C.name.nunique()}, controls without transient-plate time: {len(missing)}')
npl = T.groupby('name').size()
pr('\n## 1. Totals\n| combo | O | E_w | O/E_w | E_unw | O/E_unw |\n|---|---|---|---|---|---|')
for when in ['start','mid']:
    for mdl in ['cyl','umb']:
        tf = pd.Series(res[('T',when)][mdl], index=T.index).groupby(T.name).sum()
        cf = pd.Series(res[('C',when)][mdl], index=C.index).groupby(C.name).mean()
        O = int(tf.sum()); Ew = float((npl*cf.reindex(npl.index)).sum())
        Eu = len(T)*float(cf.reindex(npl.index).mean())
        pr(f'| {when}/{mdl} | {O} | {Ew:.2f} | {O/Ew if Ew else float("nan"):.3f} | {Eu:.2f} | {O/Eu if Eu else float("nan"):.3f} |')
for when, mdl in [('start','cyl'),('mid','umb')]:
    tf = pd.Series(res[('T',when)][mdl], index=T.index).groupby(T.name).sum()
    cf = pd.Series(res[('C',when)][mdl], index=C.index).groupby(C.name).mean()
    sel = sorted(set(tf[tf>0].index)|set(cf[cf>0].index))
    pr(f'\n## 2. Per plate, {when}/{mdl} ({len(sel)} plates)\n| plate | n_p | ctrl frac | O_p |\n|---|---|---|---|')
    for p in sel: pr(f'| {p} | {npl.get(p,0)} | {cf.get(p,0):.2f} | {int(tf.get(p,0))} |')
ours = resCown['cyl']; theirs = C.in_earth_shadow.values.astype(bool)
pr('\n## 3. Controls at control-file times, cylinder vs published in_earth_shadow')
pr(f'both {int((ours&theirs).sum())}, ours-only {int((ours&~theirs).sum())}, theirs-only {int((~ours&theirs).sum())}, ours total {int(ours.sum())}, theirs total {int(theirs.sum())}, N {len(C)}')
pr(f'(umbra at control-file times: ours total {int(resCown["umb"].sum())}, both {int((resCown["umb"]&theirs).sum())})')
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'RESULTS_rerun.md'),'w').write('\n'.join(L)+'\n')
