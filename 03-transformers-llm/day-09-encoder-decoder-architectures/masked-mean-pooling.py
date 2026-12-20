import numpy as np
h=np.array([[.2,.4,.6],[.5,.3,.8],[.7,.2,.4],[0,0,0]])
m=np.array([1,1,1,0]); pooled=(h*m[:,None]).sum(0)/m.sum(); print(pooled); assert np.allclose(pooled,[.46666667,.3,.6])
