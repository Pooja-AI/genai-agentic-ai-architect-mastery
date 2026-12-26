"""Optional genuine pretrained model inference. NOT run in the offline lab.
Install sentence-transformers, approve network/model download or use a pinned
local snapshot. Use synthetic input only; never send private data inadvertently.
"""
import argparse

def run():
    from sentence_transformers import SentenceTransformer
    p=argparse.ArgumentParser()
    p.add_argument("--model",default="sentence-transformers/all-MiniLM-L6-v2")
    p.add_argument("--revision",default=None,help="Pin Hub model commit in production")
    p.add_argument("--local-only",action="store_true")
    args=p.parse_args()
    model=SentenceTransformer(args.model,revision=args.revision,local_files_only=args.local_only,trust_remote_code=False)
    docs=["Maven dependency tree reveals transitive library paths.",
          "Reviewers approve pull requests before merge.",
          "Run Java build tests to validate the patch."]
    q=model.encode_query(["How can I find indirect dependencies?"],normalize_embeddings=True)
    d=model.encode_document(docs,normalize_embeddings=True)
    print("Shapes:",q.shape,d.shape,"max sequence:",model.max_seq_length)
    # This demo uses short texts; preflight actual tokenizer limits in production.
    for i in (q@d.T)[0].argsort()[::-1]:
        print(float((q@d.T)[0,i]),docs[i])
if __name__=="__main__":run()
