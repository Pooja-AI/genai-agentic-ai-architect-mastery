import numpy as np

def attention(q,k,v,allowed=None):
    scores=q @ np.swapaxes(k,-1,-2)/np.sqrt(q.shape[-1])
    if allowed is not None: scores=np.where(allowed,scores,-np.inf)
    maximum=scores.max(axis=-1,keepdims=True)
    if not np.isfinite(maximum).all(): raise ValueError("Fully masked row")
    weights=np.exp(scores-maximum); weights/=weights.sum(axis=-1,keepdims=True)
    return weights @ v,weights
x=np.eye(4); allowed=np.tril(np.ones((4,4),bool))
y,a=attention(x,x,x,allowed); print(a); assert np.all(a[~allowed]==0)
