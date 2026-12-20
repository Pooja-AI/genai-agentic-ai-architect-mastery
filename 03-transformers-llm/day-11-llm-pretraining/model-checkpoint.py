"""Verify a locally generated, trusted MiniGPT checkpoint."""
import torch
from model import MiniGPT
if __name__ == "__main__":
    ck=torch.load("mini-gpt.pt",map_location="cpu",weights_only=True)
    model=MiniGPT(**ck["config"])
    model.load_state_dict(ck["model"])
    optimizer=torch.optim.AdamW(model.parameters(),lr=3e-4)
    optimizer.load_state_dict(ck["optimizer"])
    torch.set_rng_state(ck["rng_state"])
    print("Restored at optimizer step",ck["step"],"with vocabulary",len(ck["vocab"]))
