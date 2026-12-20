"""Optional local model load. Requires compatible torch/transformers/accelerate/bitsandbytes.
python optional-hf-quantized-load.py /path/to/unquantized-local-model
This example targets a CUDA device with BF16 support; no implicit model download.
"""
import sys
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer,BitsAndBytesConfig
if len(sys.argv)!=2 or not Path(sys.argv[1]).is_dir():
    raise SystemExit("Supply approved local unquantized model directory.")
if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
    raise SystemExit("This example requires compatible CUDA and BF16.")
path=sys.argv[1]
cfg=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type="nf4",
                      bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=torch.bfloat16)
tok=AutoTokenizer.from_pretrained(path,local_files_only=True)
model=AutoModelForCausalLM.from_pretrained(path,local_files_only=True,quantization_config=cfg,
                                         device_map={"":0}).eval()
inputs=tok("Artificial intelligence is",return_tensors="pt").to("cuda:0")
with torch.inference_mode():
    ids=model.generate(**inputs,max_new_tokens=16,do_sample=False,
                       pad_token_id=tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id)
print(tok.decode(ids[0,inputs["input_ids"].shape[1]:],skip_special_tokens=True))
