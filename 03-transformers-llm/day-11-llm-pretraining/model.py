"""Small decoder-only GPT for educational CPU training. Optional PyTorch."""
import torch
from torch import nn
import torch.nn.functional as F

class MiniGPT(nn.Module):
    def __init__(self, vocab_size, context=32, width=64, heads=4, layers=2):
        super().__init__()
        self.context=context
        self.token=nn.Embedding(vocab_size,width)
        self.position=nn.Embedding(context,width)
        self.blocks=nn.TransformerEncoder(
            nn.TransformerEncoderLayer(width,heads,4*width,dropout=0.0,
                activation="gelu",batch_first=True,norm_first=True),
            num_layers=layers,enable_nested_tensor=False)
        self.norm=nn.LayerNorm(width)
        self.head=nn.Linear(width,vocab_size,bias=False)
        self.head.weight=self.token.weight
    def forward(self, ids):
        length=ids.shape[1]
        if length>self.context:
            raise ValueError("Input exceeds context")
        pos=torch.arange(length,device=ids.device)
        h=self.token(ids)+self.position(pos)
        mask=torch.triu(torch.ones(length,length,dtype=torch.bool,device=ids.device),diagonal=1)
        return self.head(self.norm(self.blocks(h,mask=mask)))
    @torch.no_grad()
    def generate(self,ids,new_tokens=80,temperature=.8):
        self.eval()
        if temperature <= 0:
            raise ValueError("temperature must be positive")
        for _ in range(new_tokens):
            logits=self(ids[:,-self.context:])[:,-1,:]/temperature
            ids=torch.cat([ids,torch.multinomial(F.softmax(logits,dim=-1),1)],dim=1)
        return ids
