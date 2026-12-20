import numpy as np
from examples import lora_forward
W=np.array([[1.,2.],[3.,4.]]); A=np.array([[1.,2.]]); B=np.array([[.1],[.2]]); x=np.array([2.,1.]); print(lora_forward(W,A,B,x),(W+2*B@A)@x)
