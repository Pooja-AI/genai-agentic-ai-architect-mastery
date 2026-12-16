from model import *
torch.manual_seed(42); torch.set_num_threads(1); m=MiniGPT(v=64,d=32,h=4,n=2,f=96); opt=torch.optim.AdamW(m.parameters(),lr=.003); t=torch.randint(0,64,(4,17))
for step in range(20):
    opt.zero_grad(); loss=F.cross_entropy(m(t[:,:-1]).reshape(-1,64),t[:,1:].reshape(-1)); loss.backward(); opt.step()
    if step%5==0: print(step,loss.item())
