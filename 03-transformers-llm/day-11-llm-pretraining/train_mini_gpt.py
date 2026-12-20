"""Train a toy causal LM from random initialization; no downloads."""
from pathlib import Path
import torch
import torch.nn.functional as F
from model import MiniGPT
from examples import CharTokenizer, CORPUS

def train(steps=200, checkpoint="mini-gpt.pt"):
    torch.manual_seed(42)
    torch.set_num_threads(1)
    tok=CharTokenizer(CORPUS)
    data=torch.tensor(tok.encode((CORPUS+" ")*40),dtype=torch.long)
    cfg=dict(vocab_size=len(tok.vocab),context=32,width=64,heads=4,layers=2)
    model=MiniGPT(**cfg)
    opt=torch.optim.AdamW(model.parameters(),lr=3e-4)
    losses=[]
    for step in range(steps):
        starts=torch.randint(0,len(data)-cfg["context"],(8,))
        x=torch.stack([data[int(i):int(i)+cfg["context"]] for i in starts])
        y=torch.stack([data[int(i)+1:int(i)+cfg["context"]+1] for i in starts])
        logits=model(x)
        loss=F.cross_entropy(logits.reshape(-1,cfg["vocab_size"]),y.reshape(-1))
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),1.)
        opt.step()
        losses.append(loss.item())
        if step%40==0 or step==steps-1:
            print(f"step {step+1}: loss={loss.item():.4f}")
    torch.save({"config":cfg,"vocab":tok.vocab,"model":model.state_dict(),
                "optimizer":opt.state_dict(),"step":steps,"losses":losses,
                "rng_state":torch.get_rng_state()},checkpoint)
    print("Checkpoint:",Path(checkpoint).resolve())
    print(tok.decode(model.generate(torch.tensor([tok.encode("AI")]),80)[0].tolist()))
    return model,tok,losses

if __name__=="__main__":
    train()
