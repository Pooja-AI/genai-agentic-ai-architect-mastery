"""Load only checkpoints you created and trust."""
import torch
from model import MiniGPT
from examples import CharTokenizer
if __name__ == "__main__":
    ck=torch.load("mini-gpt.pt",map_location="cpu",weights_only=True)
    model=MiniGPT(**ck["config"])
    model.load_state_dict(ck["model"])
    tok=CharTokenizer("".join(ck["vocab"]))
    print(tok.decode(model.generate(torch.tensor([tok.encode("AI")]),80)[0].tolist()))
