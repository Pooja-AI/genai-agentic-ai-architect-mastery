"""Offline CPU labs: head sharing, exact tiled attention, toy MoE."""
import math
import numpy as np

def softmax(z,axis=-1):
    z=np.asarray(z,dtype=float)
    m=np.max(z,axis=axis,keepdims=True)
    if not np.isfinite(m).all():raise ValueError("at least one finite logit per row")
    e=np.exp(z-m)
    return e/e.sum(axis=axis,keepdims=True)

def head_geometry(d,hq,hkv):
    if min(d,hq,hkv)<1 or d%hq or hq%hkv:raise ValueError("divisible positive head geometry required")
    dh=d//hq
    return dh,hq//hkv,2*d*d+2*d*hkv*dh

def kv_bytes(layers,hkv,dh,tokens,element_bytes=2):
    return 2*layers*hkv*dh*tokens*element_bytes

def grouped_attention(q,k,v,causal=True):
    """Arrays [query or KV heads, sequence, width], single batch.
    Loop maps query to its KV head, no physical repeats.
    """
    hq,t,dh=q.shape;hkv,s,kdh=k.shape
    if hq%hkv or dh!=kdh or v.shape!=k.shape or (causal and t!=s):
        raise ValueError("invalid geometry; causal toy requires equal lengths")
    out=np.zeros_like(q,dtype=float)
    for h in range(hq):
        g=h//(hq//hkv)
        scores=q[h]@k[g].T/math.sqrt(dh)
        if causal:scores=np.where(np.tri(t,s,dtype=bool),scores,-np.inf)
        out[h]=softmax(scores)@v[g]
    return out

def dense_attention(q,k,v,causal=True):
    if causal and len(q)!=len(k):raise ValueError("causal toy requires equal lengths")
    scores=q@k.T/math.sqrt(q.shape[-1])
    if causal:scores=np.where(np.tri(len(q),len(k),dtype=bool),scores,-np.inf)
    return softmax(scores)@v

def online_attention(q,k,v,tile_q=3,tile_k=4,causal=True):
    """Blockwise online stable softmax. Exact mathematical attention, CPU toy.
    Handles fully masked tiles per row, not arbitrary external mask.
    """
    q,k,v=map(lambda a:np.asarray(a,dtype=float),(q,k,v))
    if q.ndim!=2 or k.ndim!=2 or v.ndim!=2 or q.shape[1]!=k.shape[1] or len(k)!=len(v):
        raise ValueError("invalid dimensions")
    if causal and len(q)!=len(k):raise ValueError("causal toy equal sequence lengths")
    if min(tile_q,tile_k,len(q),len(k))<1:raise ValueError("invalid tile/length")
    out=np.zeros((len(q),v.shape[1]));scale=math.sqrt(q.shape[1])
    for i in range(0,len(q),tile_q):
        qb=q[i:i+tile_q];n=len(qb)
        m=np.full(n,-np.inf);den=np.zeros(n);num=np.zeros((n,v.shape[1]))
        for j in range(0,len(k),tile_k):
            kb=k[j:j+tile_k];vb=v[j:j+tile_k]
            s=qb@kb.T/scale
            if causal:
                allowed=np.arange(j,j+len(kb))[None,:]<=np.arange(i,i+n)[:,None]
                s=np.where(allowed,s,-np.inf)
            tilemax=s.max(axis=1);valid=np.isfinite(tilemax)
            # skip rows without valid keys in this tile.
            if not valid.any():continue
            new_m=np.maximum(m[valid],tilemax[valid])
            old_scale=np.exp(m[valid]-new_m)
            w=np.exp(s[valid]-new_m[:,None])
            den[valid]=old_scale*den[valid]+w.sum(axis=1)
            num[valid]=old_scale[:,None]*num[valid]+w@vb
            m[valid]=new_m
        if np.any(den==0):raise ValueError("all-masked row")
        out[i:i+n]=num/den[:,None]
    return out

