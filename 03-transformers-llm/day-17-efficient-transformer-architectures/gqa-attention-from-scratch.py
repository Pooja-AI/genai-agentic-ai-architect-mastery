import numpy as np
from examples import grouped_attention
r=np.random.default_rng(42); q=r.normal(size=(4,5,3)); k=r.normal(size=(2,5,3)); v=r.normal(size=(2,5,3)); print(grouped_attention(q,k,v).shape)
