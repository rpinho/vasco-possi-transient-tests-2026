import numpy as np,pandas as pd,glob,json,re,sys
from scipy.stats import fisher_exact
for path in glob.glob('results/*.json'):
 d=json.load(open(path))
 if 'diag' in path:
  for k,r in d.items():
   print(k,r['O'],r['E_weighted'],r['E_unweighted'])
   assert sum(v['O'] for v in r['shadow_plates'])==r['O']
p=json.load(open('results/h1_primary.json'))['per_plate']
phi=json.load(open('results/h1_controls.json'))['C1a_glint_image_shadow_prob']
B=np.nansum([v['n']*phi[v['reg']]*7/8 for v in p])
for M in [416.43665,sum(v['null_mean'] for v in p)]:
 print('C1',B,M,[1/(1+g*B/(1-g)/M) for g in [.1,.2,.33,.5]])
h=pd.read_csv('results/h1_variants.csv')
print(h.tail(4).to_string(index=False))
a=h[h.p1_deficit<.05]
print(a[['alt_km','cut','clock','model','R1','p1_deficit']].to_string(index=False))
print(h[h.r_km==42164].R1.agg(['min','max','count']),h.query('R1>1 and p1_two<.1').to_string(index=False))
print(h.query('cut=="V26_quality" and r_km==42164')[['clock','model','O','null_mean','null_sd']])
b=pd.concat([pd.read_csv(f) for f in glob.glob('results/h2*csv')])
print(b[(b.p_shift<.05)|b.p_shift.isna()][['tests','cut','window','stat','RR','p_shift','n_plates_in_window']].to_string(index=False))
print(b.filter(regex='^p_').agg(['count','min']), (b.filter(regex='^p_')<.05).sum())
raw=open('data/raw/SurveyPlateList.utf8.txt').read()
lst=re.findall(r'POSSI-E\s+(XE\d+)\s+.*?(19\d\d-\d\d-\d\dT\d\d:\d\d)',raw)
print('log',raw.count('POSSI-E'),len(lst),sum(int(s[-2:])>=60 for _,s in lst))
log=dict(lst)
P=pd.read_csv('data/plates.csv')
print('mismatch',sum(log[k]!=v[:16] for k,v in zip(P.region,P.dss_date_obs)))
T=pd.read_csv('data/raw/vanish-bruehl26.txt')
U=pd.Series({k:v[:10] for k,v in lst if int(k[2:])<=643 and '1949-11-19'<=v[:10]<='1957-12-19'})
Y=T.name.value_counts().reindex(U.index,fill_value=0)
print(U[Y==0],set(range(1,644))-set(int(k[2:]) for k in U.index),U.nunique(),U.size,Y.sum())
A=pd.read_csv('data/nuclear_tests_1949_1957.csv')
D=pd.read_csv('data/raw/nuclear/_parsed_debug.csv')
assert D[A.columns].equals(A)
print(A.groupby('country').date_utc.agg(['size','nunique']),A.time_utc.isna().sum(),A[A.type=='underwater'].date_utc)
def num(v):return (pd.to_datetime(v)-pd.Timestamp('1949-11-19')).dt.days.to_numpy()
dt=num(U);ts=np.unique(num(A.date_utc));L=max(dt)+1
for z in [ts,ts[ts<L],ts[ts<2718]]:
 span=L if len(z)>125 else 2718
 days=np.arange(span);s=np.bincount(dt,weights=Y)[:span];n=np.bincount(dt)[:span]
 for lag in [[-1,0,1],[1]]:
  if span!=2718 and len(lag)==1:continue
  mask=np.isin(days,np.add.outer(z,lag))
  if span==2718:
   for y in [s>0,n>0]:
    table=np.array([[sum(y[g]),sum(~y[g])] for g in [mask,~mask]])
    print('calendar',table,np.mean(y[mask])/np.mean(y[~mask]),fisher_exact(table).pvalue)
  def rr(g):return (s[g].sum()/n[g].sum())/(s[~g].sum()/n[~g].sum())
  def ms(d):return np.isin(days,np.add.outer((z+d)%span,lag))
  offs=np.arange(-(span//2),span//2+1);offs=offs[np.abs(offs)>=30]
  print('obs',len(z),span,rr(mask),rr(ms(0)),n[mask].sum(),sum(n[mask]>0))
  for oo in [offs,np.unique(offs%span),np.round(np.r_[-49:0,1:50]*29.530589),np.round(np.r_[-7:0,1:8]*365.25)]:
   v=np.array([rr(ms(d)) for d in oo])
   print(len(oo),len(set(oo%span)),(1+sum(abs(np.log(v))>=abs(np.log(rr(ms(0))))-1e-12))/(1+len(v)))
sys.path.insert(0,'src')
import h3_align as h3
for x,y in [([0,20,25,50,90],[0]*5),([0,9.9,50,90],[0,2,0,0])]:
 print('toy',x,y,h3.lines_on_plate(np.array(x),np.array(y)))
