import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import geom as G

def test_roundtrip_plane():
    for ra0, dec0 in ((12.0, 3.0), (0.5, -25.0), (181.0, 62.0)):
        ra = ra0 + np.array([-4.0, 0.0, 3.3]); dec = dec0 + np.array([3.0, -3.2, 0.7])
        xi, eta = G.to_plane(ra, dec, ra0, dec0)
        r2, d2 = G.from_plane(xi, eta, ra0, dec0)
        assert np.allclose(((r2 - ra + 180) % 360) - 180, 0, atol=1e-8) and np.allclose(d2, dec, atol=1e-8)

def test_dihedral_group():
    xi, eta = np.array([1.0, 2.0]), np.array([0.5, -3.0])
    imgs = {tuple(np.round(np.r_[G.dihedral(xi, eta, k)], 9)) for k in range(8)}
    assert len(imgs) == 8
    for k in range(8):
        a, b = G.dihedral(xi, eta, k)
        assert np.allclose(np.hypot(a, b), np.hypot(xi, eta))

def test_shadow_centre_and_size():
    O, S = G.ephem('1955-04-19T08:00:00')          # ~ local midnight at Palomar
    rc, dc = G.shadow_centre(O, S)
    assert G.shadow_flags(np.array([rc]), np.array([dc]), O, S)[0]
    # angular radius of the umbra at GEO as seen from Palomar: 8-11 deg
    ang = np.arange(0, 20, 0.05)
    inside = G.shadow_flags(np.full_like(ang, rc), dc + ang, O, S) | False
    edge_n = ang[np.argmin(inside)]
    assert 7.0 < edge_n < 12.0, edge_n
    # far away is sunlit
    assert not G.shadow_flags(np.array([(rc + 90) % 360]), np.array([0.0]), O, S)[0]
    # topocentric parallax pushes the shadow south of the geocentric antisolar point for a northern observer
    ra_as, dec_as = G.radec(-S)
    assert dc < dec_as

def test_penumbra_contains_umbra():
    O, S = G.ephem('1953-01-10T09:00:00')
    rc, dc = G.shadow_centre(O, S)
    rng = np.random.default_rng(1)
    ra = rc + rng.uniform(-15, 15, 5000); dec = np.clip(dc + rng.uniform(-15, 15, 5000), -89, 89)
    u = G.shadow_flags(ra, dec, O, S); p = G.shadow_flags(ra, dec, O, S, penumbra=True)
    assert np.all(p[u]) and p.sum() > u.sum()

def test_shadow_grows_toward_earth():
    O, S = G.ephem('1953-01-10T09:00:00')
    rc, dc = G.shadow_centre(O, S, r=G.R_E + 5000)
    rng = np.random.default_rng(2)
    ra = rc + rng.uniform(-60, 60, 20000); dec = np.clip(dc + rng.uniform(-60, 60, 20000), -89, 89)
    f5 = G.shadow_flags(ra, dec, O, S, r=G.R_E + 5000).mean(); fgeo = G.shadow_flags(ra, dec, O, S).mean()
    assert f5 > fgeo
