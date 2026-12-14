"""Plate-date correction (FREEZE_AMENDMENTS A5).
DSS/STScI DATE-OBS for POSS-I carries the UT time of exposure start but, on most plates, the LOCAL date the night
began, so the date is one day early (Burke 2026; Omps 2026; checked against VizieR VI/25 here). The rule: the day shift
d in {-1, 0, +1} that minimises |HA + OBSHA| from the header's own hour angle (OBSHA is sign-flipped)."""
import warnings
import numpy as np
warnings.filterwarnings('ignore', message='.*dubious year.*')
from astropy.time import Time
from astropy.coordinates import SkyCoord, EarthLocation, FK4, FK5
import astropy.units as u

PAL = EarthLocation(lat=33.3563 * u.deg, lon=-116.8650 * u.deg, height=1712 * u.m)
DATES_MODE_ENV = 'VASCO_DATES'   # 'corrected' (default since v1.1) or 'dss' (v1.0 behaviour)


def ha_residual_min(t_iso, ra_deg, dec_deg, obsha_h, equinox='J2000'):
    t = Time(list(t_iso), scale='utc', location=PAL)
    fr = FK5(equinox='J2000') if equinox == 'J2000' else FK4(equinox='B1950')
    c = SkyCoord(np.asarray(ra_deg) * u.deg, np.asarray(dec_deg) * u.deg, frame=fr).transform_to(FK5(equinox='J2000'))
    c = c.transform_to(FK5(equinox=t))
    ha = (t.sidereal_time('apparent').hour - c.ra.hour + 12) % 24 - 12
    return ((ha + np.asarray(obsha_h)) + 12) % 24 * 60 - 12 * 60


def day_shift(t_iso, ra_deg, dec_deg, obsha_h, equinox='J2000'):
    """Returns (shift_days in {-1,0,1}, residual_min at the chosen shift)."""
    base = Time(list(t_iso), scale='utc')
    R = np.array([ha_residual_min((base + d * u.day).isot, ra_deg, dec_deg, obsha_h, equinox) for d in (-1, 0, 1)])
    k = np.argmin(np.abs(R), axis=0)
    sh, res = k - 1, R[k, np.arange(R.shape[1])]
    # fallback (A5): header HA unusable (best residual > 30 min) -> the majority convention of that year
    # (+1 day, except 1953, when the DSS dates are already UT)
    yr = np.array([int(t[:4]) for t in base.isot])
    bad = np.abs(res) > 30
    sh = np.where(bad, np.where(yr == 1953, 0, 1), sh)
    return sh, np.where(bad, np.nan, res)
