from pathlib import Path
import runpy
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name("multi-head-attention-from-scratch.py"))).items() if not k.startswith("__")})
valid=np.array([[1,1,1,0,0],[1,1,1,1,1]],bool)
mask=valid[:,None,None,:]&np.tril(np.ones((5,5),bool))[None,None,:,:]
y,a=mha.forward(X,mask)
assert np.all(np.triu(a,1)==0) and np.all(a[0,:,:,3:]==0)
print(mask.shape)
