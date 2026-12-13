import sys,pathlib
sys.path.insert(0,'src')
import h2_nuclear as h
for name,f in [('primary',h.primary),('controls',h.controls),('controls_1000',lambda o:h.controls(o,1000,1000)),('power_curve',h.power_curve)]:
 fn='h2_'+name+'.json'
 out=pathlib.Path('_referee_audit',fn)
 f(out)
 print(fn,out.read_bytes()==pathlib.Path('results',fn).read_bytes(),flush=True)
