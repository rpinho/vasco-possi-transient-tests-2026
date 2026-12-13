exec(open('_referee_audit/spot.py').read().split('rng=np.random')[0].replace("['start']","['mid']"))
orig=H.n1_test
rows=[]
def test(*args):
 r=orig(*args)
 rows.append((r['p1_deficit']<.05,r['p1_deficit']<.05 and r['R1_hi']<1,r['p1_exact_deficit']<.05))
 if len(rows)==800:
  print(np.array(rows).reshape(4,200,3).sum(1))
  raise SystemExit
 return r
H.n1_test=test
H.controls(P,'_referee_audit/control.json')
