"""CPU-only integrated revision. Tiny random decoder, NOT a trained model."""
import numpy as np
from math import ceil, log, exp
GIB=2**30

def softmax(x,axis=-1):
    x=np.asarray(x,dtype=float)
    z=x-np.max(x,axis=axis,keepdims=True)
    e=np.exp(z)
    return e/e.sum(axis=axis,keepdims=True)

def cosine(a,b):
    a,b=np.asarray(a,float),np.asarray(b,float)
    denom=np.linalg.norm(a)*np.linalg.norm(b)
    if denom==0: raise ValueError("zero vector")
    return float(a@b/denom)

def cross_entropy(logits,labels):
    logits=np.asarray(logits,float); labels=np.asarray(labels,int)
    if logits.ndim!=2 or labels.shape!=(len(logits),) or len(logits)==0 or np.any(labels<0) or np.any(labels>=logits.shape[1]):
        raise ValueError("invalid labels/logits")
    m=logits.max(axis=-1,keepdims=True)
    shifted=logits-m
    return float(np.mean(np.log(np.exp(shifted).sum(-1))-shifted[np.arange(len(labels)),labels]))

def lora_params(din,dout,rank):
    if min(din,dout,rank)<=0 or rank>min(din,dout): raise ValueError("bad dimensions")
    return rank*(din+dout)

def dpo_loss(policy_chosen,policy_rejected,ref_chosen,ref_rejected,beta):
    margin=beta*((policy_chosen-policy_rejected)-(ref_chosen-ref_rejected))
    return float(np.logaddexp(0,-margin))

def top_p_probs(logits,temperature=1.,p=.9):
    if temperature<=0 or not 0<p<=1: raise ValueError("temperature>0; p in (0,1]")
    probs=softmax(np.asarray(logits)/temperature)
    order=np.argsort(-probs,kind="stable")
    n=min(len(probs),np.searchsorted(np.cumsum(probs[order]),p,side='left')+1)
    out=np.zeros_like(probs)
    out[order[:n]]=probs[order[:n]]
    return out/out.sum()

def int8_roundtrip(w):
    """Symmetric per-tensor teaching scheme, not real deployed quant kernel."""
    w=np.asarray(w,float)
    scale=float(np.max(np.abs(w))/127)
    if scale==0: scale=1.
    q=np.clip(np.rint(w/scale),-127,127).astype(np.int8)
    return q,scale,q.astype(float)*scale

def kv_bytes_per_token(layers,kv_heads,dh,byte_size):
    if min(layers,kv_heads,dh,byte_size)<=0: raise ValueError("positive dims")
    return 2*layers*kv_heads*dh*byte_size

def replica_plan(demand,measured_goodput,derate,zones,lost_zones):
    if min(demand,measured_goodput,derate,zones)<=0 or derate>1 or not 0<=lost_zones<zones: raise ValueError("invalid plan")
    good=measured_goodput*derate
    survivors=ceil(demand/good); per_zone=ceil(survivors/(zones-lost_zones))
    return dict(required_survivors=survivors,per_zone=per_zone,total=per_zone*zones,degraded_goodput=per_zone*(zones-lost_zones)*good)

def rmsnorm(x,eps=1e-5):
    return x/np.sqrt(np.mean(x*x,axis=-1,keepdims=True)+eps)

