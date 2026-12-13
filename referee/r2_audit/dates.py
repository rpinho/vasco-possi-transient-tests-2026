import pandas as pd,numpy as np,re,glob
from scipy.stats import fisher_exact
A=pd.read_csv('data/nuclear_tests_1949_1957.csv')
T=pd.read_csv('data/raw/vanish-bruehl26.txt')
log=re.findall(r'POSSI-E\s+(XE\w+)\s+.*?(19\d\d-\d\d-\d\dT\d\d:\d\d)',open('data/raw/SurveyPlateList.utf8.txt').read())
print(len(log),sum(int(t[-2:])>=60 for _,t in log),len(A),A.time_utc.isna().sum(),A.date_utc.nunique())
U=pd.Series({k:t[:10] for k,t in log if int(k[2:5])<=643 and '1949-11-19'<=t[:10]<='1957-12-19'})
def num(x):return (pd.to_datetime(x)-pd.Timestamp('1949-11-19')).dt.days.values
d=num(U);L=2953;days,idx=np.unique(d,return_inverse=True)
print(len(d),len(days))
us=A.country=='USA'
sets={'USA':us,'USSR':A.country=='USSR','UK':A.country=='UK','US_Nevada':us&(A.site.str.contains('NTS|Nevada')|A.lat.between(35,38.5)),'US_Pacific':us&(abs(A.lon)>150),'atmospheric':~A.type.isin(['underground','underwater'])&(A.yield_kt!=0),'all':A.index>=0}
z={};exec(open('referee/r1_audit/check.py').read().split('for tname')[0],z)
m=np.maximum(abs(z['x']),abs(z['y']))<2
ys={k:T.name[q].value_counts().reindex(U.index,fill_value=0).values for k,q in [('all',T.prob.notna()),('prob>0.5',T.prob>.5),('prob>0.7',T.prob>.7),('within2deg',m)]}
b=pd.concat([pd.read_csv(f) for f in glob.glob('results/h2*csv')],ignore_index=True)
def mask(t,w,L,days,offs):
 t=np.unique(t[(t>=0)&(t<L)])
 grid=np.zeros((len(offs),L),bool)
 grid[np.arange(len(offs))[:,None],(offs[:,None]+t)%L]=True
 M=np.zeros((len(offs),len(days)),bool)
 for r in range(w[0],w[1]+1):
  k=days-r;sel=(k>=0)&(k<L);M[:,sel]|=grid[:,k[sel]]
 return M
def score(M,s,n):
 x=(s*M).sum(1);y=(n*M).sum(1)
 with np.errstate(all='ignore'):
  rr=x/y/((s.sum()-x)/(n.sum()-y))
  u=np.abs(np.log(rr))
  p=(1+sum(u[1:]>=u[0]-1e-12))/(1+sum(~np.isnan(u[1:]))) if not np.isnan(u[0]) else np.nan
 return rr[0],p,np.nanmedian(rr[1:]),sum(~np.isnan(u[1:]))
def sh(L):return np.r_[0,30:L-29]
def bc(y):return np.bincount(idx,y)
n=bc(np.ones(len(d)))
for (ts,win),g in b.groupby(['tests','window']):
 t=num(A[sets[ts]].date_utc);w=list(map(int,win[1:-1].split(',')))
 for typ,offs in [('shift',sh(L)),('lunar',np.rint(np.arange(-49,50)*29.530589).astype(int)),('year',np.rint(np.arange(-7,8)*365.25).astype(int))]:
  M=mask(t,w,L,days,np.r_[0,offs[offs!=0]])
  for k,row in g.iterrows():
   y=ys[row.cut];s=bc(y)
   val=score(M,*{'mean':(s,n),'median':(bc(y>np.median(y)),n),'any':(s>0,np.ones(len(s)))}[row.stat])
   b.loc[k,'valid_'+typ]=val[-1]
   if not np.allclose(val[:3],[row.RR,row['p_'+typ],row['null_'+typ+'_median']],equal_nan=True,atol=1e-12,rtol=1e-12) or M[0]@n!=row.n_plates_in_window or M[0].sum()!=row.n_days_in_window:print('ERROR',k,typ,val)
print(len(b),b.RR.count(),b.p_shift.count(),b.filter(regex='^valid').min())
print(b[b.p_shift<.05][['tests','cut','window','stat','RR','p_shift','n_plates_in_window','valid_shift']].to_string(index=False))
for w in [(-1,1),(1,1)]:
 L=2718;M=mask(num(A.date_utc),w,L,np.arange(L),sh(L))
 for s in [np.bincount(d,ys['all'])[:L]>0,np.bincount(d)[:L]>0]:
  table=[[s[g].sum(),sum(~s[g])] for g in [M[0],~M[0]]]
  print(table,fisher_exact(table).pvalue,score(M,s,np.ones(L)))
