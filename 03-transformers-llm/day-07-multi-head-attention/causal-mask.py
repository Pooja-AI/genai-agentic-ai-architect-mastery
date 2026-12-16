from pathlib import Path
import runpy
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name("multi-head-attention-from-scratch.py"))).items() if not k.startswith("__")})
causal=np.tril(np.ones((5,5),bool))[None,None,:,:]
y,a=mha.forward(X,causal)
assert np.all(np.triu(a,1)==0)
print(causal.astype(int))
