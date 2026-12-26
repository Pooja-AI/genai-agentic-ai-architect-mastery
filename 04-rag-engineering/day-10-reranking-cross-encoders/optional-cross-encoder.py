"""Optional, NOT executed: real pretrained Transformer cross-encoder.
Install sentence-transformers and obtain an approved locally cached or approved
remote model. This will load model weights and may download unless local_only.
Synthetic Day09 documents only; no credentials or actual private data.
"""
import argparse
from day09_retrieval import Index,Scope
from examples import shortlist

def run(model_name,allow_download=False):
    from sentence_transformers import CrossEncoder
    ix=Index();scope=Scope()
    query="How do I validate Maven build changes?"
    candidate_ids=[i for i,s in shortlist(ix,query,scope,5,8)]
    if not set(candidate_ids)<=ix.eligible(scope):
        raise PermissionError("unscoped candidate")
    if not candidate_ids:return []
    model=CrossEncoder(model_name,local_files_only=not allow_download,max_length=512)
    texts=[ix.docs[i].text for i in candidate_ids]
    scores=model.predict([(query,t) for t in texts],batch_size=8,show_progress_bar=False)
    return sorted(zip(candidate_ids,map(float,scores)),key=lambda x:(-x[1],x[0]))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--model",default="cross-encoder/ms-marco-MiniLM-L6-v2")
    p.add_argument("--allow-download",action="store_true")
    a=p.parse_args()
    print(run(a.model,a.allow_download))
