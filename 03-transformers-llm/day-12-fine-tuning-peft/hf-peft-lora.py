"""Optional PEFT API smoke test with a local randomly initialized tiny Llama.
This is not a meaningful pretrained fine-tune; it tests attachment, masking and training.
"""
import torch
from transformers import LlamaConfig,LlamaForCausalLM
from peft import LoraConfig,get_peft_model
torch.manual_seed(42)
base=LlamaForCausalLM(LlamaConfig(vocab_size=64,hidden_size=32,intermediate_size=64,
                               num_hidden_layers=2,num_attention_heads=4,num_key_value_heads=4,
                               max_position_embeddings=64,pad_token_id=0))
config=LoraConfig(r=4,lora_alpha=8,target_modules=["q_proj","v_proj"],lora_dropout=0.0,
                  bias="none",task_type="CAUSAL_LM")
model=get_peft_model(base,config)
model.print_trainable_parameters()
ids=torch.tensor([[11,12,13,21,22,2]])
labels=ids.clone(); labels[:,:3]=-100
opt=torch.optim.AdamW((p for p in model.parameters() if p.requires_grad),lr=.01)
for i in range(20):
    opt.zero_grad()
    loss=model(input_ids=ids,attention_mask=torch.ones_like(ids),labels=labels).loss
    loss.backward(); opt.step()
    if i in [0,19]: print("step",i,"loss",loss.item())
model.save_pretrained("toy-adapter")
