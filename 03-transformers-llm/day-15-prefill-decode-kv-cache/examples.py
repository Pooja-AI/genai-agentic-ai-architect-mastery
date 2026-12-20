"""Offline NumPy demos. Tiny synthetic model/cache and illustrative memory math."""
import math
import numpy as np

def softmax(z,axis=-1):
    z=np.asarray(z,dtype=float)
    a=z-np.max(z,axis=axis,keepdims=True)
    e=np.exp(a)
    return e/e.sum(axis=axis,keepdims=True)

def attention(q,k,v,offset=0):
    """Lengths: query chunk q, combined k/v. offset=prior cached token count."""
    scores=q@k.T/np.sqrt(q.shape[-1])
    query_pos=offset+np.arange(len(q))
    key_pos=np.arange(len(k))
    scores=np.where(key_pos[None,:]<=query_pos[:,None],scores,-np.inf)
    p=softmax(scores)
    return p@v,p

def attention_example():
    k=np.array([[1.,0.],[0.,1.],[1.,1.]])
    v=np.array([[1.,2.],[3.,4.],[5.,6.]])
    q=np.array([[1.,1.]])
    out,p=attention(q,k,v,offset=2)
    return p[0],out[0]

class TinyCausalLM:
    """2 layers, tiny single-head causal attention, positional embeddings.
    Includes residuals and FFN, no normalization for simplicity; not a pretrained LLM.
    Weights fixed; forward accepts any chunk and a matching per-layer cache.
    """
    def __init__(self,seed=42,vocab=16,width=8,layers=2,max_context=64):
        rng=np.random.default_rng(seed)
        self.emb=rng.normal(0,.2,(vocab,width))
        self.pos=rng.normal(0,.1,(max_context,width))
        self.layers=[]
        for _ in range(layers):
            self.layers.append([rng.normal(0,.2,(width,width)) for _ in range(6)])
        self.head=rng.normal(0,.2,(width,vocab))
    def forward(self,ids,cache=None):
        ids=np.asarray(ids,dtype=int)
        if ids.ndim!=1 or not len(ids):raise ValueError("nonempty rank-1 sequence required")
        if cache is None:offset=0;cache=[None]*len(self.layers)
        else:
            if len(cache)!=len(self.layers) or any(x is None for x in cache):
                raise ValueError("cache layer mismatch")
            offset=len(cache[0][0])
            if any(len(k)!=offset or len(v)!=offset for k,v in cache):
                raise ValueError("inconsistent cache lengths")
        if offset+len(ids)>len(self.pos):raise ValueError("context limit")
        h=self.emb[ids]+self.pos[offset:offset+len(ids)]
        new_cache=[]
        for (wq,wk,wv,wo,w1,w2),past in zip(self.layers,cache):
            q=h@wq;k=h@wk;v=h@wv
            if past is not None:
                k=np.concatenate([past[0],k]);v=np.concatenate([past[1],v])
            out,_=attention(q,k,v,offset)
            h=h+out@wo
            h=h+np.tanh(h@w1)@w2
            new_cache.append((k,v))
        return h@self.head,new_cache

def cache_equivalence():
    model=TinyCausalLM()
    prompt=[1,2,3,4]
    prefill,cache=model.forward(prompt)
    token=int(np.argmax(prefill[-1]))
    first,cache=model.forward([token],cache)
    full,_=model.forward(prompt+[token])
    assert np.allclose(first[-1],full[-1],atol=1e-12)
    second=int(np.argmax(first[-1]))
    chunked,cache=model.forward([second,5],cache)
    full2,_=model.forward(prompt+[token,second,5])
    assert np.allclose(chunked,full2[-2:],atol=1e-12)
    return {"first_token":token,"last_cache_lengths":[len(k) for k,v in cache],
            "max_abs_error":float(np.max(np.abs(chunked-full2[-2:])))}

def work_counts(P,G):
    if not isinstance(P,int) or not isinstance(G,int) or P<1 or G<1:raise ValueError("positive integer lengths")
    lengths=range(P,P+G)
    return {"cached_positions":P+G-1,"naive_positions":sum(lengths),
            "cached_pairs":P*(P+1)//2+sum(range(P+1,P+G)),
            "naive_pairs":sum(t*(t+1)//2 for t in lengths)}

def kv_bytes(layers,kv_heads,head_dim,bytes_per_element,tokens):
    if min(layers,kv_heads,head_dim,bytes_per_element)<=0 or tokens<0:raise ValueError("invalid dimensions")
    return 2*layers*kv_heads*head_dim*bytes_per_element*tokens

def size_examples():
    for heads in [32,8,1]:
        per=kv_bytes(32,heads,128,2,1)
        req=kv_bytes(32,heads,128,2,4096)
        print("KV heads",heads, "KiB/token",per/1024,"GiB/4096",req/2**30,
              "raw requests with 4GiB",(4*2**30)//req)

class ToyPagedKV:
    """Pedagogical CPU block allocator, no GPU kernel, no block sharing."""
    def __init__(self,block_size=4,blocks=8,width=2):
        self.n=block_size;self.width=width
        self.K=np.zeros((blocks,block_size,width));self.V=np.zeros_like(self.K)
        self.free=list(range(blocks)); self.tables={};self.lengths={}
    def append(self,seq,k,v):
        k=np.asarray(k);v=np.asarray(v)
        if k.shape!=(self.width,) or v.shape!=(self.width,):raise ValueError("shape mismatch")
        length=self.lengths.get(seq,0)
        logical,offset=divmod(length,self.n)
        if offset==0:
            if not self.free:raise MemoryError("KV pool exhausted")
            self.tables.setdefault(seq,[]).append(self.free.pop(0))
        physical=self.tables[seq][logical]
        self.K[physical,offset]=k;self.V[physical,offset]=v
        self.lengths[seq]=length+1
        return physical,offset
    def read(self,seq):
        ids=self.tables[seq];length=self.lengths[seq]
        return self.K[ids].reshape(-1,self.width)[:length].copy(),self.V[ids].reshape(-1,self.width)[:length].copy()
    def release(self,seq):
        ids=self.tables.pop(seq)
        self.lengths.pop(seq)
        for i in ids:
            self.K[i].fill(0); self.V[i].fill(0)
        self.free.extend(ids);self.free.sort()

def paged_demo():
    pool=ToyPagedKV()
    # Interleave requests so A gets noncontiguous physical blocks.
    for t in range(4):pool.append("A",[t,t+1],[t+2,t+3])
    for t in range(4):pool.append("B",[10+t,11+t],[12+t,13+t])
    for t in range(4,6):pool.append("A",[t,t+1],[t+2,t+3])
    K,V=pool.read("A");assert np.array_equal(K,np.array([[t,t+1] for t in range(6)]))
    table=list(pool.tables["A"])
    pool.release("B")
    reused,_=pool.append("C",[99,100],[101,102])
    assert reused==1
    return table,K,reused

def run():
    p,out=attention_example();print("Decode weights",p.round(6),"output",out.round(6))
    print("Cache equivalence",cache_equivalence())
    print("Logical work P=4,G=4",work_counts(4,4))
    size_examples()
    print("Variable request KV GiB",kv_bytes(32,8,128,2,sum([4096,2048,1024]))/2**30)
    table,K,reused=paged_demo();print("Paged table A",table,"ordered K",K.tolist(),"reused block",reused)
    print("37 tokens / 16 per block:",math.ceil(37/16),"blocks, slack",48-37)
if __name__=="__main__":run()
