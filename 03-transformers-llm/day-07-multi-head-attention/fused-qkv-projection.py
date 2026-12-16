from pathlib import Path
import runpy
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name("multi-head-attention-from-scratch.py"))).items() if not k.startswith("__")})
fused=np.concatenate([mha.W_Q,mha.W_K,mha.W_V],axis=-1)
for actual,w in zip(np.split(X@fused,3,axis=-1),[mha.W_Q,mha.W_K,mha.W_V]): assert np.allclose(actual,X@w)
print(fused.shape)
