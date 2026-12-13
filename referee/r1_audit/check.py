import numpy as np,pandas as pd,warnings
from astropy.utils import iers
iers.conf.auto_download=False
from astropy.coordinates import EarthLocation,get_sun,SkyCoord,FK5
from astropy.time import Time
import astropy.units as u
warnings.simplefilter("ignore")
P=pd.read_csv('data/plates.csv').set_index('region')
T,C=[pd.read_csv('data/raw/vanish-bruehl26'+s+'.txt').rename(columns={'#RA':'RA'}) for s in ('','-controlsample')]
n=T.groupby('name').size().loc[P.index].values
print(n.min(),n.max(),np.median(n),(n<122).mean(),T.ut_observation.min(),T.ut_observation.max(),(T.DEC>0).sum(),(T.prob>.5).sum(),len(T.query('prob>.7 and 100<RA<250 and DEC>3')))
assert (C.groupby('name').size()==100).all()
for i,r in P.iterrows():
 h={s[:8].strip():s[10:].split('/')[0].strip(" '") for s in open('data/raw/dss_headers/'+i+'.hdr').read().splitlines()}
 assert h['DATE-OBS']==r.dss_date_obs and float(h['EXPOSURE'])==r.exposure_min and float(h['OBSHA'])==r.obsha_h
def decode(s,f=36):return pd.to_datetime(s.str[:13]+':00')+pd.to_timedelta(s.str[14:16].astype(int)*f,unit='s')
a=decode(P.dss_date_obs);b=decode(P.dss_date_obs,60);e=pd.to_timedelta(P.exposure_min,unit='min')
for df,t in [(T,a),(C,b)]:print('time errors', (pd.to_datetime(df.ut_observation)!=df.name.map(t)).sum())
print((P.dss_date_obs.str[14:16].astype(int)>=60).sum(),((b-a).dt.total_seconds()/60).describe(),P.exposure_min.value_counts())
loc=EarthLocation.from_geodetic(-116.865*u.deg,33.3563*u.deg,1712*u.m)
c=SkyCoord(P.ra_c_hdr.values*u.deg,P.dec_c_hdr.values*u.deg).transform_to(FK5(equinox=Time(a.to_numpy())))
for dt in [a,b,a+e/2,a-e/2]:
 ha=(Time(dt.to_numpy()).sidereal_time('apparent',longitude=loc.lon).hour-c.ra.hour+12)%24-12
 for sign in [1,-1]:
  z=(ha+sign*P.obsha_h)*60
  print('HA',sign,np.percentile(z,[0,10,25,50,75,90,100]),np.median(abs(z)),(abs(z)>30).sum())
 zd=np.degrees(np.arccos(np.sin(loc.lat.rad)*np.sin(c.dec.rad)+np.cos(loc.lat.rad)*np.cos(c.dec.rad)*np.cos(ha*np.pi/12)))
 print('ZD med abs',np.median(abs(zd-P.obszd_deg)))
def vec(ra,dec):
 l,d=np.deg2rad([ra,dec]);return np.stack((np.cos(l)*np.cos(d),np.sin(l)*np.cos(d),np.sin(d)),axis=-1)
def norm(x):return np.linalg.norm(x,axis=-1)
V=vec(P.ra_c_hdr,P.dec_c_hdr);X=vec(P.ra_c_hdr+90,P.dec_c_hdr*0);Y=np.cross(V,X)
def project(df):
 i=P.index.get_indexer(df.name);v=vec(df.RA,df.DEC)
 return i,np.degrees(np.array([(v*q[i]).sum(1)/(v*V[i]).sum(1) for q in [X,Y]]).T)
j,cc=project(C);i,xy=project(T)
cp=np.array([cc[j==k] for k in range(len(P))]);ctr=(cp.max(1)+cp.min(1))/2;h=np.ptp(cp,axis=1).max(1)/2
print('off',P.index[norm(np.median(cp,axis=1))>1.5],np.percentile(h,[0,25,50,75,100]))
x,y=(xy-ctr[i]).T;out=np.maximum(abs(x),abs(y))>h[i]
print('out',out.sum(),len(set(i[out])),(np.hypot(x,y)<2).sum(),(np.maximum(abs(x),abs(y))<2).sum())
for tname,dt in [('raw',b),('decoded',a),('mid',a+e/2),('end',a+e),('early',a+e/2-pd.Timedelta(minutes=20)),('late',a+e/2+pd.Timedelta(minutes=20))]:
 t=Time(dt.to_numpy());O=loc.get_gcrs(t).cartesian.xyz.to_value(u.km).T;S=get_sun(t).cartesian.xyz.to_value(u.km).T
 def test(idx,v,umb=True):
  o=O[idx];s=S[idx];r=42164
  p=o+(np.sqrt(r*r-norm(np.cross(o,v))**2)-(o*v).sum(1))[:,None]*v
  if umb:
   q=s-p
   return np.arccos(np.clip(-(p*q).sum(1)/r/norm(q),-1,1))+np.arcsin(695700/norm(q))<np.arcsin(6371/r)
  return ((p*s).sum(1)<0)&(norm(np.cross(p,s))/norm(s)<6371)
 for umb in [False,True]:
  ct=test(j,vec(C.RA,C.DEC),umb);tr=test(i,vec(T.RA,T.DEC),umb)
  f=np.bincount(j,ct,minlength=len(n))/100
  print(tname,umb,tr.sum(),ct.sum(),n@f,n.sum()*f.mean(),(ct!=C.in_earth_shadow).sum(),P.index[np.unique(i[tr])].tolist(),(tr&out).sum())
 if tname!='mid':continue
 def sky(k,x,y):
  v=V[k]+X[k]*np.radians(ctr[k,0]+x)[:,None]+Y[k]*np.radians(ctr[k,1]+y)[:,None]
  return v/norm(v)[:,None]
 cnt=np.array([np.bincount(i,test(i,sky(i,s*l,r*m)),minlength=len(n)) for l,m in [(x,y),(y,x)] for s in (1,-1) for r in (1,-1)]).T
 dist=np.array([1.])
 for k,row in enumerate(cnt):
  if row.max():
   print(P.index[k],n[k],row,row.mean(),row.var(),out[i==k].sum())
   dist=np.convolve(dist,np.bincount(row.astype(int))/8)
 v=cnt.var(1)
 print('exact',cnt.mean(1).sum(),np.sqrt(v.sum()),dist[:424].sum(),np.searchsorted(dist.cumsum(),[.025,.975]),v.sum()**2/(v@v))
 for k in np.where(norm(V+S/norm(S)[:,None])<.5)[0]:
  z=np.linspace(-h[k],h[k],301);l,m=np.meshgrid(z,z)
  f=test(k,sky(k,l.ravel(),m.ravel()))
  if f.any():print('grid',P.index[k],f.mean())
