import numpy as np
E = np.array([[.2,.4,.6],[.5,.1,.8],[.7,.3,.2]])
P = np.array([[.1,.2,.3],[.2,.3,.4],[.3,.4,.5]])
print(E+P)
# Demonstrate permutation equivariance with position-free attention.
def attention(x):
    scores=x@x.T/np.sqrt(x.shape[-1])
    weights=np.exp(scores-scores.max(axis=-1,keepdims=True))
    return (weights/weights.sum(axis=-1,keepdims=True))@x
perm=[2,0,1]
assert np.allclose(attention(E[perm]),attention(E)[perm])
print('Permutation equivariance verified')

import numpy as np

def sinusoidal_positional_encoding(length, d_model):
    if length < 0 or d_model <= 0: raise ValueError('Invalid dimensions')
    angles=np.arange(length)[:,None]*10000.0**(-np.arange(0,d_model,2)/d_model)
    pe=np.zeros((length,d_model))
    pe[:,0::2]=np.sin(angles)
    pe[:,1::2]=np.cos(angles[:,:d_model//2])
    return pe

print(np.round(sinusoidal_positional_encoding(5,4),4))
assert np.allclose(sinusoidal_positional_encoding(1,4),[[0,1,0,1]])
assert sinusoidal_positional_encoding(5,5).shape==(5,5)

import numpy as np

def rotate_vector(vector, degrees):
    a=np.radians(degrees)
    return np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])@vector

def apply_rope(vector, position, base=10000):
    v=np.asarray(vector,dtype=float)
    d=v.size
    if v.ndim!=1 or d==0 or d%2: raise ValueError('Expected nonempty even-width vector')
    angles=position*float(base)**(-np.arange(0,d,2)/d)
    c,s=np.cos(angles),np.sin(angles)
    out=np.empty_like(v)
    out[0::2]=v[0::2]*c-v[1::2]*s
    out[1::2]=v[0::2]*s+v[1::2]*c
    return out

for a in [0,30,60,90,180]: print(a,np.round(rotate_vector([1,0],a),4))
for p in range(4): print(p,np.round(apply_rope([1,0,1,0],p),4))
v=np.array([1.,2.,3.,4.])
assert np.isclose(np.linalg.norm(v),np.linalg.norm(apply_rope(v,100)))
q=np.array([.5,.8,.3,.9]); k=np.array([.4,.2,.7,.6])
a=apply_rope(q,2)@apply_rope(k,5)
b=apply_rope(q,10)@apply_rope(k,13)
print('Equal-offset scores:',a,b)
assert np.isclose(a,b)

import numpy as np

def create_alibi_bias(length,slope):
    p=np.arange(length)
    distance=p[:,None]-p[None,:]
    return np.where(distance>=0,-float(slope)*distance,-np.inf)

bias=create_alibi_bias(5,.5)
print(bias)
assert bias[4,0]==-2 and np.isneginf(bias[0,1])

original,target=4096,32768
scale=target/original
for p in [0,8,80,800,8000,32000]: print(p,'->',p/scale)
for length in [1024,4096,8192,32768,128000]: print(length,length**2)
assert (target/original)**2==64
