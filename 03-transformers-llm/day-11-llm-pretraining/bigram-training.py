"""NumPy baseline: train a genuine next-token bigram model (not a transformer)."""
from examples import CORPUS, CharTokenizer, softmax, cross_entropy, ce_gradient
import numpy as np

def train_bigram(steps=200):
    rng=np.random.default_rng(42)
    tok=CharTokenizer(CORPUS)
    ids=np.array(tok.encode((CORPUS+" ")*20))
    x,y=ids[:-1],ids[1:]
    w=rng.normal(0,.02,(len(tok.vocab),len(tok.vocab)))
    losses=[]
    for step in range(steps):
        logits=w[x]
        losses.append(float(cross_entropy(logits,y)))
        g=np.zeros_like(w)
        np.add.at(g,x,ce_gradient(logits,y))
        w-=4*g
    assert losses[-1]<losses[0]
    print(f"Bigram training CE: {losses[0]:.4f} -> {losses[-1]:.4f}")
    current=tok.encode("A")[0]
    out=[current]
    for _ in range(60):
        current=int(rng.choice(len(tok.vocab),p=softmax(w[current])))
        out.append(current)
    print("Toy sample:",tok.decode(out))
    return losses

if __name__ == "__main__":
    train_bigram()
