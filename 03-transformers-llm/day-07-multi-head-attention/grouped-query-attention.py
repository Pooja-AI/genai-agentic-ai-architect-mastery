from pathlib import Path
import runpy
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name("multi-head-attention-from-scratch.py"))).items() if not k.startswith("__")})
def grouped_query_attention(q,k,v):
    if q.shape[1]%k.shape[1]: raise ValueError('Invalid groups')
    g=q.shape[1]//k.shape[1]
    k,v=np.repeat(k,g,axis=1),np.repeat(v,g,axis=1)
    a=masked_softmax(q@k.swapaxes(-1,-2)/np.sqrt(q.shape[-1]))
    return a@v,a
q=rng.normal(size=(1,8,5,4)); k=rng.normal(size=(1,2,5,4)); v=rng.normal(size=k.shape)
y,a=grouped_query_attention(q,k,v)
assert y.shape==q.shape and np.allclose(a.sum(-1),1)
print(y.shape)
