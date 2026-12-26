import numpy as np
from examples import moe_forward
r=np.random.default_rng(42); y,c,b=moe_forward(r.normal(size=(64,4)),r.normal(size=(4,8)),r.normal(size=(8,4,6)),r.normal(size=(8,6,4))); print(y.shape,c,b)
