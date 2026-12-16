from examples import *
x=np.array([1.,2.,3.,4.]); y=layer_norm(x); print(y); assert abs(y.mean())<1e-8 and abs(y.var()-1)<1e-4
