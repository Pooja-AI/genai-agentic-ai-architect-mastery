import torch
from torch import nn
torch.manual_seed(42)
torch.set_num_threads(1)
D,V=32,100

def causal_mask(length,device):
    return torch.ones(length,length,dtype=torch.bool,device=device).triu(1)

class EncoderClassifier(nn.Module):
    def __init__(self):
        super().__init__(); self.emb=nn.Embedding(V,D); self.pos=nn.Embedding(128,D)
        self.enc=nn.TransformerEncoder(nn.TransformerEncoderLayer(D,4,64,0.,batch_first=True),2); self.head=nn.Linear(D,3)
    def forward(self,ids,valid):
        x=self.emb(ids)+self.pos(torch.arange(ids.size(1),device=ids.device)); h=self.enc(x,src_key_padding_mask=~valid)
        return self.head((h*valid.unsqueeze(-1)).sum(1)/valid.sum(1,keepdim=True).clamp_min(1))

class DecoderOnlyLM(nn.Module):
    def __init__(self):
        super().__init__(); self.emb=nn.Embedding(V,D); self.pos=nn.Embedding(128,D)
        self.blocks=nn.TransformerEncoder(nn.TransformerEncoderLayer(D,4,64,0.,batch_first=True,norm_first=True),2); self.head=nn.Linear(D,V); self.norm=nn.LayerNorm(D)
    def forward(self,ids):
        x=self.emb(ids)+self.pos(torch.arange(ids.size(1),device=ids.device)); return self.head(self.norm(self.blocks(x,mask=causal_mask(ids.size(1),ids.device))))

class Seq2SeqTransformer(nn.Module):
    def __init__(self):
        super().__init__(); self.emb=nn.Embedding(V,D); self.pos=nn.Embedding(128,D)
        self.net=nn.Transformer(D,4,2,2,64,0.,batch_first=True); self.head=nn.Linear(D,V)
    def embed(self,ids): return self.emb(ids)+self.pos(torch.arange(ids.size(1),device=ids.device))
    def forward(self,src,tgt): return self.head(self.net(self.embed(src),self.embed(tgt),tgt_mask=causal_mask(tgt.size(1),tgt.device)))
m=DecoderOnlyLM().eval(); a=torch.tensor([[10,20,30,40,50]]); b=torch.tensor([[10,20,30,99,88]])
with torch.no_grad(): assert torch.allclose(m(a)[:,:3],m(b)[:,:3],atol=1e-5,rtol=1e-5)
print('Causal isolation passed')
