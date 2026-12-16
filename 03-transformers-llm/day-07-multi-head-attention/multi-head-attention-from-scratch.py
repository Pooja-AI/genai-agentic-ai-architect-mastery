import numpy as np

def masked_softmax(scores, allowed=True):
    masked = np.where(allowed, scores, -np.inf)
    maximum = np.max(masked, axis=-1, keepdims=True)
    ex = np.exp(masked - np.where(np.isfinite(maximum), maximum, 0))
    total = ex.sum(axis=-1, keepdims=True)
    return np.divide(ex, total, out=np.zeros_like(ex), where=total>0)

class MultiHeadAttention:
    def __init__(self, d_model, num_heads):
        if num_heads <= 0 or d_model % num_heads: raise ValueError('Invalid head count')
        self.h, self.d = num_heads, d_model//num_heads
        rng = np.random.default_rng(42)
        self.W_Q,self.W_K,self.W_V,self.W_O = [rng.normal(0,d_model**-.5,(d_model,d_model)) for _ in range(4)]
    def split(self,x):
        b,l,_=x.shape
        return x.reshape(b,l,self.h,self.d).transpose(0,2,1,3)
    def merge(self,x):
        b,h,l,d=x.shape
        return x.transpose(0,2,1,3).reshape(b,l,h*d)
    def forward(self,x,mask=True):
        q,k,v=[self.split(x@w) for w in (self.W_Q,self.W_K,self.W_V)]
        a=masked_softmax(q@k.swapaxes(-1,-2)/np.sqrt(self.d),mask)
        return self.merge(a@v)@self.W_O,a

rng=np.random.default_rng(10)
X=rng.normal(size=(2,5,8))
mha=MultiHeadAttention(8,2)
y,a=mha.forward(X)
assert y.shape==(2,5,8) and a.shape==(2,2,5,5)
assert np.allclose(a.sum(-1),1)
print('Output',y.shape,'weights',a.shape)
