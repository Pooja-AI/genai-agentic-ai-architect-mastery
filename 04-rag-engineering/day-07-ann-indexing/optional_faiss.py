"""Optional production-library API demo; NOT executed in this environment.
Install faiss-cpu separately. Synthetic vectors, no service or credentials.
"""
import numpy as np
from examples import fixture,recall_at_k

def main():
    import faiss
    D,Q=fixture(n=4000,d=32,nq=32)
    D=np.ascontiguousarray(D);Q=np.ascontiguousarray(Q);d=D.shape[1];k=10
    exact=faiss.IndexFlatL2(d);exact.add(D);_,gold=exact.search(Q,k)
    h=faiss.IndexHNSWFlat(d,16);h.hnsw.efConstruction=100;h.add(D)
    for ef in (16,32,64,128):
        h.hnsw.efSearch=ef;_,ids=h.search(Q,k)
        print("HNSW efSearch",ef,np.mean([recall_at_k(a,g) for a,g in zip(ids,gold)]))
    ivf=faiss.IndexIVFFlat(faiss.IndexFlatL2(d),d,32,faiss.METRIC_L2)
    ivf.train(D);ivf.add(D)
    for p in (1,4,16,32):
        ivf.nprobe=p;_,ids=ivf.search(Q,k)
        print("IVF nprobe",p,np.mean([recall_at_k(a,g) for a,g in zip(ids,gold)]))
    pq=faiss.IndexIVFPQ(faiss.IndexFlatL2(d),d,32,8,4)
    pq.train(D);pq.add(D);pq.nprobe=8;_,ids=pq.search(Q,k)
    print("IVF-PQ recall",np.mean([recall_at_k(a,g) for a,g in zip(ids,gold)]))
if __name__=="__main__":main()