def online_row(scores,values,tile=2):
    s=np.array(scores,dtype=float);v=np.array(values,dtype=float)
    m=-np.inf;l=0.;u=0.;history=[]
    for i in range(0,len(s),tile):
        b=s[i:i+tile];w_v=v[i:i+tile]
        mp=max(m,b.max());a=math.exp(m-mp)
        weights=np.exp(b-mp)
        l=a*l+weights.sum();u=a*u+weights@w_v;m=mp
        history.append((float(m),float(l),float(u)))
    return float(u/l),history

def route(logits,k=2):
    logits=np.asarray(logits,dtype=float)
    if not 1<=k<=len(logits):raise ValueError("invalid k")
    ids=np.argsort(-logits,kind="stable")[:k]
    gates=softmax(logits[ids])
    return ids,gates

def moe_forward(X,router,W1,W2,k=2):
    """Toy dense router plus sparse execution of selected 2-layer ReLU experts."""
    X=np.asarray(X,dtype=float)
    logits=X@router
    output=np.zeros_like(X);counts=np.zeros(router.shape[1],dtype=int)
    for t,x in enumerate(X):
        ids,gates=route(logits[t],k)
        for e,g in zip(ids,gates):
            expert=np.maximum(x@W1[e],0)@W2[e]
            output[t]+=g*expert
            counts[e]+=1
    frac=counts/(len(X)*k)
    p=softmax(logits,axis=-1).mean(axis=0)
    balance=len(counts)*float(frac@p)
    return output,counts,balance

def moe_parameters(d,ff,experts,k):
    if not 1<=k<=experts:raise ValueError("k must be <= experts")
    per=3*d*ff
    return {"per_expert":per,"expert_bank":experts*per,"active_experts":k*per,"router":d*experts}

def run():
    for h in [32,8,1]:
        dh,group,p=head_geometry(4096,32,h)
        print("KV heads",h,"group",group,"projection params",p,"KV GiB",kv_bytes(32,h,dh,4096)/2**30)
    rng=np.random.default_rng(42)
    q=rng.normal(size=(4,5,3));k=rng.normal(size=(2,5,3));v=rng.normal(size=(2,5,3))
    grouped=grouped_attention(q,k,v)
    repeated=grouped_attention(q,np.repeat(k,2,axis=0),np.repeat(v,2,axis=0))
    assert np.allclose(grouped,repeated)
    print("GQA output",grouped.shape,"compact K",k.shape,"repeat error",np.max(np.abs(grouped-repeated)))
    q=rng.normal(size=(11,4));k=rng.normal(size=(11,4));v=rng.normal(size=(11,3))
    for causal in [False,True]:
        dense=dense_attention(q,k,v,causal)
        tiled=online_attention(q,k,v,3,4,causal)
        error=float(np.max(np.abs(dense-tiled)))
        assert np.allclose(dense,tiled,atol=1e-12)
        print("Tiled vs dense max error, causal",causal,error)
    print("Online row",online_row([0,1,2,3],[1,3,2,4]))
    ids,gates=route([2,1,.1,-1]);expert_values=np.array([[2,0],[0,4],[1,1],[-1,1]])
    print("Top experts",ids,"gates",gates,"combined",gates@expert_values[ids])
    X=rng.normal(size=(64,4));router=rng.normal(size=(4,8));w1=rng.normal(size=(8,4,6));w2=rng.normal(size=(8,6,4))
    y,counts,bal=moe_forward(X,router,w1,w2,2)
    capacity=math.ceil(1.25*len(X)*2/8)
    print("MoE shape",y.shape,"dispatch counts",counts,"balance statistic",bal,"capacity toy",capacity,"overflow assignments",np.maximum(counts-capacity,0).sum())
    assert counts.sum()==128
    print("Gated MoE parameter count",moe_parameters(4096,11008,8,2))
if __name__=="__main__":run()
