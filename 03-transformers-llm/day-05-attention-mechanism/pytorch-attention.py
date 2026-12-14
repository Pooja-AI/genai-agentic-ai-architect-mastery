import numpy as np

def softmax(x, axis=-1):
    x = np.asarray(x, dtype=float)
    maximum = np.max(x, axis=axis, keepdims=True)
    if not np.all(np.isfinite(maximum)):
        raise ValueError("Each row needs at least one finite score")
    e = np.exp(x - maximum)
    return e / e.sum(axis=axis, keepdims=True)

def attention(Q, K, V, scaled=True, mask=None):
    Q,K,V = map(lambda x: np.asarray(x,dtype=float), (Q,K,V))
    if Q.shape[-1] != K.shape[-1] or K.shape[-2] != V.shape[-2]:
        raise ValueError("Incompatible dimensions")
    scores = Q @ K.swapaxes(-1,-2)
    if scaled: scores = scores / np.sqrt(K.shape[-1])
    if mask is not None: scores = np.where(mask, scores, -np.inf)
    weights = softmax(scores)
    return weights @ V, weights
Q=np.array([[1.,2.],[2.,1.]])
K=np.array([[1.,0.],[0.,1.],[1.,1.]])
V=np.array([[10.,0.],[0.,10.],[10.,10.]])
output,weights=attention(Q,K,V,scaled=False)
print(weights,output)
assert np.allclose(output[0],[7.55271529,9.09969427])
assert np.allclose(softmax([1000,1001,1002]),softmax([1,2,3]))
import torch
import torch.nn.functional as F
q,k,v=[torch.tensor(x,dtype=torch.float64) for x in (Q,K,V)]
y=F.scaled_dot_product_attention(q,k,v,dropout_p=0.0)
assert np.allclose(y.numpy(),attention(Q,K,V)[0])
print(y)
