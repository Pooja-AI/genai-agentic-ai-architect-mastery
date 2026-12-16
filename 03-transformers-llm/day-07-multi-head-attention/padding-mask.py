from pathlib import Path
import runpy
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name("multi-head-attention-from-scratch.py"))).items() if not k.startswith("__")})
valid=np.array([[1,1,1,0,0],[1,1,1,1,1]],bool)
padding=valid[:,None,None,:]
y,a=mha.forward(X,padding)
assert np.all(a[0,:,:,3:]==0)
print(padding.shape)
