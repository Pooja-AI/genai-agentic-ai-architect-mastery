from model import *
m=MiniGPT().eval()
with torch.no_grad():
    a=m(torch.tensor([[10,20,30,40,50]])); b=m(torch.tensor([[10,20,30,99,88]])); torch.testing.assert_close(a[:,:3],b[:,:3],atol=1e-5,rtol=1e-5)
print("Causal isolation passed")
