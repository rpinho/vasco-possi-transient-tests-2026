"""Parse DSS headers into data/plates.csv and check the time convention.
For each plate: DSS DATE-OBS, EXPOSURE (min), OBSHA (h), plate centre (as given; GSSS centres are B1950 for POSS-I),
SVO transient-catalog time and SVO control-sample time. We compute the hour angle of the plate centre at
DATE-OBS, at DATE-OBS+EXP/2 and compare with OBSHA to learn which instant DATE-OBS and OBSHA refer to."""
import os, glob, csv, warnings, numpy as np
warnings.filterwarnings('ignore', message='.*dubious year.*')
from astropy.time import Time
from astropy.coordinates import SkyCoord, EarthLocation, FK4, FK5
import astropy.units as u
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAL = EarthLocation(lat=33.3563*u.deg, lon=-116.8650*u.deg, height=1712*u.m)  # Palomar
def card(h, k):
    for c in h:
        if c[:8].strip() == k:
            v = c[10:].split('/')[0].strip().strip("'").strip()
            return v
rows = []
tt = {}; tc = {}
for f, d in (('vanish-bruehl26', tt), ('vanish-bruehl26-controlsample', tc)):
    for x in list(csv.reader(open(f'{ROOT}/data/raw/{f}.txt')))[1:]: d[x[3]] = x[4]
for fn in sorted(glob.glob(f'{ROOT}/data/raw/dss_headers/*.hdr')):
    h = open(fn).read().split('\n')
    reg = card(h, 'REGION')
    ra = 15*(float(card(h,'PLTRAH')) + float(card(h,'PLTRAM'))/60 + float(card(h,'PLTRAS'))/3600)
    dec = (float(card(h,'PLTDECD')) + float(card(h,'PLTDECM'))/60 + float(card(h,'PLTDECS'))/3600) * (-1 if card(h,'PLTDECSN').startswith('-') else 1)
    rows.append(dict(region=reg, plateid=card(h,'PLATEID'), label=card(h,'PLTLABEL'), dss_date_obs=card(h,'DATE-OBS'),
                     exposure_min=float(card(h,'EXPOSURE')), obsha_h=float(card(h,'OBSHA')), obszd_deg=float(card(h,'OBSZD')),
                     ra_c_hdr=ra, dec_c_hdr=dec, svo_transient_time=tt[reg], svo_control_time=tc[reg]))
# hour-angle check
def dechr(v):
    # DSS POSS-I DATE-OBS stores decimal hours as 'HH:hh' (hundredths of an hour), e.g. 09:95 = 09:57:00
    d, t = v.split('T'); hh, cc = t.split(':')[:2]
    return Time(d + 'T00:00:00', scale='utc') + (int(hh) + int(cc)/100)*u.hour
t0 = Time([dechr(r['dss_date_obs']) for r in rows])
for r, t in zip(rows, t0): r['t_decoded_utc'] = t.isot[:19]
exp = np.array([r['exposure_min'] for r in rows])
for eq in ('B1950', 'J2000'):
    c = SkyCoord([r['ra_c_hdr'] for r in rows]*u.deg, [r['dec_c_hdr'] for r in rows]*u.deg, frame=FK4(equinox='B1950') if eq=='B1950' else FK5(equinox='J2000'))
    cnow = c.transform_to(FK5(equinox='J2000')).transform_to(FK5(equinox=t0))
    for lab, t in (('start', t0), ('mid', t0 + exp/2*u.min)):
        lst = t.sidereal_time('apparent', longitude=PAL.lon).hour
        ha = (lst - cnow.ra.hour + 12) % 24 - 12
        dd = (ha - np.array([r['obsha_h'] for r in rows]))*60
        print(f'{eq} centre, HA at DATE-OBS {lab}: HA-OBSHA median {np.median(dd):+.2f} min, IQR {np.percentile(dd,25):+.2f}..{np.percentile(dd,75):+.2f}')
ts = Time([r['svo_transient_time'] for r in rows], scale='utc')
d = (ts - t0).to_value('min')
print('SVO transient time - DSS DATE-OBS (min): median %.2f, min %.2f max %.2f; vs -EXP/2: median %.2f' % (np.median(d), d.min(), d.max(), np.median(d + exp/2)))
print('frac with SVO transient time == DATE-OBS - EXP/2 within 1 min:', np.mean(np.abs(d + exp/2) < 1))
print('exposure_min distribution:', dict(zip(*np.unique(exp, return_counts=True))))
# A5: date correction from the header's own hour angle (headers are EQUINOX 2000)
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datefix import day_shift
sh, res = day_shift([r['t_decoded_utc'] for r in rows], [r['ra_c_hdr'] for r in rows], [r['dec_c_hdr'] for r in rows],
                    [r['obsha_h'] for r in rows], 'J2000')
for r, d, e in zip(rows, sh, res):
    r['day_shift'] = int(d); r['ha_resid_min'] = round(float(e), 3)
    r['t_utc'] = (Time(r['t_decoded_utc'], scale='utc') + int(d) * u.day).isot[:19]
print('A5 day shifts:', dict(zip(*np.unique(sh, return_counts=True))), 'median |HA+OBSHA| after: %.2f min, max %.2f' % (np.nanmedian(np.abs(res)), np.nanmax(np.abs(res))))
c = SkyCoord([r['ra_c_hdr'] for r in rows]*u.deg, [r['dec_c_hdr'] for r in rows]*u.deg, frame=FK4(equinox='B1950')).transform_to(FK5(equinox='J2000'))
for r, a, b in zip(rows, c.ra.deg, c.dec.deg): r['ra_c_j2000'] = round(a, 5); r['dec_c_j2000'] = round(b, 5)
with open(f'{ROOT}/data/plates.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print('plates', len(rows))
