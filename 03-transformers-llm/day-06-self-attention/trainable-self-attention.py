import torch
from torch import nn
class SelfAttention(nn.Module):
    def __init__(self,d,h):
        super().__init__()
        self.q,self.k,self.v=[nn.Linear(d,h,bias=False) for _ in range(3)]
        self.o=nn.Linear(h,d,bias=False)
    def forward(self,x):
        q,k,v=self.q(x),self.k(x),self.v(x)
        a=(q@k.transpose(-1,-2)/q.shape[-1]**.5).softmax(-1)
        return self.o(a@v),a
torch.manual_seed(42)
m=SelfAttention(8,4); x=torch.randn(2,5,8); target=torch.randn_like(x)
opt=torch.optim.Adam(m.parameters(),lr=.01)
for i in range(100):
    opt.zero_grad(); y,a=m(x); loss=(y-target).square().mean(); loss.backward(); opt.step()
    if i%20==0: print(i,loss.item())
assert sum(p.numel() for p in m.parameters())==128
for layer in (m.q,m.k,m.v):
    assert layer.weight.grad is not None
    print(layer.weight.grad.norm().item())
