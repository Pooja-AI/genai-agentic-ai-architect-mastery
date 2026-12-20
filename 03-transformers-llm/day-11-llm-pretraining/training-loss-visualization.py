import torch
import matplotlib.pyplot as plt
if __name__ == "__main__":
    ck=torch.load("mini-gpt.pt",map_location="cpu",weights_only=True)
    plt.plot(range(1,len(ck["losses"])+1),ck["losses"])
    plt.xlabel("Optimizer step"); plt.ylabel("Training CE (nats)")
    plt.title("Toy MiniGPT training loss (not held-out evaluation)")
    plt.tight_layout(); plt.savefig("training-loss.png"); plt.show()
