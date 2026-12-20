"""Optional local pretrained causal model demo. Requires torch/transformers.
Run: python optional-hf-kv-cache.py /path/to/local/model
Simple unpadded single-request forward; consult model-specific position/mask API.
"""
import sys
from pathlib import Path
import torch
from transformers import AutoTokenizer,AutoModelForCausalLM
if len(sys.argv)!=2 or not Path(sys.argv[1]).is_dir():
    raise SystemExit("Provide compatible local causal-model directory.")
tok=AutoTokenizer.from_pretrained(sys.argv[1],local_files_only=True)
model=AutoModelForCausalLM.from_pretrained(sys.argv[1],local_files_only=True).eval()
inputs=tok("Krishna Allu",return_tensors="pt")
with torch.inference_mode():
    pre=model(**inputs,use_cache=True)
    first=pre.logits[:,-1,:].argmax(dim=-1,keepdim=True)
    longer=torch.cat([inputs["input_ids"],first],dim=1)
    mask=torch.ones_like(longer)
    inc=model(input_ids=first,attention_mask=mask,past_key_values=pre.past_key_values,use_cache=True)
    full=model(input_ids=longer,attention_mask=mask,use_cache=False)
    print("First new token:",tok.decode(first[0]))
    print("Incremental/full last logits max difference:",(inc.logits[:,-1]-full.logits[:,-1]).abs().max().item())
    print("Next token:",tok.decode(inc.logits[:,-1,:].argmax(dim=-1)))
