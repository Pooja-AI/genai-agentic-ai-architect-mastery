import numpy as np

def attention(q,k,v,allowed=None):
    scores=q @ np.swapaxes(k,-1,-2)/np.sqrt(q.shape[-1])
    if allowed is not None: scores=np.where(allowed,scores,-np.inf)
    maximum=scores.max(axis=-1,keepdims=True)
    if not np.isfinite(maximum).all(): raise ValueError("Fully masked row")
    weights=np.exp(scores-maximum); weights/=weights.sum(axis=-1,keepdims=True)
    return weights @ v,weights
rng=np.random.default_rng(42); q=rng.normal(size=(2,12,32,64)); k=rng.normal(size=(2,12,128,64)); v=rng.normal(size=k.shape)
y,a=attention(q,k,v); print(y.shape,a.shape); assert a.shape==(2,12,32,128)