class TinyDecoder:
    """Random learned absolute positions, two pre-norm GQA blocks, ReLU FFN,
    tied token embedding/output. B=1 implicit. Inference demonstration only.
    K/V shapes per layer [Hkv, cached_positions, Dh].
    """
    def __init__(self,vocab=12,d=8,hq=4,hkv=2,layers=2,max_len=32,seed=42):
        if min(vocab,d,hq,hkv,layers,max_len)<1 or d%hq or hq%hkv:
            raise ValueError("incompatible dimensions")
        self.vocab,self.d,self.hq,self.hkv,self.dh,self.layers,self.max_len=vocab,d,hq,hkv,d//hq,layers,max_len
        rng=np.random.default_rng(seed)
        def w(a,b): return rng.normal(0,1/np.sqrt(a),(a,b))
        self.embedding=w(vocab,d)
        self.position=w(max_len,d)
        self.blocks=[(w(d,d),w(d,hkv*self.dh),w(d,hkv*self.dh),w(d,d),w(d,2*d),w(2*d,d)) for _ in range(layers)]

    def forward(self,ids,cache=None):
        ids=np.asarray(ids,dtype=int)
        if ids.ndim!=1 or not len(ids) or np.any(ids<0) or np.any(ids>=self.vocab):
            raise ValueError("valid nonempty one-dimensional token IDs required")
        if cache is not None and len(cache)!=self.layers: raise ValueError("cache layer count")
        past=0 if cache is None else cache[0][0].shape[1]
        t=len(ids)
        if past+t>self.max_len: raise ValueError("context overflow")
        x=self.embedding[ids]+self.position[np.arange(past,past+t)]
        updated=[]
        queries=np.arange(past,past+t)
        keys=np.arange(past+t)
        causal=keys[None,:]<=queries[:,None]
        for i,(wq,wk,wv,wo,w1,w2) in enumerate(self.blocks):
            n=rmsnorm(x)
            q=(n@wq).reshape(t,self.hq,self.dh).transpose(1,0,2)
            k=(n@wk).reshape(t,self.hkv,self.dh).transpose(1,0,2)
            v=(n@wv).reshape(t,self.hkv,self.dh).transpose(1,0,2)
            if cache is not None:
                oldk,oldv=cache[i]
                if oldk.shape!=(self.hkv,past,self.dh) or oldv.shape!=oldk.shape:
                    raise ValueError("inconsistent cache shapes")
                k=np.concatenate([oldk,k],axis=1); v=np.concatenate([oldv,v],axis=1)
            updated.append((k,v))
            # For simplicity repeat K/V groups in temporary tensors.
            # Production kernel can map grouped heads without duplication.
            kk=np.repeat(k,self.hq//self.hkv,axis=0)
            vv=np.repeat(v,self.hq//self.hkv,axis=0)
            score=q@kk.transpose(0,2,1)/np.sqrt(self.dh)
            score=np.where(causal[None,:,:],score,-np.inf)
            att=(softmax(score)@vv).transpose(1,0,2).reshape(t,self.d)
            x=x+att@wo
            x=x+np.maximum(rmsnorm(x)@w1,0)@w2
        return rmsnorm(x)@self.embedding.T,updated

    def greedy_generate(self,prompt,n_tokens,cached=True):
        if n_tokens<0 or len(prompt)+n_tokens>self.max_len: raise ValueError("bad generation budget")
        ids=list(prompt)
        if not n_tokens: return []
        logits,cache=self.forward(ids)
        new=[]
        for i in range(n_tokens):
            tok=int(np.argmax(logits[-1]))
            ids.append(tok); new.append(tok)
            if i+1<n_tokens:
                logits,cache=self.forward([tok],cache) if cached else self.forward(ids)
        return new

def demo():
    print("Cosine:",cosine([1,2],[2,1]))
    logits=np.array([[2.,1.,0.]])
    ce=cross_entropy(logits,[0])
    print("CE:",ce,"perplexity:",exp(ce))
    m=TinyDecoder()
    ids=[1,3,2,4,7]
    full,_=m.forward(ids)
    prefill,cache=m.forward(ids[:3])
    tail,cache=m.forward(ids[3:],cache)
    print("Prefill logits:",prefill.shape,"layer KV:",cache[0][0].shape)
    print("Cached vs full max abs diff:",float(np.max(np.abs(tail-full[3:]))))
    print("Greedy cached",m.greedy_generate([1,3,2],5,True))
    print("Greedy full",m.greedy_generate([1,3,2],5,False))
    print("LoRA params",lora_params(4096,4096,8))
    print("DPO loss",dpo_loss(-1,-4,-2,-3,.1))
    print("Top-p",top_p_probs([2.,1.,0.,-1.],1,.8))
    print("Quantization",int8_roundtrip([-1,.3,1]))
    print("GQA 4K cache GiB:",kv_bytes_per_token(32,8,128,2)*4096/GIB)
    print("9-replica capacity",replica_plan(12,2.5,.8,3,1))
if __name__=="__main__": demo()
