from model import *
m=MiniGPT(); y=m(torch.randint(0,1000,(2,10))); print(y.shape); assert y.shape==(2,10,1000); assert sum(p.numel() for p in m.parameters())==1013888; print(y[:,-1].argmax(-1))
