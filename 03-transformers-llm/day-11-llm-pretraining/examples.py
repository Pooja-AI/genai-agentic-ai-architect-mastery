"""Offline demonstrations of pretraining fundamentals. Requires NumPy only."""
import math
import hashlib
import numpy as np

CORPUS = ("Artificial intelligence learns patterns. Machine learning learns from data. "
          "Transformers use attention mechanisms. Agentic AI systems can use tools.")

def deduplicate(docs):
    seen = set()
    result = []
    for doc in docs:
        normalized = " ".join(doc.lower().split())
        digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
        if digest not in seen:
            result.append(doc)
            seen.add(digest)
    return result

class CharTokenizer:
    def __init__(self, text):
        self.vocab = sorted(set(text))
        self.stoi = {c:i for i,c in enumerate(self.vocab)}
    def encode(self, text):
        return [self.stoi[c] for c in text]
    def decode(self, ids):
        return "".join(self.vocab[i] for i in ids)

def windows(ids, context, stride):
    if context < 1 or stride < 1:
        raise ValueError("context and stride must be positive")
    return [(ids[i:i+context], ids[i+1:i+context+1])
            for i in range(0, len(ids)-context, stride)]

def softmax(z):
    z = np.asarray(z, dtype=float)
    e = np.exp(z - z.max(axis=-1, keepdims=True))
    return e/e.sum(axis=-1, keepdims=True)

def cross_entropy(logits, labels):
    z = np.asarray(logits, dtype=float)
    y = np.asarray(labels, dtype=int)
    a = z - z.max(axis=-1, keepdims=True)
    log_probs = a - np.log(np.exp(a).sum(axis=-1, keepdims=True))
    return -np.take_along_axis(log_probs, y[..., None], axis=-1).mean()

def ce_gradient(logits, labels):
    p = softmax(logits)
    y = np.asarray(labels, dtype=int)
    flat = p.reshape(-1, p.shape[-1])
    flat[np.arange(len(flat)), y.reshape(-1)] -= 1
    return p / y.size

def scalar_descent():
    x, w, target = 2., 3., 10.
    loss = (w*x-target)**2
    grad = 2*(w*x-target)*x
    new_w = w - .1*grad
    return loss, grad, new_w, (new_w*x-target)**2

def backprop():
    # yhat = w2 * (w1*x); squared loss
    x, w1, w2, y = 2., 3., 2., 10.
    h = w1*x
    pred = w2*h
    d = 2*(pred-y)
    return {"loss":(pred-y)**2,"dw1":d*w2*x,"dw2":d*h}

def adam_step(w,g,m,v,t,lr=.001,b1=.9,b2=.999,eps=1e-8,decay=.01):
    m = b1*m+(1-b1)*g
    v = b2*v+(1-b2)*g*g
    mh, vh = m/(1-b1**t), v/(1-b2**t)
    return w*(1-lr*decay) - lr*mh/(np.sqrt(vh)+eps), m, v

def schedule(step,warmup=100,total=1000,peak=3e-4,floor=3e-5):
    if not 0 < warmup < total:
        raise ValueError("Require 0 < warmup < total")
    if step < warmup:
        return peak*max(0,step)/warmup
    t = min(1,(step-warmup)/(total-warmup))
    return floor+(peak-floor)*(1+math.cos(math.pi*t))/2

def clip(g,max_norm=1.):
    g = np.asarray(g,dtype=float)
    return g*min(1,max_norm/(np.linalg.norm(g)+1e-12))

def accumulation():
    # Sum token losses, then divide by the exact number of valid tokens.
    z = np.array([[2.,1.,0.],[1.,2.,0.],[0.,1.,2.]])
    y = np.array([0,1,2])
    full = ce_gradient(z,y)
    parts = [ce_gradient(z[:2],y[:2])*2/3, ce_gradient(z[2:],y[2:])*1/3]
    assert np.allclose(full,np.concatenate(parts))
    # For shared parameters, sum the microbatch parameter gradients.
    return full, np.concatenate(parts)

def sizing(params=8e9,tokens=1e12,gpus=128,peak=1e15,util=.4,rate=3.):
    flops=6*params*tokens
    hours=flops/(gpus*peak*util)/3600
    return {"FLOPs":flops,"wall_hours":hours,"wall_days":hours/24,
            "GPU_hours":hours*gpus,"illustrative_cost_USD":hours*gpus*rate,
            "AdamW_state_GB":16*params/1e9}

def run():
    print("Dedup:",deduplicate(["AI learns"," ai  learns ","New data"]))
    tok=CharTokenizer(CORPUS)
    print("Tokenizer roundtrip:",tok.decode(tok.encode("AI")))
    print("Shifted windows:",windows(list(range(10)),4,4))
    print("Batch tokens:",8*2048,"Global tokens:",2*8*16*4096)
    z=np.array([2.,1.,0.,-1.,.5])
    print("Softmax:",softmax(z).round(6))
    print("CE:",cross_entropy(z,0),"gradient:",ce_gradient(z,0).round(6))
    print("Mean NLL:",-np.log([.8,.5,.2]).mean())
    print("Gradient descent:",scalar_descent())
    print("Backprop:",backprop())
    print("AdamW:",adam_step(3.,-16.,0.,0.,1))
    print("LR:",[schedule(i) for i in (0,100,550,1000)])
    print("Clipping:",clip([3,4]))
    print("Accumulation matches:",np.allclose(*accumulation()))
    print("PPL at loss 2:",math.exp(2))
    print("Sizing:",sizing())

if __name__ == "__main__":
    run()
