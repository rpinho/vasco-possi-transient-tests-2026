import sys,numpy as np
sys.path.insert(0,'src')
from astropy.utils import iers
iers.conf.auto_download=False
import h1_shadow as H,geom
P=H.load()
for shape in ['square','circle']:
 for model in ['cylinder','umbra','penumbra']:
  dist=np.ones(1);obs=0
  for pl in P:
   x,y=H.plane_local(pl,pl['ra'],pl['dec'])
   cut=(np.hypot(x,y) if shape=='circle' else np.maximum(abs(x),abs(y)))<2
   if not cut.any():continue
   row=H.image_flags(pl,pl['ra'][cut],pl['dec'][cut],dict(r=31371,model=model,clock='end')).sum(1)
   if row.max():
    obs+=row[0];dist=np.convolve(dist,np.bincount(row)/8)
  print(shape,model,obs,dist@np.arange(len(dist)),dist[:obs+1].sum(),flush=True)
