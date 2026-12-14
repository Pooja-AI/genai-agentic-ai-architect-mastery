import torch
from torch import nn

token=nn.Embedding(10000,768)
position=nn.Embedding(512,768)
ids=torch.tensor([[10,20,30,40]])
pos=torch.arange(ids.shape[1]).unsqueeze(0)
x=token(ids)+position(pos)
print(x.shape)
assert tuple(x.shape)==(1,4,768)
