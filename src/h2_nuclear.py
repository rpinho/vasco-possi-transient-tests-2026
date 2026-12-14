"""H2: nuclear-test association. See FREEZE.md section H2.

python src/h2_nuclear.py controls  -> results/h2_controls.json
python src/h2_nuclear.py primary   -> results/h2_primary.json
python src/h2_nuclear.py variants  -> results/h2_variants.csv
"""
import os, sys, re, csv, json, collections, datetime as D
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 20261213
START, END = D.date(1949, 11, 19), D.date(1957, 12, 19)   # v1.0: span of the DSS plate dates
if os.environ.get('VASCO_DATES', 'corrected') != 'dss':
    START, END = D.date(1949, 11, 20), D.date(1957, 12, 20)   # A5: span of the corrected UT plate dates
END_PUB = D.date(1957, 4, 28)       # 2,718-day calendar window of Bruehl & Villarroel 2025
WINDOWS = {'[-1,+1]': (-1, 1), '[0,0]': (0, 0), '[+1,+1]': (1, 1), '[0,+1]': (0, 1), '[0,+2]': (0, 2), '[-3,+3]': (-3, 3)}
SYNODIC = 29.530589


def dnum(d):
    return (d - START).days


def decode(s):
    d, t = s.split('T'); hh, cc = t.split(':')[:2]
    return D.datetime.fromisoformat(d) + D.timedelta(hours=int(hh) + int(cc) / 100)


def load_plates(dates=None):
    """dates: 'corrected' (default, A5) or 'dss' (v1.0). Corrected UT = decoded DSS time + day shift: the shift from the
    DSS header (data/plates.csv) where there is one, else the same hour-angle rule on the plate list (J2000 centre)."""
    dates = dates or os.environ.get('VASCO_DATES', 'corrected')
    rows = []
    for l in open(f'{ROOT}/data/raw/SurveyPlateList.utf8.txt'):
        m = re.search(r'POSSI-E\s+(XE(\d+)[AB]?)\s+(\S+)\s+(\S+)\s.*?(\d{4}-\d\d-\d\dT\d\d:\d\d)\S*\s+(\S+)', l)
        if not m: continue
        reg, num = m.group(1), int(m.group(2))
        t = decode(m.group(5))
        rows.append(dict(reg=reg, num=num, t=t, date=t.date(), ra=float(m.group(3)), dec=float(m.group(4)), ha=float(m.group(6))))
    if dates == 'dss':
        return rows
    hdr = {r['region']: int(r['day_shift']) for r in csv.DictReader(open(f'{ROOT}/data/plates.csv'))}
    rest = [r for r in rows if r['reg'] not in hdr]
    if rest:
        from datefix import day_shift
        sh, _ = day_shift([r['t'].isoformat() for r in rest], [r['ra'] for r in rest], [r['dec'] for r in rest],
                          [r['ha'] for r in rest], 'J2000')
        for r, d in zip(rest, sh): hdr.setdefault(r['reg'], int(d))
    for r in rows:
        r['day_shift'] = hdr[r['reg']]; r['t'] = r['t'] + D.timedelta(days=r['day_shift']); r['date'] = r['t'].date()
    return rows


def load_counts():
    T = collections.defaultdict(list)
    for x in list(csv.reader(open(f'{ROOT}/data/raw/vanish-bruehl26.txt')))[1:]:
        T[x[3]].append((float(x[0]), float(x[1]), float(x[5]), x[4]))
    return T


def load_tests():
    return list(csv.DictReader(open(f'{ROOT}/data/nuclear_tests_1949_1957.csv')))


