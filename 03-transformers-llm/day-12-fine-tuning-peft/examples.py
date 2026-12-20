"""CPU-only, offline Day 12 labs. Requires NumPy."""
import numpy as np

def lora_forward(W, A, B, x, alpha=2.):
    r=A.shape[0]
    return W@x+(alpha/r)*(B@(A@x))

def mask_labels(ids, supervised, ignore_index=-100):
    ids=np.asarray(ids,dtype=int); supervised=np.asarray(supervised,dtype=bool)
    if ids.shape!=supervised.shape:
        raise ValueError("mask shape mismatch")
    return np.where(supervised,ids,ignore_index)

def masked_nll(probabilities, mask):
    p=np.asarray(probabilities,dtype=float); m=np.asarray(mask,dtype=bool)
    if p.shape!=m.shape or not m.any() or np.any(p[m]<=0) or np.any(p[m]>1):
        raise ValueError("invalid probabilities or mask")
    return float(-np.log(p[m]).mean())

def parameter_count(din,dout,r):
    full=din*dout
    adapter=r*(din+dout)
    return full,adapter,100*adapter/full

def memory_sizing(n=8_000_000_000, adapter=4_194_304):
    return dict(bf16_base_GB=n*2/1e9, full_adamw_state_GB=n*16/1e9,
                int4_raw_base_GB=n*.5/1e9, adapter_state_MB=adapter*16/1e6)

def quantize_uniform_int4(w):
    """Uniform signed symmetric toy quantizer, NOT the QLoRA NF4 format."""
    scale=max(float(np.max(np.abs(w)))/7,1e-12)
    codes=np.clip(np.rint(w/scale),-7,7).astype(np.int8)
    return codes,scale,codes.astype(float)*scale

def train_lora(steps=400,lr=.07,seed=42):
    """Learn a synthetic rank-2 correction, keeping base W exactly frozen."""
    rng=np.random.default_rng(seed)
    din,dout,r=8,6,2
    W=rng.normal(size=(dout,din))
    W_initial=W.copy()
    delta=rng.normal(size=(dout,r))@rng.normal(size=(r,din))
    truth=W+delta
    X=rng.normal(size=(128,din)); Y=X@truth.T
    Xval=rng.normal(size=(64,din)); Yval=Xval@truth.T
    A=rng.normal(scale=.1,size=(r,din)); B=np.zeros((dout,r))
    alpha=2.; s=alpha/r
    losses=[]; val=[]
    for _ in range(steps):
        Z=X@A.T
        error=X@W.T+s*Z@B.T-Y
        losses.append(float(np.mean(error**2)))
        val.append(float(np.mean((Xval@(W+s*B@A).T-Yval)**2)))
        dY=2*error/error.size
        dB=s*dY.T@Z
        dA=s*(dY@B).T@X
        A-=lr*dA; B-=lr*dB
    merged=W+s*B@A
    assert np.array_equal(W,W_initial)
    assert np.allclose(X@merged.T,X@W.T+s*(X@A.T)@B.T)
    assert losses[-1]<losses[0]*.05
    return dict(train=losses,validation=val,W=W,A=A,B=B,merged=merged)

def run():
    W=np.array([[1.,2.],[3.,4.]])
    A=np.array([[1.,2.]])
    B=np.array([[.1],[.2]])
    x=np.array([2.,1.])
    print("LoRA output:",lora_forward(W,A,B,x))
    print("Merged output:",(W+2*B@A)@x)
    labels=mask_labels([11,12,13,21,22,99],[0,0,0,1,1,1])
    print("SFT labels:",labels,"shifted:",labels[1:])
    print("Masked loss:",masked_nll([.01,.02,.8,.5,.25],[0,0,1,1,1]))
    print("4096 square r=8 (full, adapter, %):",parameter_count(4096,4096,8))
    print("Memory estimates:",memory_sizing())
    q,scale,restored=quantize_uniform_int4(np.array([-1.,-.31,0.,.52,1.]))
    print("Toy int4 codes:",q,"scale:",scale,"dequantized:",restored)
    result=train_lora()
    print(f"Train MSE: {result['train'][0]:.6f} -> {result['train'][-1]:.6f}")
    print(f"Holdout MSE: {result['validation'][0]:.6f} -> {result['validation'][-1]:.6f}")
    print("Base weights unchanged and merge equivalence verified.")
if __name__=="__main__":
    run()
