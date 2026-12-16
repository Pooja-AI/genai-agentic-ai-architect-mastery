from pathlib import Path
import runpy
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name("multi-head-attention-from-scratch.py"))).items() if not k.startswith("__")})
a=masked_softmax(np.array([[1.,2.,3.],[1.,2.,3.]]),[[True,True,False],[False,False,False]])
assert np.isfinite(a).all() and np.all(a[1]==0) and np.isclose(a[0].sum(),1)
print(a)
