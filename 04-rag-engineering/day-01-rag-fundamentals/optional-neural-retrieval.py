"""OPTIONAL, not executed when preparing Day 01.
Requires sentence-transformers and approved local/downloaded checkpoint.
Only fabricated fixtures; no external LLM API, no credentials.
Run after: python -m pip install sentence-transformers
Use --model <approved local checkpoint> for offline usage after acquisition.
"""
import argparse
import numpy as np
from examples import fixtures, Principal, authorized_chunks, retrieve

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--model",default="sentence-transformers/all-MiniLM-L6-v2")
    parser.add_argument("--query",default="What checks are needed before proposing a code change?")
    args=parser.parse_args()
    from sentence_transformers import SentenceTransformer
    principal=Principal("A",frozenset({"engineering"}))
    corpus=fixtures()
    chunks=authorized_chunks(corpus,principal)
    if not chunks:
        print("No authorized evidence.")
        return
    # Default identifier may download model files from provider; local path recommended
    # in a restricted environment. Inspect model license and approved provenance.
    model=SentenceTransformer(args.model)
    # For models with asymmetric query/document instructions, consult their model card.
    docs=model.encode([c.text for c in chunks],normalize_embeddings=True,convert_to_numpy=True)
    query=model.encode([args.query],normalize_embeddings=True,convert_to_numpy=True)[0]
    scores=docs@query
    order=np.argsort(-scores)[:3]
    print("Dense vector dimensions:",docs.shape)
    print("Dense candidates (not guaranteed relevant):",[(chunks[i].ref,float(scores[i])) for i in order])
    print("Lexical candidates:",[(h.chunk.ref,h.score) for h in retrieve(corpus,principal,args.query,k=3)])
if __name__=="__main__": main()
