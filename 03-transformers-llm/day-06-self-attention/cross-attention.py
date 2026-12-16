import numpy as np
X=np.array([[1.,0,1],[0,1,1],[1,1,0]])
W_Q=np.array([[1.,0],[0,1],[1,1]])
W_K=np.array([[1.,1],[1,0],[0,1]])
W_V=np.array([[1.,0],[0,2],[1,1]])
Q,K,V=X@W_Q,X@W_K,X@W_V
def attention(q,k,v,causal=False):
    s=q@np.swapaxes(k,-1,-2)/np.sqrt(k.shape[-1])
    if causal:
        assert q.shape[-2]==k.shape[-2]
        s=np.where(np.triu(np.ones(s.shape[-2:],dtype=bool),1),-np.inf,s)
    e=np.exp(s-s.max(axis=-1,keepdims=True))
    a=e/e.sum(axis=-1,keepdims=True)
    return a@v,a
z,a=attention(Q,K,V)
print('Q, K, V:',Q,K,V,sep='\n')
print('Scores:',Q@K.T,'Weights:',a,'Output:',z,sep='\n')
assert np.allclose(a.sum(-1),1)
assert not np.allclose(Q@K.T,K@Q.T)

# Two decoder queries attend to three encoder keys.
z_cross,a_cross=attention(Q[:2],K,V)
assert a_cross.shape==(2,3)
print(z_cross,a_cross)
