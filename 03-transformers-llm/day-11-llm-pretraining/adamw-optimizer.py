import torch
w=torch.nn.Parameter(torch.tensor(3.))
opt=torch.optim.AdamW([w],lr=.1,weight_decay=.01)
for _ in range(5):
    opt.zero_grad(); loss=(2*w-10)**2
    loss.backward(); opt.step()
    print("weight",w.item(),"pre-update loss",loss.item())
