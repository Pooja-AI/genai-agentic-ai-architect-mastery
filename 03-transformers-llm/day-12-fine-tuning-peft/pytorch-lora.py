"""Optional offline PyTorch LoRA linear-layer example; no model download."""
import torch
from torch import nn
class LoRALinear(nn.Module):
    def __init__(self, base, r=2, alpha=4):
        super().__init__()
        self.base=base
        self.base.requires_grad_(False)
        self.A=nn.Parameter(torch.randn(r,base.in_features)*.02)
        self.B=nn.Parameter(torch.zeros(base.out_features,r))
        self.scale=alpha/r
    def forward(self,x):
        return self.base(x)+self.scale*(x@self.A.T)@self.B.T
if __name__=="__main__":
    torch.manual_seed(42)
    model=LoRALinear(nn.Linear(8,6),r=2)
    initial=model.base.weight.detach().clone()
    X=torch.randn(128,8)
    Y=model.base(X).detach()+X@torch.randn(8,2)@torch.randn(2,6)
    opt=torch.optim.AdamW([model.A,model.B],lr=.03)
    for step in range(300):
        loss=(model(X)-Y).square().mean()
        opt.zero_grad(); loss.backward(); opt.step()
        if step in [0,299]: print(step,loss.item())
    assert torch.equal(initial,model.base.weight)
    assert model.base.weight.grad is None
