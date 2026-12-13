"""Shared geometry: Earth-shadow membership for a line of sight from Palomar, plate tangent-plane coordinates,
footprints and dihedral transforms. Pure numpy except for the per-plate ephemeris (astropy), which is cached.

Shadow model (frozen in FREEZE.md):
  observer O = Palomar, geocentric GCRS position at time t (km)
  line of sight u from ICRS/J2000 RA, Dec (GCRS axes = ICRS axes; aberration ignored, < 30")
  P = O + s u with s > 0 chosen so |P| = r (geocentric radius of the hypothetical reflector)
  anti-sun unit vector a = -S/|S| (S = geocentric Sun position)
  x = P.a ; rho = |P - x a|
  umbra:    x > 0 and rho < R_E - x (R_SUN - R_E)/|S|
  penumbra: x > 0 and rho < R_E + x (R_SUN + R_E)/|S|   (includes umbra)
  cylinder: x > 0 and rho < R_E  (the model that reproduces the SVO control-sample flags)
"""
import functools, warnings
import numpy as np

warnings.filterwarnings('ignore', message='.*dubious year.*')
warnings.filterwarnings('ignore', message='.*polar motion.*')

R_E = 6371.0          # km, mean Earth radius (variant: 6378.137, or + atmosphere)
R_SUN = 695700.0      # km
R_GEO = 42164.0       # km geocentric (GEO)
PAL_LAT, PAL_LON, PAL_H = 33.3563, -116.8650, 1712.0


def unitvec(ra_deg, dec_deg):
    ra = np.radians(ra_deg); dec = np.radians(dec_deg)
    return np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], axis=-1)


def radec(v):
    v = np.asarray(v, float)
    ra = np.degrees(np.arctan2(v[..., 1], v[..., 0])) % 360
    dec = np.degrees(np.arctan2(v[..., 2], np.hypot(v[..., 0], v[..., 1])))
    return ra, dec


@functools.lru_cache(maxsize=None)
def ephem(t_isot):
    """(observer GCRS km, Sun GCRS km) at UTC t_isot."""
    from astropy.time import Time
    from astropy.coordinates import EarthLocation, get_body
    import astropy.units as u
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        t = Time(t_isot, scale='utc')
        loc = EarthLocation(lat=PAL_LAT * u.deg, lon=PAL_LON * u.deg, height=PAL_H * u.m)
        o, _ = loc.get_gcrs_posvel(t)
        s = get_body('sun', t).cartesian
        O = np.array([o.x.to_value(u.km), o.y.to_value(u.km), o.z.to_value(u.km)])
        S = np.array([s.x.to_value(u.km), s.y.to_value(u.km), s.z.to_value(u.km)])
    return O, S


def shadow_flags(ra, dec, O, S, r=R_GEO, re=R_E, penumbra=False, model=None):
    """Boolean array: is the point at geocentric radius r along each line of sight inside Earth's umbra
    (or penumbra if penumbra=True)?"""
    u = unitvec(np.asarray(ra, float), np.asarray(dec, float))
    ou = u @ O
    disc = ou ** 2 - O @ O + r ** 2
    s = -ou + np.sqrt(np.maximum(disc, 0))
    P = O[None, :] + s[:, None] * u
    dS = np.linalg.norm(S); a = -S / dS
    x = P @ a
    rho = np.linalg.norm(P - x[:, None] * a[None, :], axis=1)
    if model == 'cylinder':
        lim = np.full_like(x, re)
    elif penumbra or model == 'penumbra':
        lim = re + x * (R_SUN + re) / dS
    else:
        lim = re - x * (R_SUN - re) / dS
    return (x > 0) & (rho < lim) & (disc > 0)


def shadow_centre(O, S, r=R_GEO):
    """Topocentric RA, Dec of the centre of the shadow (the point at radius r on the anti-sun axis)."""
    a = -S / np.linalg.norm(S)
    v = r * a - O
    return radec(v)


# ---- plate tangent-plane coordinates (gnomonic about the plate centre, axes along the centre's RA/Dec) ----
def to_plane(ra, dec, ra0, dec0):
    ra = np.radians(ra); dec = np.radians(dec); ra0 = np.radians(ra0); dec0 = np.radians(dec0)
    cosc = np.sin(dec0) * np.sin(dec) + np.cos(dec0) * np.cos(dec) * np.cos(ra - ra0)
    xi = np.cos(dec) * np.sin(ra - ra0) / cosc
    eta = (np.cos(dec0) * np.sin(dec) - np.sin(dec0) * np.cos(dec) * np.cos(ra - ra0)) / cosc
    return np.degrees(xi), np.degrees(eta)


def from_plane(xi, eta, ra0, dec0):
    xi = np.radians(xi); eta = np.radians(eta); ra0 = np.radians(ra0); dec0 = np.radians(dec0)
    rho = np.hypot(xi, eta); c = np.arctan(rho)
    with np.errstate(invalid='ignore', divide='ignore'):
        dec = np.arcsin(np.cos(c) * np.sin(dec0) + np.where(rho > 0, eta * np.sin(c) * np.cos(dec0) / rho, 0))
        ra = ra0 + np.arctan2(xi * np.sin(c), rho * np.cos(dec0) * np.cos(c) - eta * np.sin(dec0) * np.sin(c))
    return np.degrees(ra) % 360, np.degrees(dec)


DIHEDRAL = [(1, 0, 0, 1), (0, -1, 1, 0), (-1, 0, 0, -1), (0, 1, -1, 0),
            (-1, 0, 0, 1), (1, 0, 0, -1), (0, 1, 1, 0), (0, -1, -1, 0)]


def dihedral(xi, eta, k):
    a, b, c, d = DIHEDRAL[k]
    return a * xi + b * eta, c * xi + d * eta
