import numpy as np

def attention(q,k,v,allowed=None):
    scores=q @ np.swapaxes(k,-1,-2)/np.sqrt(q.shape[-1])
    if allowed is not None: scores=np.where(allowed,scores,-np.inf)
    maximum=scores.max(axis=-1,keepdims=True)
    if not np.isfinite(maximum).all(): raise ValueError("Fully masked row")
    weights=np.exp(scores-maximum); weights/=weights.sum(axis=-1,keepdims=True)
    return weights @ v,weights
q=np.array([[1.,2.]]); k=np.array([[1.,0.],[0.,1.],[1.,1.]]); v=10*k
out,a=attention(q,k,v); print(a,out); assert np.allclose(a.sum(-1),1); assert out.shape==(1,2)
