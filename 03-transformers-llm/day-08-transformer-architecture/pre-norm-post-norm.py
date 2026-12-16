from examples import *
x=np.array([1.,2.,3.,4.]); print(x+gelu(layer_norm(x)),layer_norm(x+gelu(x)))