def test_sets(tests):
    def f(pred): return sorted({D.date.fromisoformat(t['date_utc']) for t in tests if pred(t)})
    us = lambda t: t['country'] == 'USA'
    nev = lambda t: us(t) and ('NTS' in t['site'] or 'Nevada' in t['site'] or (t['lat'] and 35 < float(t['lat']) < 38.5))
    pac = lambda t: us(t) and t['lon'] and abs(float(t['lon'])) > 150
    # atmospheric = not underground, not underwater, not a zero-yield safety shot (underwater dropped after R1)
    atm = lambda t: t['type'] not in ('underground', 'underwater') and t['yield_kt'] not in ('0', '0.0') and t['shot_name'] not in ('Uncle', 'Ess', 'ESS')
    return {'all': f(lambda t: True), 'USA': f(us), 'USSR': f(lambda t: t['country'] == 'USSR'), 'UK': f(lambda t: t['country'] == 'UK'),
            'US_Nevada': f(nev), 'US_Pacific': f(pac), 'atmospheric': f(atm)}


class Design:
    """Observing days (scheduling held fixed) with per-day transient sums and plate counts."""
    def __init__(self, plates, counts, cut=None, end=END):
        U = [p for p in plates if 1 <= p['num'] <= 643 and START <= p['date'] <= end]   # includes XE001A/B
        self.U = U
        y = []
        for p in U:
            xs = counts.get(p['reg'], [])
            y.append(sum(1 for x in xs if (cut is None or cut(x))))
        self.y = np.array(y, float)
        days = sorted({p['date'] for p in U})
        self.days = days; self.dn = np.array([dnum(d) for d in days])
        di = {d: i for i, d in enumerate(days)}
        self.pday = np.array([di[p['date']] for p in U])
        self.month = np.array([p['date'].year * 12 + p['date'].month for p in U])
        self.span = dnum(end) + 1

    def daysums(self, y=None):
        y = self.y if y is None else y
        S = np.bincount(self.pday, weights=y, minlength=len(self.days))
        n = np.bincount(self.pday, minlength=len(self.days)).astype(float)
        return S, n

    def window_mask(self, tdates, lo, hi, offsets):
        """(len(offsets), ndays) bool: day in window of the test set shifted by each offset (wrapping in span).
        Test dates outside [START, end] are dropped first (R1: 1957-12-28 used to be wrapped in)."""
        tn = np.array([dnum(d) for d in tdates if 0 <= dnum(d) < self.span], int)
        M = np.zeros((len(offsets), len(self.days)), bool)
        for j, off in enumerate(offsets):
            ts = (tn + off) % self.span
            dd = (self.dn[None, :] - ts[:, None])
            M[j] = ((dd >= lo) & (dd <= hi)).any(0)
        return M


def _ratio(num_in, den_in, num_out, den_out):
    """Rate ratio; NaN when a window is empty (untestable), 0 or inf kept as extreme values."""
    with np.errstate(divide='ignore', invalid='ignore'):
        a = np.where(den_in > 0, num_in / np.where(den_in > 0, den_in, 1), np.nan)
        b = np.where(den_out > 0, num_out / np.where(den_out > 0, den_out, 1), np.nan)
        return a / b


def rr_mean(M, S, n):
    return _ratio((M * S).sum(1), (M * n).sum(1), ((~M) * S).sum(1), ((~M) * n).sum(1))


def rr_any(M, S):
    pos = (S > 0).astype(float)
    return _ratio((M * pos).sum(1), M.sum(1).astype(float), ((~M) * pos).sum(1), (~M).sum(1).astype(float))


