"""Offline ANN lab: exact squared L2, IVF-flat, simplified HNSW-style graph, PQ.
Synthetic data; not a production implementation; no remote models or database.
"""
import heapq, math, time, json
from dataclasses import dataclass
from pathlib import Path
import numpy as np
from sklearn.cluster import KMeans
from threadpoolctl import threadpool_limits

def checked_matrix(x):
    a=np.asarray(x,dtype=np.float32)
    if a.ndim!=2 or not a.shape[0] or not a.shape[1] or not np.isfinite(a).all():raise ValueError("finite [N,d] required")
    return a

def checked_query(x,d):
    a=np.asarray(x,dtype=np.float32)
    if a.shape!=(d,) or not np.isfinite(a).all():raise ValueError("query shape/value")
    return a

def dist2(q,D):
    v=D-q
    return np.einsum("ij,ij->i",v,v)

def topk(ids,dist,k):
    if k<0:raise ValueError("negative k")
    ids=np.asarray(ids,dtype=np.int64);dist=np.asarray(dist)
    order=np.lexsort((ids,dist))[:k]
    return ids[order],dist[order]

def exact(D,q,k=10,eligible=None):
    D=checked_matrix(D);q=checked_query(q,D.shape[1])
    ids=np.arange(len(D)) if eligible is None else np.flatnonzero(np.asarray(eligible,dtype=bool))
    if eligible is not None and np.shape(eligible)!=(len(D),):raise ValueError("mask shape")
    return topk(ids,dist2(q,D[ids]),k)

def recall_at_k(approx,truth):
    return len(set(approx)&set(truth))/len(truth) if len(truth) else None

def fixture(n=1200,d=32,nq=32,seed=42):
    rng=np.random.default_rng(seed)
    centers=rng.normal(0,2,(24,d))
    D=centers[rng.integers(0,len(centers),n)]+rng.normal(0,1.4,(n,d))
    Q=centers[rng.integers(0,len(centers),nq)]+rng.normal(0,1.6,(nq,d))
    return D.astype(np.float32),Q.astype(np.float32)

class IVFFlat:
    """Train coarse k-means, assign rows to inverted lists, scan selected lists exactly."""
    def __init__(self,D,nlist=32,seed=7):
        self.D=checked_matrix(D)
        if not 1<=nlist<=len(self.D):raise ValueError("bad nlist")
        with threadpool_limits(limits=1):
            km=KMeans(n_clusters=nlist,random_state=seed,n_init=3,max_iter=80).fit(self.D)
        self.centroids=km.cluster_centers_
        self.lists=[np.flatnonzero(km.labels_==i) for i in range(nlist)]
    def search(self,q,k=10,nprobe=4,eligible=None):
        q=checked_query(q,self.D.shape[1])
        if not 1<=nprobe<=len(self.lists):raise ValueError("bad nprobe")
        cells,_=topk(np.arange(len(self.lists)),dist2(q,self.centroids),nprobe)
        ids=np.concatenate([self.lists[i] for i in cells])
        if eligible is not None:
            if np.shape(eligible)!=(len(self.D),):raise ValueError("mask shape")
            ids=ids[np.asarray(eligible,dtype=bool)[ids]]
        hits,ds=topk(ids,dist2(q,self.D[ids]),k)
        return hits,ds,len(ids) # document distance comparisons, excluding centroid scores

class TeachingHNSW:
    """Simplified incremental HNSW-style graph, squared L2.
    Random levels, greedy descent, bounded best-first search, reciprocal link proposals,
    nearest-only pruning (not original diversity heuristic); graph may be directed after pruning.
    No deletions, concurrency, persistence or authorization. Do not use for production.
    """
    def __init__(self,D,M=8,ef_construction=48,seed=11):
        self.D=checked_matrix(D)
        if M<2 or ef_construction<M:raise ValueError("M>=2 and ef_construction>=M")
        self.M=M;self.ef_construction=ef_construction;self.rng=np.random.default_rng(seed)
        self.layers=[];self.levels=[];self.entry=None;self.max_level=-1
        for i in range(len(self.D)):self.add(i)
    def _d(self,q,i):
        delta=q-self.D[i]
        return float(delta@delta)
    def _layer_search(self,q,entries,ef,level):
        layer=self.layers[level];visited=set(entries);evaluations=0
        frontier=[];best=[]
        for i in entries:
            d=self._d(q,i);evaluations+=1;heapq.heappush(frontier,(d,i));heapq.heappush(best,(-d,-i))
        while frontier:
            d,i=heapq.heappop(frontier)
            if len(best)>=ef and (d,i)>(-best[0][0],-best[0][1]):break
            for j in sorted(layer[i]):
                if j in visited:continue
                visited.add(j);dj=self._d(q,j);evaluations+=1
                if len(best)<ef or (dj,j)<(-best[0][0],-best[0][1]):
                    heapq.heappush(frontier,(dj,j));heapq.heappush(best,(-dj,-j))
                    if len(best)>ef:heapq.heappop(best)
        return sorted([(-d,-i) for d,i in best]),evaluations
    def add(self,i):
        if i!=len(self.levels):raise ValueError("sequential insertion only")
        level=min(12,int(-math.log(max(float(self.rng.random()),1e-15))/math.log(self.M)))
        self.levels.append(level)
        while len(self.layers)<=level:self.layers.append({})
        for l in range(level+1):self.layers[l][i]=set()
        if self.entry is None:self.entry=i;self.max_level=level;return
        q=self.D[i];ep=self.entry
        for l in range(self.max_level,level,-1):
            found,_=self._layer_search(q,[ep],1,l);ep=found[0][1]
        for l in range(min(level,self.max_level),-1,-1):
            found,_=self._layer_search(q,[ep],self.ef_construction,l)
            neighbors=[j for _,j in found[:self.M]]
            g=self.layers[l];g[i].update(neighbors)
            cap=2*self.M if l==0 else self.M
            for j in neighbors:
                g[j].add(i)
                if len(g[j])>cap:
                    g[j]=set(sorted(g[j],key=lambda x:(self._d(self.D[j],x),x))[:cap])
            ep=found[0][1]
        if level>self.max_level:self.entry=i;self.max_level=level
    def search(self,q,k=10,ef=32):
        q=checked_query(q,self.D.shape[1])
        if k<1 or ef<k:raise ValueError("require ef>=k>=1")
        ep=self.entry;evals=0
        for l in range(self.max_level,0,-1):
            found,n=self._layer_search(q,[ep],1,l);evals+=n;ep=found[0][1]
        found,n=self._layer_search(q,[ep],ef,0);evals+=n
        selected=found[:k]
        return np.array([i for _,i in selected]),np.array([d for d,_ in selected]),evals
    def edges(self):return sum(len(v) for layer in self.layers for v in layer.values())

