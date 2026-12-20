"""Optional integration example, not a full production training job.
Use a compatible LOCAL SFT model and your own reviewed JSONL preferences:
python optional-hf-dpo.py /path/to/sft-model train.jsonl eval.jsonl
Requires transformers, trl, torch, datasets, accelerate.
The user must validate template/tokenizer, split, data rights and package/hardware versions.
"""
import sys
from datasets import load_dataset
from trl import DPOConfig,DPOTrainer
if len(sys.argv)!=4:
    raise SystemExit("Usage: optional-hf-dpo.py LOCAL_SFT TRAIN_JSONL EVAL_JSONL")
local_model,train_file,eval_file=sys.argv[1:]
from pathlib import Path
if not Path(local_model).is_dir():
    raise SystemExit("Supply a local model folder to avoid implicit downloads.")
data=load_dataset("json",data_files={"train":train_file,"test":eval_file})
# With ref_model=None TRL's standard DPO trainer uses initial policy as reference.
args=DPOConfig(output_dir="toy-dpo-output",beta=.1,per_device_train_batch_size=1,
               gradient_accumulation_steps=4,num_train_epochs=1,learning_rate=5e-6,
               report_to="none")
trainer=DPOTrainer(model=local_model,ref_model=None,args=args,
                   train_dataset=data["train"],eval_dataset=data["test"])
trainer.train()
print(trainer.evaluate())
trainer.save_model()
