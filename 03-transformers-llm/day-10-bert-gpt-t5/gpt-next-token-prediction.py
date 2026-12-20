import numpy as np
v=['AI','Python','cloud','data','music']; z=np.array([3.,2.,1.,.5,-1.])
p=np.exp(z-z.max()); p/=p.sum()
print(list(zip(v,p.round(4))))
assert np.isclose(p.sum(),1) and v[p.argmax()]=='AI'
