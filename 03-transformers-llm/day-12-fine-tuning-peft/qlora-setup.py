"""Optional configuration ONLY. Downloads a user-specified compatible base.
Run: python qlora-setup.py MODEL_ID
Requires suitable hardware/versions and model access/license. Does not launch SFT.
"""
import sys
import torch
from transformers import AutoModelForCausalLM,BitsAndBytesConfig
from peft import LoraConfig,get_peft_model,prepare_model_for_kbit_training
if len(sys.argv)!=2:
    raise SystemExit("Provide one compatible, approved base model ID.")
if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
    raise SystemExit("This demo requires a CUDA accelerator with BF16 support.")
cfg=BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type="nf4",
    bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=torch.bfloat16)
base=AutoModelForCausalLM.from_pretrained(sys.argv[1],quantization_config=cfg,device_map={"":0})
base=prepare_model_for_kbit_training(base)
model=get_peft_model(base,LoraConfig(r=8,lora_alpha=16,target_modules="all-linear",
                         lora_dropout=.05,bias="none",task_type="CAUSAL_LM"))
model.print_trainable_parameters()
print("Ready for a separately validated, tokenized SFT dataset and training loop.")
