from model import *
m=SwiGLU(8,24); print(m(torch.randn(2,5,8)).shape); assert sum(p.numel() for p in m.parameters())==576
