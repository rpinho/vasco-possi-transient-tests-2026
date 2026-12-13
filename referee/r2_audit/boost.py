import sys,numpy as np,json
sys.path.insert(0,'src')
import h2_nuclear as H
ds=H.Design(H.load_plates(),H.load_counts())
ts=np.array([H.dnum(t) for t in H.test_sets(H.load_tests())['all'] if H.START<=t<=H.END])
d=ds.dn[ds.pday]
off=np.r_[0,30:2924]
q=np.zeros((len(off),2953),bool)
q[np.arange(len(off))[:,None],(ts+off[:,None])%2953]=True
M=np.logical_or.reduce([np.pad(q,((0,0),(1,1)))[:,d+k] for k in [0,1,2]]).astype(float)
n=M.sum(1)[:,None]
def simulation(rng,rr,N):
 ys=[]
 for _ in range(N):
  y=rng.permutation(ds.y)
  if rr:y+=rng.poisson((rr-1)*y*M[0])
  ys.append(y)
 Y=np.stack(ys,axis=1);s=M@Y
 R=(s/n)/((Y.sum(0)-s)/(644-n))
 a=abs(np.log(R));p=(a>=a[0]-1e-12).mean(0)
 print(rr,N,R[0].mean(),((p<.05)&(R[0]>1 if rr else True)).mean())
for N in [200,1000]:
 rng=np.random.default_rng(20261213)
 simulation(rng,1.45,N);simulation(rng,None,max(400,N))
rng=np.random.default_rng(20261220)
for r in [1.2,1.45,1.68,2.,3.]:simulation(rng,r,1000)
