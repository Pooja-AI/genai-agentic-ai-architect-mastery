from model import *
m=TransformerBlock(128,4,384); assert m(torch.randn(2,10,128)).shape==(2,10,128); assert sum(p.numel() for p in m.parameters())==213248