def offsets(kind, span, rng=None):
    if kind == 'shift':
        # unique offsets mod span (R1: -1477 and +1476 were the same shift for span 2,953)
        out, seen = [], set()
        for d in range(-(span // 2), span // 2 + 1):
            if abs(d) >= 30 and d % span not in seen:
                seen.add(d % span); out.append(d)
        return out
    if kind == 'lunar':
        return sorted({int(round(k * SYNODIC)) for k in range(-200, 201) if k != 0 and abs(k * SYNODIC) <= span / 2})
    if kind == 'year':
        return [int(round(k * 365.25)) for k in range(-7, 8) if k != 0]
    raise ValueError(kind)


def pval(obs, null):
    """Two-sided: fraction of null |log RR| >= observed. RR of 0 or inf counts as |log| = inf (extreme);
    NaN (empty window) is untestable and dropped from the null; a NaN observed RR gives NaN."""
    null = np.asarray(null, float); null = null[~np.isnan(null)]
    if obs is None or np.isnan(obs) or len(null) == 0: return float('nan')
    with np.errstate(divide='ignore'):
        lo = np.abs(np.log(null)); lob = abs(np.log(obs)) if obs > 0 else np.inf
    return float((1 + (lo >= lob - 1e-12).sum()) / (1 + len(null)))


def run_design(des, tdates, win, stat='mean', nblock=10000, rng=None, y=None):
    rng = rng or np.random.default_rng(SEED)
    lo, hi = WINDOWS[win]
    S, n = des.daysums(y)
    M0 = des.window_mask(tdates, lo, hi, [0])
    if stat == 'median':     # plate-level: P(plate count > median of all plates | in window) / P(... | out)
        yy0 = des.y if y is None else y
        y = (yy0 > np.median(yy0)).astype(float); S, n = des.daysums(y)
    f = (lambda M, S, n: rr_any(M, S)) if stat == 'any' else (lambda M, S, n: rr_mean(M, S, n))
    obs = float(f(M0, S, n)[0])
    out = dict(stat=stat, window=win, RR=obs, n_days=len(des.days), n_plates=len(des.U), n_days_in_window=int(M0.sum()),
               n_plates_in_window=int(np.isin(des.pday, np.where(M0[0])[0]).sum()))
    for kind in ('shift', 'lunar', 'year'):
        offs = offsets(kind, des.span)
        null = f(des.window_mask(tdates, lo, hi, offs), S, n)
        out[f'p_{kind}'] = pval(obs, null); out[f'null_{kind}_median'] = float(np.nanmedian(null)); out[f'n_{kind}'] = len(offs)
        out[f'null_{kind}_q'] = [float(q) for q in np.nanpercentile(null, [2.5, 97.5])]
    if nblock:
        yy = des.y if y is None else y
        nulls = []
        groups = [np.where(des.month == m)[0] for m in np.unique(des.month)]
        for _ in range(nblock):
            yp = yy.copy()
            for g in groups: yp[g] = yy[rng.permutation(g)]
            S2, n2 = des.daysums(yp); nulls.append(f(M0, S2, n2)[0])
        out['p_block'] = pval(obs, nulls)
    return out


def calendar_replication(plates, counts, tdates, win, cut=None):
    """S2b: every calendar day in 1949-11-19..1957-04-28, outcome = day has >= 1 VASCO transient."""
    from scipy.stats import fisher_exact
    days = [START + D.timedelta(d) for d in range((END_PUB - START).days + 1)]
    pos = collections.Counter()
    for p in plates:
        if 1 <= p['num'] <= 643 and START <= p['date'] <= END_PUB:
            k = sum(1 for x in counts.get(p['reg'], []) if (cut is None or cut(x)))
            pos[p['date']] += k
    lo, hi = WINDOWS[win]
    tn = np.array([dnum(d) for d in tdates]); dn = np.array([dnum(d) for d in days])
    inw = ((dn[None, :] - tn[:, None] >= lo) & (dn[None, :] - tn[:, None] <= hi)).any(0)
    y = np.array([pos[d] > 0 for d in days])
    a, b = int((y & inw).sum()), int(inw.sum()); c, d = int((y & ~inw).sum()), int((~inw).sum())
    rr = (a / b) / (c / d)
    _, p = fisher_exact([[a, b - a], [c, d - c]])
    span = len(days); tn = tn[(tn >= 0) & (tn < span)]
    def shift_null(yy):   # R1: same N-shift null as S2a, over this 2,718-day calendar
        out = []
        for off in offsets('shift', span):
            ts = (tn + off) % span; m = ((dn[None, :] - ts[:, None] >= lo) & (dn[None, :] - ts[:, None] <= hi)).any(0)
            out.append(_ratio(np.array([(yy & m).sum()]), np.array([m.sum()]), np.array([(yy & ~m).sum()]), np.array([(~m).sum()]))[0])
        return np.array(out)
    p_shift = pval(rr, shift_null(y))
    # how much of it is just the observing schedule?
    sched = collections.Counter(p['date'] for p in plates if 1 <= p['num'] <= 643 and START <= p['date'] <= END_PUB)
    o = np.array([sched[dd] > 0 for dd in days])
    rr_sched = ((o & inw).sum() / b) / ((o & ~inw).sum() / d)
    _, p_s = fisher_exact([[int((o & inw).sum()), b - int((o & inw).sum())], [int((o & ~inw).sum()), d - int((o & ~inw).sum())]])
    p_s_shift = pval(rr_sched, shift_null(o))
    return dict(window=win, n_days=len(days), days_in_window=b, transient_days_in_window=a, days_out=d, transient_days_out=c,
                RR_any=rr, fisher_p=p, p_shift=p_shift, RR_observing_schedule_alone=rr_sched, fisher_p_schedule=p_s,
                p_shift_schedule=p_s_shift,
                observing_days=int(o.sum()))


CUTS = {'all': None, 'prob>0.5': lambda x: x[2] > 0.5, 'prob>0.7': lambda x: x[2] > 0.7}


def primary(out):
    plates = load_plates(); counts = load_counts(); tests = load_tests(); TS = test_sets(tests)
    des = Design(plates, counts)
    missing = sorted(set(counts) - {p['reg'] for p in des.U})
    res = dict(universe_plates=len(des.U), observing_days=len(des.days), catalog_plates_not_in_universe=missing,
               plates_with_zero_transients=int((des.y == 0).sum()), total_transients_in_universe=int(des.y.sum()),
               n_test_dates=len(TS['all']))
    res['S2a_primary'] = run_design(des, TS['all'], '[-1,+1]', 'mean')
    res['S2a_any'] = run_design(des, TS['all'], '[-1,+1]', 'any', nblock=2000)
    res['S2a_median_split'] = run_design(des, TS['all'], '[-1,+1]', 'median', nblock=2000)
    res['S2b_replication'] = calendar_replication(plates, counts, [d for d in TS['all'] if d <= END_PUB], '[-1,+1]')
    res['S2b_replication_dayafter'] = calendar_replication(plates, counts, [d for d in TS['all'] if d <= END_PUB], '[+1,+1]')
    json.dump(res, open(out, 'w'), indent=1, default=str); print(json.dumps(res, indent=1, default=str))


def variants(out):
    plates = load_plates(); counts = load_counts(); tests = load_tests(); TS = test_sets(tests)
    rows = []
    rng = np.random.default_rng(SEED)
    for cname, cut in CUTS.items():
        des = Design(plates, counts, cut)
        for tsn, td in TS.items():
            for win in WINDOWS:
                for stat in ('mean', 'any', 'median'):
                    r = run_design(des, td, win, stat, nblock=1000, rng=rng)
                    rows.append(dict(cut=cname, tests=tsn, n_test_dates=len(td), **{k: v for k, v in r.items() if not isinstance(v, list)}))
                    print(rows[-1], flush=True)
        # within 2 deg of the plate centre is a spatial cut (needs plate centres): handled via h1 plate frames
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def controls(out, nrep_a=200, nrep_b=400):
    plates = load_plates(); counts = load_counts(); tests = load_tests(); TS = test_sets(tests)
    des = Design(plates, counts)
    rng = np.random.default_rng(SEED)
    lo, hi = WINDOWS['[-1,+1]']
    M0 = des.window_mask(TS['all'], lo, hi, [0])[0]
    inwp = M0[des.pday]
    offs = offsets('shift', des.span)
    Ms = des.window_mask(TS['all'], lo, hi, offs)
    def test(y):
        S, n = des.daysums(y)
        obs = rr_mean(M0[None, :], S, n)[0]
        return obs, pval(obs, rr_mean(Ms, S, n))
    det = []; rrs = []
    for _ in range(nrep_a):
        y = des.y[rng.permutation(len(des.y))]
        y = y + rng.poisson(0.45 * y * inwp)
        o, p = test(y); det.append(p < 0.05 and o > 1); rrs.append(o)
    fp = []
    for _ in range(nrep_b):
        y = des.y[rng.permutation(len(des.y))]
        o, p = test(y); fp.append(p < 0.05)
    res = dict(C2a_detection_rate=float(np.mean(det)), C2a_mean_RR=float(np.mean(rrs)), C2b_fp_rate=float(np.mean(fp)),
               pass_C2a=bool(np.mean(det) >= 0.8), pass_C2b=bool(0.02 <= np.mean(fp) <= 0.08))
    json.dump(res, open(out, 'w'), indent=1); print(res)


if __name__ == '__main__':
    os.makedirs(f'{ROOT}/results', exist_ok=True)
    {'power': lambda: None, 'within2': lambda: None,
     'controls': lambda: controls(f'{ROOT}/results/h2_controls.json'),
     'controls_1000': lambda: controls(f'{ROOT}/results/h2_controls_1000.json', 1000, 1000),
     'primary': lambda: primary(f'{ROOT}/results/h2_primary.json'),
     'variants': lambda: variants(f'{ROOT}/results/h2_variants.csv')}[sys.argv[1]]()


def power_curve(out):
    """A1 (pre-outcome): detection rate of the primary S2a test vs planted RR (1,000 replicates each)."""
    plates = load_plates(); counts = load_counts(); TS = test_sets(load_tests())
    des = Design(plates, counts); rng = np.random.default_rng(SEED + 7)
    lo, hi = WINDOWS['[-1,+1]']
    M0 = des.window_mask(TS['all'], lo, hi, [0])[0]; inwp = M0[des.pday]
    Ms = des.window_mask(TS['all'], lo, hi, offsets('shift', des.span))
    res = {}
    for rr in (1.2, 1.45, 1.68, 2.0, 3.0):
        det = 0
        for _ in range(1000):
            y = des.y[rng.permutation(len(des.y))]; y = y + rng.poisson((rr - 1) * y * inwp)
            S, n = des.daysums(y); o = rr_mean(M0[None, :], S, n)[0]
            det += (pval(o, rr_mean(Ms, S, n)) < 0.05) and o > 1
        res[str(rr)] = det / 1000; print(rr, det / 1000, flush=True)
    json.dump(res, open(out, 'w'), indent=1)


if __name__ == '__main__' and sys.argv[1] == 'power':
    power_curve(f'{ROOT}/results/h2_power_curve.json')


def variants_within2(out):
    """The frozen 'within 2 deg of the footprint centre' cut, using the H1 plate frames."""
    from h1_shadow import load as h1load, plane_local
    P = {pl['reg']: pl for pl in h1load()}
    plates = load_plates(); tests = load_tests(); TS = test_sets(tests)
    counts = {}
    for reg, pl in P.items():
        x, y = plane_local(pl, pl['ra'], pl['dec']); m = (np.abs(x) < 2) & (np.abs(y) < 2)
        counts[reg] = [(0, 0, 1.0, '')] * int(m.sum())
    des = Design(plates, counts); rows = []; rng = np.random.default_rng(SEED)
    for tsn, td in TS.items():
        for win in WINDOWS:
            for stat in ('mean', 'any', 'median'):
                r = run_design(des, td, win, stat, nblock=1000, rng=rng)
                rows.append(dict(cut='within2deg', tests=tsn, n_test_dates=len(td), **{k: v for k, v in r.items() if not isinstance(v, list)}))
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(rows[0])


if __name__ == '__main__' and sys.argv[1] == 'within2':
    variants_within2(f'{ROOT}/results/h2_variants_within2.csv')
