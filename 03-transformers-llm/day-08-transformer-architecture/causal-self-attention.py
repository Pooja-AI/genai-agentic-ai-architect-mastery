from model import *
m=CausalSelfAttention(128,4); assert m(torch.randn(2,10,128)).shape==(2,10,128)
