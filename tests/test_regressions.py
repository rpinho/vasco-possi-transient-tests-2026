"""Every bug becomes a permanent test (SWARM_IT_RULES 4)."""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import geom as G


def test_dss_decimal_hour_decoding():
    # DSS/STScI DATE-OBS stores decimal hours as HH:hh; '09:95' is 09:57:00, not an invalid minute
    from h2_nuclear import decode
    assert decode('1952-08-21T09:95:00').strftime('%H:%M:%S') == '09:57:00'
    assert decode('1955-04-19T06:47:00').strftime('%H:%M:%S') == '06:28:12'


def test_sunlit_pts_terminates_on_fully_shadowed_plate():
    # bug 2026-12-13: glint placement looped forever on a plate fully inside the umbra
    import h1_shadow as H
    O, S = G.ephem('1955-04-19T08:00:00')
    rc, dc = G.shadow_centre(O, S)
    pl = dict(ra0=rc, dec0=dc, cx=0.0, cy=0.0, h=0.5, clock=dict(mid='1955-04-19T08:00:00'))
    geo = dict(r=G.R_GEO, model='umbra', clock='mid')
    gr, gd = H.sunlit_pts(pl, 50, geo, np.random.default_rng(0))
    assert len(gr) == 0


def test_line_finder_recovers_planted_line_and_ignores_close_pairs():
    import h3_align as H
    rng = np.random.default_rng(3)
    x = rng.uniform(-1e4, 1e4, 300); y = rng.uniform(-1e4, 1e4, 300)
    al = np.array([-150., -40, 30, 140])
    x = np.r_[x, 500 + al * 0.6]; y = np.r_[y, -800 + al * 0.8]
    L = H.lines_on_plate(x, y)
    assert any(set(range(300, 304)) <= set(s) for s in L)
    # three points within 10" of each other are never a line
    L2 = H.lines_on_plate(np.array([0., 3, 6]), np.array([0., 0, 0]))
    assert L2 == []


# ---- referee R1 findings (2026-12-13) ----
def test_shift_offsets_are_unique_mod_span():
    # R1: -1477 and +1476 were the same wrapped shift for span 2,953
    from h2_nuclear import offsets
    for span in (2953, 2718, 2954):
        o = offsets('shift', span)
        assert len(o) == len({d % span for d in o})
        assert all(abs(d) >= 30 for d in o)


def test_test_dates_outside_span_are_dropped_not_wrapped():
    # R1: the 1957-12-28 test (after END) was wrapped into the start of the calendar
    import datetime as D, h2_nuclear as H
    des = H.Design.__new__(H.Design)
    des.days = [H.START, H.START + D.timedelta(1)]; des.dn = np.array([0, 1]); des.span = 10
    late = H.START + D.timedelta(10)          # one day past the span: would wrap to day 0
    M = des.window_mask([late], 0, 0, [0])
    assert not M.any()


def test_suffixed_plate_ids_are_parsed():
    # R1: the regex dropped XE001A and XE001B
    import h2_nuclear as H
    regs = {p['reg'] for p in H.load_plates()}
    assert {'XE001A', 'XE001B'} <= regs


def test_zero_and_empty_ratios():
    # R1: RR = 0 was silently dropped from nulls; empty windows must be untestable (NaN), not 0
    import h2_nuclear as H
    assert H.pval(0.0, [1.0, 2.0, 0.5, 0.0]) == 0.4      # 0 is extreme; ties with the null 0
    assert np.isnan(H.pval(float('nan'), [1.0]))
    M = np.array([[False, False]]); S = np.array([3., 4.]); n = np.array([1., 1.])
    assert np.isnan(H.rr_mean(M, S, n)[0])
    M = np.array([[True, False]]); S = np.array([0., 4.])
    assert H.rr_mean(M, S, n)[0] == 0.0


def test_n1_exact_convolution_matches_brute_force():
    import itertools, h1_shadow as H
    cnt = np.array([[3, 0, 1, 2, 5, 0, 1, 1], [2, 2, 0, 4, 1, 3, 0, 2]])
    O = cnt[:, 0].sum()
    brute = np.mean([a + b <= O for a, b in itertools.product(cnt[0], cnt[1])])
    r = H.n1_test(cnt, 100, np.random.default_rng(0))
    assert abs(r['p1_exact_deficit'] - brute) < 1e-12


def test_line_finder_known_limitation_greedy_spacing():
    # R1 counterexample, kept as a documented limitation of the frozen H3 finder (H3 is reported INCONCLUSIVE):
    # collinear x = 0, 20, 25, 50, 90 returns only (0, 20, 50, 90); the equally maximal set with 25 is missed.
    import h3_align as H
    x = np.array([0., 20, 25, 50, 90]); y = np.zeros(5)
    L = H.lines_on_plate(x, y)
    assert L == [(0, 1, 3, 4)]


def test_line_finder_known_limitation_projected_spacing():
    # R1 counterexample: (0,0), (9.9,2), (50,0), (90,0) meet the Euclidean separation, width and segment rules,
    # but the projected-spacing filter returns only a triple. Pinned so any change to the finder is noticed.
    import h3_align as H
    x = np.array([0., 9.9, 50, 90]); y = np.array([0., 2, 0, 0])
    L = H.lines_on_plate(x, y)
    assert max(len(s) for s in L) == 3


def test_a5_date_shift():
    """A5: XE002 (DSS 1952-08-21T09:95) is one day early; the header hour angle picks +1 day. 1953 plates keep 0."""
    import csv, os
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    P = {r['region']: r for r in csv.DictReader(open(f'{ROOT}/data/plates.csv'))}
    assert P['XE002']['day_shift'] == '1' and P['XE002']['t_utc'] == '1952-08-22T09:57:00'
    assert P['XE010']['day_shift'] == '1'          # 1953 exception in VI/25 terms, but the header HA says +1
    assert sum(r['day_shift'] == '1' for r in P.values()) == 478
