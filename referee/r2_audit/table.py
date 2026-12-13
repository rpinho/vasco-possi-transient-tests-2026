import pandas as pd, numpy as np, ast,re,glob
for f,l in [('h1_variants_spatial','h1_spatial'),('h2_variants','h2_variants'),('h2_variants_within2','h2_within2')]:
 d=pd.read_csv('results/'+f+'.csv')
 a=pd.DataFrame([ast.literal_eval(re.sub(r'\b(nan|inf)\b','None',r[r.index('{'):])) for r in open('logs/'+l+'.log')])
 print(f,len(d),len(a))
 for c in a:
  if pd.api.types.is_string_dtype(d[c]): assert d[c][:len(a)].equals(a[c])
  else: assert np.allclose(d[c][:len(a)],a[c],equal_nan=True),c
 if f.startswith('h2'):
  print('block p',np.nanmin(d.p_block),d.p_block.count(),np.nanmax(abs(d.p_block*1001-(d.p_block*1001).round())))
 else:
  print('R2,R3 discrepancies',abs(d.O/d.E_unif-d.R2).max(),abs(d.O/d.E_ctrl-d.R3).max())
d=pd.read_csv('_referee_audit/sky.csv')
for p in [d.p1_deficit,d.p1_exact_deficit.fillna(d.p1_deficit),d.exact]:
 a=d[p<.05];b=a[a.alt_km==25000]
 print(len(a),len(b),b.R1.min(),b.R1.max(),b.clock.value_counts())
print('duplicates',d.duplicated(['cut','model','clock','r_km']).sum())
s=open('data/raw/sciRep.html').read()
s=re.sub(r'\s+',' ',re.sub('<[^>]*>',' ',s))
for m in re.finditer(r'\b(?:310|1\.45|124|0\.008)\b',s):
 if m.start()<50000:print(s[m.start()-50:m.end()+55])
