import torch
from torch import nn
import torch.nn.functional as F
class RMSNorm(nn.Module):
    def __init__(self,d,eps=1e-6):
        super().__init__(); self.weight=nn.Parameter(torch.ones(d)); self.eps=eps
    def forward(self,x):
        z=x.float(); return (z*torch.rsqrt(z.square().mean(-1,keepdim=True)+self.eps)).to(x.dtype)*self.weight.to(x.dtype)
class SwiGLU(nn.Module):
    def __init__(self,d,f):
        super().__init__(); self.gate=nn.Linear(d,f,bias=False); self.up=nn.Linear(d,f,bias=False); self.down=nn.Linear(f,d,bias=False)
    def forward(self,x): return self.down(F.silu(self.gate(x))*self.up(x))
class CausalSelfAttention(nn.Module):
    def __init__(self,d,h):
        super().__init__(); assert d%h==0; self.h=h; self.qkv=nn.Linear(d,3*d,bias=False); self.out=nn.Linear(d,d,bias=False)
    def forward(self,x):
        b,l,d=x.shape; q,k,v=[t.reshape(b,l,self.h,d//self.h).transpose(1,2) for t in self.qkv(x).chunk(3,-1)]; y=F.scaled_dot_product_attention(q,k,v,is_causal=True); return self.out(y.transpose(1,2).reshape(b,l,d))
class TransformerBlock(nn.Module):
    def __init__(self,d,h,f):
        super().__init__(); self.n1=RMSNorm(d); self.att=CausalSelfAttention(d,h); self.n2=RMSNorm(d); self.ff=SwiGLU(d,f)
    def forward(self,x):
        x=x+self.att(self.n1(x)); return x+self.ff(self.n2(x))
class MiniGPT(nn.Module):
    def __init__(self,v=1000,d=128,h=4,n=4,f=384,max_context=256):
        super().__init__(); self.max_context=max_context; self.emb=nn.Embedding(v,d); self.pos=nn.Embedding(max_context,d); self.blocks=nn.ModuleList([TransformerBlock(d,h,f) for _ in range(n)]); self.norm=RMSNorm(d); self.head=nn.Linear(d,v,bias=False); self.head.weight=self.emb.weight
    def forward(self,ids):
        l=ids.shape[1]; assert l<=self.max_context; x=self.emb(ids)+self.pos(torch.arange(l,device=ids.device))
        for block in self.blocks: x=block(x)
        return self.head(self.norm(x))
