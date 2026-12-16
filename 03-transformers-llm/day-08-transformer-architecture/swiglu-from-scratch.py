from examples import *
rng=np.random.default_rng(42); x=rng.normal(size=(2,3,4)); g,u=rng.normal(size=(2,4,8)); w=rng.normal(size=(8,4)); y=(silu(x@g)*(x@u))@w; print(y.shape); assert y.shape==x.shape
