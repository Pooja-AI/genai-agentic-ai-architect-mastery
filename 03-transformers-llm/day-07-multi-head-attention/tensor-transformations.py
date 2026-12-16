from pathlib import Path
import runpy
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name("multi-head-attention-from-scratch.py"))).items() if not k.startswith("__")})
assert np.array_equal(mha.merge(mha.split(X)),X)
print(X.shape,mha.split(X).shape,mha.merge(mha.split(X)).shape)
