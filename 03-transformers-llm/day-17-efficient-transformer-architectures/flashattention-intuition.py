import numpy as np
from examples import dense_attention,online_attention
r=np.random.default_rng(42); q=r.normal(size=(11,4)); k=r.normal(size=(11,4)); v=r.normal(size=(11,3)); print(np.max(np.abs(dense_attention(q,k,v)-online_attention(q,k,v))))
