import sys,re,numpy as np,pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0,'src')
import h3_align as h
from astropy.utils import iers
iers.conf.auto_download=False
P=h.load()
cat,hs=h.real_catalog(P)
groups=[h.fof(x,y,600) for x,y in cat]
def pairs(c):
 return sum((cKDTree(np.c_[x,y]).count_neighbors(cKDTree(np.c_[x,y]),[10,30,100,600])-len(x))//2 for x,y in c)
print('components',max(max(np.bincount(g)) for g in groups),pairs(cat))
for seed in range(3):print('draw',pairs(h.null_rotate(cat,np.random.default_rng(seed),groups=groups)))
print('quality',[(pl['reg'],sum((pl['prob']>.7)&(pl['ra']>100)&(pl['ra']<250)&(pl['dec']>3))) for pl in P if pl['reg'] in ['XE422','XE415','XE356','XE369','XE413','XE472','XE475','XE532']])
import h2_nuclear as N
U=N.load_plates()
ts=N.test_sets(N.load_tests())['all']
import datetime as d
for add in [[],[dict(num=1,date=d.date(1952,8,k),reg='XE001'+s) for k,s in [(21,'B'),(22,'A')]]]:
 ds=N.Design(U+add,N.load_counts())
 good=[t for t in ts if t<=N.END]
 print('shift',N.run_design(ds,ts if not add else good,'[-1,+1]',nblock=0))
 print('cal',N.calendar_replication(U+add,N.load_counts(),[t for t in ts if t<=N.END_PUB],'[-1,+1]'))
b=pd.concat([pd.read_csv(f'results/h2_variants{ext}.csv') for ext in ('','_within2')])
print(b[b.p_block<.05].groupby('stat').size())
print('pub',610*107875/114300,1-349/107875*114300/610)
