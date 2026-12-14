import numpy as np
E=np.array([[.9,.8,.1],[.8,.9,.1],[.1,.2,.9],[.2,.9,.5],[.2,.8,.6]])
ids=np.array([[0,1,3],[2,4,0]])
print(E[ids], E[ids].shape)
assert np.allclose(np.eye(5)[ids] @ E,E[ids])
def cosine(a,b):
    den=np.linalg.norm(a)*np.linalg.norm(b)
    if den==0: raise ValueError('zero vector')
    return float(a@b/den)
for b in E[1:3]:
    print('cosine, dot, distance:',cosine(E[0],b),E[0]@b,np.linalg.norm(E[0]-b))
u=E/np.linalg.norm(E,axis=1,keepdims=True)
assert np.allclose(np.sum((u[0]-u[1])**2),2-2*u[0]@u[1])
mask=np.array([1,1,0]); print('masked mean:',(E[:3]*mask[:,None]).sum(0)/mask.sum())
for d in [384,768,1024,1536,3072]: print(d,1_000_000*d*4/1e9,'GB')
