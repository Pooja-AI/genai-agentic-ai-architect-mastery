import torch
from torch import nn
m=nn.MultiheadAttention(8,2,batch_first=True,dropout=0)
x=torch.randn(2,5,8)
y,a=m(x,x,x,need_weights=True,average_attn_weights=False)
assert y.shape==(2,5,8) and a.shape==(2,2,5,5)
print(y.shape,a.shape)
