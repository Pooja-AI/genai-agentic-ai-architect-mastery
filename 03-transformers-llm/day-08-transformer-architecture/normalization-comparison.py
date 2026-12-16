from examples import *
x=np.array([1.,2.,3.,4.]); print(layer_norm(x),rms_norm(x)); print(layer_norm(x+10),rms_norm(x+10))
