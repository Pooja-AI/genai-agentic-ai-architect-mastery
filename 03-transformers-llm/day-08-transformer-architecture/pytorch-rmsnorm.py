from model import *
m=RMSNorm(8); print(m(torch.randn(2,5,8)).shape); assert sum(p.numel() for p in m.parameters())==8
