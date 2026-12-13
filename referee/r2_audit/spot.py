import sys,numpy as np,pandas as pd
sys.path.insert(0,'src')
from astropy.utils import iers
iers.conf.auto_download=False
import h1_shadow as H
from astropy.time import Time
from astropy.coordinates import EarthLocation,get_body
import astropy.units as u
P=H.load()
times=[p['clock']['start'] for p in P];t=Time(times)
loc=EarthLocation.from_geodetic(-116.865*u.deg,33.3563*u.deg,1712*u.m)
ep=dict(zip(times,zip(loc.get_gcrs(t).cartesian.xyz.to_value(u.km).T,get_body('sun',t).cartesian.xyz.to_value(u.km).T)))
H.G.ephem=ep.__getitem__
rng=np.random.default_rng(H.SEED+11)
for row in pd.read_csv('results/h1_variants_spatial.csv').iloc[:4].itertuples():
 cut,sup=H.SPATIAL[row.cut]
 r,_=H.analyse(P,dict(clock=row.clock,r=row.r_km,model=row.model),cut,2000,5000,rng,1000,support=sup)
 print(row.cut,r['E_unif'],r['E_ctrl'])
 for k,v in r.items():
  if hasattr(row,k):assert np.isclose(getattr(row,k),v,equal_nan=True),k
import h3_align as h
from scipy.spatial import cKDTree
cat,_=h.real_catalog(P)
for c in [cat]+[h.null_rotate(cat,np.random.default_rng(seed)) for seed in range(3)]:
 print(sum(np.array([len(cKDTree(np.c_[x,y]).query_pairs(d,output_type='ndarray')) for d in [10,100,600]]) for x,y in c))
