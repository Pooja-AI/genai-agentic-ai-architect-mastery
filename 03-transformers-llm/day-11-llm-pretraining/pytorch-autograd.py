import torch
w=torch.tensor(3.,requires_grad=True)
loss=(2*w-10)**2
loss.backward()
print("loss",loss.item(),"gradient",w.grad.item())
