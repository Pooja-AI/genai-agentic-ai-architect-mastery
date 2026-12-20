"""Offline, CPU-only decoding demonstrations. No LLM or API download."""
import math
import numpy as np

TOKENS=["engineer","architect","developer","manager","student"]
PROBS=np.array([.40,.30,.15,.10,.05])
LOGITS=np.log(PROBS)

def softmax(logits,temperature=1.):
    z=np.asarray(logits,dtype=float)
    if z.ndim!=1 or not z.size or np.isnan(z).any() or np.isposinf(z).any() or not np.isfinite(z).any():
        raise ValueError("Expected nonempty logits with at least one finite value and no NaN/+inf")
    if not math.isfinite(temperature) or temperature<=0:
        raise ValueError("temperature must be finite and >0; use greedy for deterministic choice")
    # Center before scaling to avoid overflow.
    a=(z-np.max(z))/temperature
    exp=np.exp(a)
    return exp/exp.sum()

def normalize(p):
    p=np.asarray(p,dtype=float)
    if p.ndim!=1 or not p.size or not np.isfinite(p).all() or np.any(p<0) or p.sum()<=0:
        raise ValueError("invalid probabilities")
    return p/p.sum()

def top_k(p,k):
    p=normalize(p)
    if not isinstance(k,(int,np.integer)) or not 1<=k<=len(p):raise ValueError("k must be in [1,V]")
    indices=np.argsort(-p,kind="stable")[:k]
    result=np.zeros_like(p);result[indices]=p[indices]
    return normalize(result)

def top_p(p,threshold):
    p=normalize(p)
    if not math.isfinite(threshold) or not 0<threshold<=1:
        raise ValueError("threshold must be in (0,1]")
    if threshold==1:return p
    indices=np.argsort(-p,kind="stable")
    cumulative=np.cumsum(p[indices])
    # Include crossing token; tolerate floating-point equality.
    n=min(len(p),int(np.searchsorted(cumulative,threshold-1e-12,side="left"))+1)
    result=np.zeros_like(p);result[indices[:n]]=p[indices[:n]]
    return normalize(result)

def greedy(logits):
    return int(np.argmax(softmax(logits)))

def sample(p,rng):
    p=normalize(p)
    return int(rng.choice(len(p),p=p))

def distribution(logits,temperature=1.,k=None,p=None):
    probs=softmax(logits,temperature)
    if k is not None:probs=top_k(probs,k)
    if p is not None:probs=top_p(probs,p)
    return probs

def entropy(p):
    p=normalize(p);q=p[p>0]
    return float(-np.sum(q*np.log(q)))

def repetition_penalty(logits,used,penalty=1.2):
    values=np.asarray(logits,dtype=float).copy()
    if not math.isfinite(penalty) or penalty<=0:raise ValueError("penalty must be positive")
    for i in set(used):
        if not isinstance(i,(int,np.integer)) or not 0<=i<len(values):raise ValueError("invalid token ID")
        values[i]=values[i]/penalty if values[i]>0 else values[i]*penalty
    return values

def suppress(logits,forbidden):
    result=np.asarray(logits,dtype=float).copy()
    for i in set(forbidden):
        if not isinstance(i,(int,np.integer)) or not 0<=i<len(result):raise ValueError("invalid token ID")
        result[i]=-np.inf
    softmax(result) # reject all-masked distribution
    return result

def beam_search(next_probs,width=2,max_new_tokens=2,eos="EOS"):
    """Small pedagogical search: keep width best candidates incl. finished,
    rank by raw cumulative log probability; return at EOS/cap.
    This is not a production beam implementation.
    """
    if width<1 or max_new_tokens<1:raise ValueError("positive width/budget required")
    beams=[((),0.)]
    for _ in range(max_new_tokens):
        candidates=[]
        for seq,score in beams:
            if seq and seq[-1]==eos:
                candidates.append((seq,score));continue
            d=next_probs(seq)
            if not d or any(p<0 for p in d.values()) or not np.isclose(sum(d.values()),1):
                raise ValueError("invalid next-token distribution")
            candidates.extend((seq+(token,),score+math.log(p)) for token,p in d.items() if p>0)
        beams=sorted(candidates,key=lambda item:item[1],reverse=True)[:width]
        if all(seq and seq[-1]==eos for seq,_ in beams):break
    return beams

def counterexample(prefix):
    if not prefix:return {"A":.6,"B":.4}
    if prefix==("A",):return {"X":.5,"Y":.5}
    if prefix==("B",):return {"X":.99,"Y":.01}
    return {"EOS":1.}

def toy_next(prefix):
    """Small conditional language model, implemented as a transition table."""
    if not prefix:return {"I":.65,"We":.25,"EOS":.10}
    if prefix[-1] in ("I","We"):return {"build":.55,"design":.35,"EOS":.1}
    if prefix[-1] in ("build","design"):return {"agents":.5,"systems":.4,"EOS":.1}
    return {"EOS":1.}

def generate_toy(next_probs,max_tokens=8,seed=42,mode="sample",temperature=1.,k=None,p=None,eos="EOS"):
    if mode not in ("greedy","sample") or max_tokens<1:raise ValueError("invalid mode/budget")
    rng=np.random.default_rng(seed);seq=[]
    for _ in range(max_tokens):
        d=next_probs(tuple(seq));tokens=list(d);probs=normalize(list(d.values()))
        with np.errstate(divide="ignore"):
            z=np.log(probs)
        idx=greedy(z) if mode=="greedy" else sample(distribution(z,temperature,k,p),rng)
        seq.append(tokens[idx])
        if tokens[idx]==eos:return seq,"eos"
    return seq,"length"

def run():
    print("Base distribution:",softmax(LOGITS).round(6))
    print("Greedy:",TOKENS[greedy(LOGITS)])
    for t in [.5,1,2]:
        p=softmax(LOGITS,t); print("T=",t,"p=",p.round(6),"entropy=",round(entropy(p),5))
    print("Top-K=3:",top_k(PROBS,3).round(6))
    print("Top-P=.8:",top_p(PROBS,.8).round(6))
    print("Top-P=.7:",top_p(PROBS,.7).round(6))
    print("Combined K3/P.8:",distribution(LOGITS,k=3,p=.8).round(6))
    for p in [[.8,.1,.05,.03,.02],[.2]*5]:
        print("Nucleus count:",np.count_nonzero(top_p(p,.9)))
    rng=np.random.default_rng(42)
    draws=np.bincount(rng.choice(5,10000,p=PROBS),minlength=5)/10000
    print("Empirical frequencies:",draws)
    one=beam_search(counterexample,width=1)[0];two=beam_search(counterexample,width=2)[0]
    print("Greedy path:",one[0],math.exp(one[1]),"Beam:",two[0],math.exp(two[1]))
    assert math.exp(two[1])>math.exp(one[1])
    print("Repetition penalty:",repetition_penalty([2,-2,.5],[0,1]))
    print("Hard mask:",softmax(suppress(LOGITS,[0,2])))
    print("Toy greedy:",generate_toy(toy_next,mode="greedy"))
    for seed in [1,2,3]:
        print("Toy sample:",generate_toy(toy_next,seed=seed,p=.95))
    assert np.allclose(top_k(PROBS,3),top_p(PROBS,.8))
    assert np.count_nonzero(top_p(PROBS,.7))==2
    assert entropy(softmax(LOGITS,.5))<entropy(PROBS)<entropy(softmax(LOGITS,2))
if __name__=="__main__":run()