class ProductQuantizer:
    """Independent subspace k-means, uint8 codes, asymmetric distance lookup.
    Global PQ flat scan; NOT production residual IVF-PQ. Exact rerank optional.
    """
    def __init__(self,D,m=8,bits=4,seed=17):
        D=checked_matrix(D)
        if m<1 or D.shape[1]%m or not 1<=bits<=8 or 2**bits>len(D):raise ValueError("invalid PQ shape/codebook")
        self.d=D.shape[1];self.m=m;self.bits=bits;self.sub=self.d//m;self.books=[]
        self.codes=np.empty((len(D),m),dtype=np.uint8)
        for j in range(m):
            part=D[:,j*self.sub:(j+1)*self.sub]
            with threadpool_limits(limits=1):
                km=KMeans(n_clusters=2**bits,random_state=seed+j,n_init=2,max_iter=60).fit(part)
            self.books.append(km.cluster_centers_);self.codes[:,j]=km.labels_
    def approx_distances(self,q,ids=None):
        q=checked_query(q,self.d)
        ids=np.arange(len(self.codes)) if ids is None else np.asarray(ids,dtype=int)
        out=np.zeros(len(ids),dtype=np.float32)
        for j,book in enumerate(self.books):
            table=dist2(q[j*self.sub:(j+1)*self.sub],book)
            out+=table[self.codes[ids,j]]
        return out
    def reconstruct(self):
        return np.concatenate([b[self.codes[:,j]] for j,b in enumerate(self.books)],axis=1)
    def search(self,q,k=10,rerank=0,raw=None):
        ids=np.arange(len(self.codes))
        if rerank and (raw is None or rerank<k):raise ValueError("raw vectors and rerank>=k required")
        found,ds=topk(ids,self.approx_distances(q),max(k,rerank))
        if rerank:
            raw=checked_matrix(raw)
            if raw.shape!=(len(self.codes),self.d):raise ValueError("raw mismatch")
            return topk(found,dist2(q,raw[found]),k)
        return found,ds

def benchmark(D,Q,k=10):
    gold=[exact(D,q,k)[0] for q in Q]
    t=time.perf_counter();ivf=IVFFlat(D,32);ivf_build=time.perf_counter()-t
    t=time.perf_counter();graph=TeachingHNSW(D,M=8,ef_construction=48);graph_build=time.perf_counter()-t
    t=time.perf_counter();pq=ProductQuantizer(D,m=8,bits=4);pq_build=time.perf_counter()-t
    results=[]
    def measure(name,param,run,unit):
        recalls=[];counts=[];ms=[]
        for q,g in zip(Q,gold):
            t=time.perf_counter();ids,work=run(q);ms.append((time.perf_counter()-t)*1000)
            recalls.append(recall_at_k(ids,g));counts.append(work)
        results.append(dict(method=name,parameter=param,recall_at_10=float(np.mean(recalls)),
                           avg_work=float(np.mean(counts)),work_unit=unit,p50_ms=float(np.median(ms)),p95_ms=float(np.percentile(ms,95))))
    measure("Exact","all",lambda q:(exact(D,q,k)[0],len(D)),"document distances")
    for p in (1,2,4,8,32):
        def run(q,p=p):
            ids,_,n=ivf.search(q,k,p);return ids,n
        measure("IVF-flat",p,run,"document distances (centroids excluded)")
    for ef in (10,20,40,80):
        def run(q,ef=ef):
            ids,_,n=graph.search(q,k,ef);return ids,n
        measure("Teaching HNSW",ef,run,"distance evaluations (all levels)")
    for rerank in (0,30,100):
        measure("PQ",rerank,lambda q,r=rerank:(pq.search(q,k,r,D)[0],len(D)),"compressed codes scanned (rerank extra)")
    meta={"N":len(D),"d":D.shape[1],"queries":len(Q),"k":k,"ivf_build_s":ivf_build,"graph_build_s":graph_build,
          "pq_build_s":pq_build,"graph_levels":[len(g) for g in graph.layers],"graph_links":graph.edges(),
          "pq_code_bytes_actual":pq.codes.nbytes,"pq_ideal_packed_bytes":math.ceil(pq.m*pq.bits/8)*len(D),
          "raw_float32_bytes":D.nbytes,"pq_codebook_bytes":sum(b.nbytes for b in pq.books)}
    return results,meta

if __name__=="__main__":
    D,Q=fixture()
    results,meta=benchmark(D,Q)
    print(json.dumps(meta,indent=2))
    for r in results:print(r["method"],r["parameter"],round(r["recall_at_10"],4),round(r["avg_work"],1))
    Path(__file__).with_name("benchmark-results.json").write_text(json.dumps({"metadata":meta,"rows":results},indent=2))
