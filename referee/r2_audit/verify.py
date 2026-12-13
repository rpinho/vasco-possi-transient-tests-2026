import hashlib,pathlib,json,re
from pathlib import Path
for f in ['data/SHA256SUMS_ALL.txt','data/raw/SHA256SUMS']:
 rows=Path(f).read_text().splitlines()
 for r in rows:
  h,path=r.split('  ',1);p=Path(path) if '_ALL' in f else Path('data/raw',path)
  if hashlib.sha256(p.read_bytes()).hexdigest()!=h:print('FAIL',p)
 print(f,len(rows))
for p in Path('results').glob('*.json'):
 d=json.load(p.open(),parse_constant=lambda x:1/0)
 if 'diag' in p.name:
  for k,v in d.items():print(k,v['O'],v['E_weighted'],v['E_unweighted'])
for p in [*Path('data/raw').glob('*.html'),*Path('data/raw/nuclear').glob('*.json')]:
 s=p.read_text(errors='ignore')
 for pat in [r'[\w.-]+@[\w.-]+\.\w+',r'/(?:Users|Volumes|tmp|home)/',r'\bUser:[A-Za-z0-9_-]+',r'\b(?:api_key|access_token|password)\b']:
  c=len(re.findall(pat,s,re.I))
  if c: print(p.name,pat,c)
import pandas as pd,numpy as np
p=pd.read_csv('results/h3_per_plate.csv')
print(p.sum(numeric_only=True),p.max_line.max(),(p.A4>0).sum(),p.nlargest(10,'A4').A4.sum())
q=json.load(open('results/h1_primary.json'))['per_plate']
phi=json.load(open('results/h1_controls.json'))['C1a_glint_image_shadow_prob']
B=sum(r['n']*(phi[r['reg']] or 0)*7/8 for r in q)
print('B',B,[1/(1+g*B/(1-g)/425) for g in [.1,.2,.33,.5]])
