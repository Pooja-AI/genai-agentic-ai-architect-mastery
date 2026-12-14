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
