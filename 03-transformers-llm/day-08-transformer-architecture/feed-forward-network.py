from examples import *
rng=np.random.default_rng(42); x=rng.normal(size=(2,3,4)); w1=rng.normal(size=(4,8)); w2=rng.normal(size=(8,4)); y=gelu(x@w1)@w2; print(y.shape); assert y.shape==x.shape
