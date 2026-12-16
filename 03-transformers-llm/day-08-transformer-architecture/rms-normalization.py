from examples import *
x=np.array([1.,2.,3.,4.]); y=rms_norm(x); print(y); assert abs(np.mean(y*y)-1)<1e-5
