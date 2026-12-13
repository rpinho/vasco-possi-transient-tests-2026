"""Fetch the DSS (STScI) POSS-I E FITS header for each plate in the SVO control sample.
Position used: median control-source position on that plate (control sample only, not transients).
Writes data/raw/dss_headers/<REGION>.hdr (ascii cards) for every plate whose returned REGION matches."""
import csv, collections, statistics as S, urllib.request, os, sys, concurrent.futures as cf, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = list(csv.reader(open(f'{ROOT}/data/raw/vanish-bruehl26-controlsample.txt')))[1:]
pos = collections.defaultdict(list)
for x in C: pos[x[3]].append((float(x[0]), float(x[1])))
def cen(v):
    import math
    xs = [math.cos(math.radians(d))*math.cos(math.radians(r)) for r,d in v]; ys=[math.cos(math.radians(d))*math.sin(math.radians(r)) for r,d in v]; zs=[math.sin(math.radians(d)) for r,d in v]
    x,y,z = S.median(xs),S.median(ys),S.median(zs)
    return math.degrees(math.atan2(y,x))%360, math.degrees(math.atan2(z,(x*x+y*y)**.5))
def hdr(raw):
    out=[]
    for i in range(0, len(raw), 80):
        c = raw[i:i+80].decode('latin1')
        out.append(c)
        if c.startswith('END '): break
    return out
def get(p):
    fn = f'{ROOT}/data/raw/dss_headers/{p}.hdr'
    if os.path.exists(fn): return p, 'cached'
    r, d = cen(pos[p])
    url = f'https://archive.stsci.edu/cgi-bin/dss_search?v=poss1_red&r={r:.5f}&d={d:.5f}&e=J2000&h=1.0&w=1.0&f=fits'
    for k in range(4):
        try:
            raw = urllib.request.urlopen(url, timeout=120).read(2880*20)
            h = hdr(raw); reg = [c for c in h if c.startswith('REGION')]
            got = reg[0].split("'")[1].strip() if reg else '?'
            open(fn if got == p else fn + f'.MISMATCH_{got}', 'w').write('\n'.join(h) + f'\nQUERY   = {url}\n')
            return p, got
        except Exception as e:
            time.sleep(5*(k+1)); err = e
    return p, f'ERR {err}'
with cf.ThreadPoolExecutor(4) as ex:
    for p, g in ex.map(get, sorted(pos)):
        if g not in (p, 'cached'): print(p, g, flush=True)
print('done')
