"""Optional local model demo; no implicit model download.
python hf-generation.py /path/to/compatible-local-causal-model
Requires torch, transformers and compatible model tokenizer; CPU may be slow.
"""
import sys
from pathlib import Path
import torch
from transformers import AutoTokenizer,AutoModelForCausalLM
if len(sys.argv)!=2 or not Path(sys.argv[1]).is_dir():
    raise SystemExit("Supply a compatible local model directory.")
path=sys.argv[1]
tok=AutoTokenizer.from_pretrained(path,local_files_only=True)
model=AutoModelForCausalLM.from_pretrained(path,local_files_only=True).eval()
# Plain completion prompt for base causal model; instruct models may require their chat template.
inputs=tok("Artificial intelligence is",return_tensors="pt")
torch.manual_seed(42)
configs={
 "greedy":dict(do_sample=False,num_beams=1),
 "beam":dict(do_sample=False,num_beams=3),
 "sample":dict(do_sample=True,num_beams=1,temperature=.7,top_k=0,top_p=.9)
}
with torch.inference_mode():
    for name,kwargs in configs.items():
        ids=model.generate(**inputs,max_new_tokens=24,pad_token_id=tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id,**kwargs)
        generated=ids[0,inputs["input_ids"].shape[1]:]
        print(name, tok.decode(generated,skip_special_tokens=True))
