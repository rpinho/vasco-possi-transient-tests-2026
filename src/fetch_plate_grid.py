"""Sweep a 2.5-deg grid over dec -36..+90 and record which POSS-I E plate (REGION) DSS serves at each point,
with its header, to build the full E-plate log (including plates with no VASCO transients)."""
import os, math, urllib.request, concurrent.futures as cf, time, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f'{ROOT}/data/raw/dss_grid'
pts = []
dec = 90.0
while dec >= -36.0:
    n = max(1, int(round(360*math.cos(math.radians(dec))/2.5)))
    for i in range(n): pts.append((round(360*(i+0.5)/n, 4), dec))
    dec -= 2.5
def get(p):
    r, d = p
    fn = f'{OUT}/{r:.4f}_{d:+.1f}.hdr'
    if os.path.exists(fn): return
    url = f'https://archive.stsci.edu/cgi-bin/dss_search?v=poss1_red&r={r}&d={d}&e=J2000&h=0.5&w=0.5&f=fits'
    for k in range(4):
        try:
            raw = urllib.request.urlopen(url, timeout=120).read(2880*20)
            cards = []
            for i in range(0, len(raw), 80):
                c = raw[i:i+80].decode('latin1'); cards.append(c)
                if c.startswith('END '): break
            open(fn, 'w').write('\n'.join(cards) + f'\nQUERY   = {url}\n'); return
        except Exception as e:
            time.sleep(5*(k+1))
    open(fn + '.ERR', 'w').write(url)
print(len(pts), 'points', flush=True)
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(get, pts))
print('done', flush=True)
