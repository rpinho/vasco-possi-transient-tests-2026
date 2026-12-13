exec(open('_referee_audit/check.py').read().split('for tname')[0])
from astropy.coordinates import get_body
df=pd.read_csv('results/h1_variants.csv')
for name,dt in [('start',a),('mid',a+e/2),('end',a+e),('ctrl',b)]:
 t=Time(dt.to_numpy());o=loc.get_gcrs(t).cartesian.xyz.to_value(u.km).T;s=get_body('sun',t).cartesian.xyz.to_value(u.km).T
 for catalog,idx in [(T,i),(C,j)]:
  v=vec(catalog.RA,catalog.DEC)
  O=o[idx];S=s[idx];ds=norm(S);b1=(v*O).sum(1)
  for r,g in df[(df.clock==name)&(df.cut=='all')].groupby('r_km'):
   p=O+(np.sqrt(r*r-norm(np.cross(O,v))**2)-b1)[:,None]*v
   rho=norm(np.cross(p,S))/ds;z=-(p*S).sum(1)/ds
   for row in g.itertuples():
    lim=6371+z*dict(umbra=-689329,cylinder=0,penumbra=702071)[row.model]/ds
    flag=(rho<lim)&(z>0)
    actual=(flag.sum() if catalog is T else n@np.bincount(j,flag,minlength=len(n))/100)
    target=row.O if catalog is T else row.E_ctrl
    if abs(actual-target)>.00001:print('DIFF',name,r,row.model,'T' if catalog is T else 'C',actual,target)
