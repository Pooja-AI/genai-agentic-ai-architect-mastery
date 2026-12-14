import numpy as np

def create_alibi_bias(length,slope):
    p=np.arange(length)
    distance=p[:,None]-p[None,:]
    return np.where(distance>=0,-float(slope)*distance,-np.inf)

bias=create_alibi_bias(5,.5)
print(bias)
assert bias[4,0]==-2 and np.isneginf(bias[0,1])
