exec(open('referee/r1_audit/check.py').read().split('for tname')[0])
from astropy.coordinates import get_body
d=pd.read_csv('results/h1_variants.csv');sp=pd.read_csv('results/h1_variants_spatial.csv')
d=pd.concat([d[~d.cut.isin(sp.cut)&d.p1_deficit.notna()],sp],ignore_index=True)
def cuts(df,k,xy):
 l,m=(xy-ctr[k]).T
 return {'all':np.ones(len(k),bool),'within2deg':np.maximum(abs(l),abs(m))<2,'within2deg_disk':np.hypot(l,m)<2,'V26_quality':((df.RA>100)&(df.RA<250)&(df.DEC>3)).values,'dec>0':df.DEC.values>0}
ct=cuts(T,i,xy);ccut=cuts(C,j,cc)
ct.update({'prob>0.5':T.prob.values>.5,'prob>0.7':T.prob.values>.7,'prob<=0.5':T.prob.values<=.5,'drop_biggest_plate':i!=n.argmax(),'drop_offcentre5':norm(np.median(cp,axis=1))[i]<=1.5})
ct['V26_quality'] = ct['V26_quality'] & ct['prob>0.7']
idx=np.r_[np.tile(i,8),j]
def sky(l,m):
 v=V[i]+X[i]*np.radians(ctr[i,0]+l)[:,None]+Y[i]*np.radians(ctr[i,1]+m)[:,None]
 return v/norm(v)[:,None]
v=np.vstack([sky(s*l,q*m) for l,m in [(x,y),(y,x)] for s in (1,-1) for q in (1,-1)]+[vec(C.RA,C.DEC)])
for name,dt in [('start',a),('mid',a+e/2),('end',a+e),('ctrl',b)]:
 t=Time(dt.to_numpy());o=loc.get_gcrs(t).cartesian.xyz.to_value(u.km).T;s=get_body('sun',t).cartesian.xyz.to_value(u.km).T
 ds=norm(s);axis=-s/ds[:,None]
 A=(o*axis).sum(1)[idx];B=(v*axis[idx]).sum(1);D=(o[idx]*v).sum(1);F=D**2-norm(o)[idx]**2
 for r,g in d[d.clock==name].groupby('r_km'):
  print(name,r,flush=True)
  z=A+B*(np.sqrt(r*r+F)-D)
  for model,sub in g.groupby('model'):
   flag=(z>0)&(r*r-z*z<(6371+z*dict(umbra=-689329,cylinder=0,penumbra=702071)[model]/ds[idx])**2)
   ff=flag[:-len(j)].reshape(8,-1);fc=flag[-len(j):]
   for k,row in sub.iterrows():
    m=ct[row.cut];u0=ccut.get(row.cut,ccut['all'])
    cnt=np.array([np.bincount(i[m&f],minlength=len(n)) for f in ff]).T
    N=np.bincount(i[m],minlength=len(n));K=np.bincount(j[u0],minlength=len(n))
    E=N@(np.bincount(j[u0&fc],minlength=len(n))/np.maximum(1,K))
    dist=np.ones(1);base=cnt.min(1);obs=cnt[:,0].sum()
    for c in cnt[np.ptp(cnt,axis=1)>0]:dist=np.convolve(dist,np.bincount(c-c.min())/8)
    p=dist[:obs-base.sum()+1].sum()
    d.loc[k,['exact','mean','hits','active','empty']]=p,cnt.sum()/8,(cnt[:,0]>0).sum(),(np.ptp(cnt,axis=1)>0).sum(),((N>0)&(K==0)).sum()
    if obs!=row.O or abs(E-row.E_ctrl)>1e-6 or abs(p-row.p1_exact_deficit)>1e-10:print('DIFF',k,name,r,model,row.cut,obs,row.O,E,row.E_ctrl,p,row.p1_exact_deficit)
d.to_csv('_referee_audit/sky.csv',index=False)
print(d.groupby('alt_km').agg({'R1':['size','min','max'],'p1_deficit':lambda a:(a<.05).sum(),'exact':[lambda a:(a<.05).sum(),'min'],'empty':'max'}))
cols=['alt_km','model','clock','cut','O','mean','R1','p1_deficit','exact','hits','active']
print(d[(d.p1_deficit<.05)|(d.exact<.05)|((d.R1>1)&(d.p1_two<.05))|((d.r_km==42164)&(d.cut=='all')&(d.model=='cylinder'))|((d.cut=='V26_quality')&(d.clock=='mid'))][cols].to_string(index=False))
