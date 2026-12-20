import numpy as np
x=np.array([.2,.4,.6])+np.array([.1,.2,.3])+np.array([.05,.1,.15])
print(x)
assert np.allclose(x,[.35,.7,1.05])
