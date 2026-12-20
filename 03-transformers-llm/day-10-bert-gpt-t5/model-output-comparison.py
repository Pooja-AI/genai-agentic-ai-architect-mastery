import torch
from transformers import BertConfig,BertModel,GPT2Config,GPT2LMHeadModel,T5Config,T5ForConditionalGeneration
bert=BertModel(BertConfig(vocab_size=1000,hidden_size=128,num_hidden_layers=2,num_attention_heads=4,intermediate_size=512))
gpt=GPT2LMHeadModel(GPT2Config(vocab_size=1000,n_embd=128,n_layer=2,n_head=4,n_positions=128))
t5=T5ForConditionalGeneration(T5Config(vocab_size=1000,d_model=128,d_kv=32,d_ff=512,num_layers=2,num_decoder_layers=2,num_heads=4,decoder_start_token_id=0,pad_token_id=0,eos_token_id=1))
for name,m in [('BERT',bert),('GPT',gpt),('T5',t5)]:
    m.eval(); print(name,sum(p.numel() for p in m.parameters()))
x=torch.randint(0,1000,(2,10)); y=torch.randint(0,1000,(2,6))
with torch.no_grad():
    a=bert(input_ids=x).last_hidden_state; b=gpt(input_ids=x).logits; c=t5(input_ids=x,decoder_input_ids=y).logits
print(a.shape,b.shape,c.shape)
assert a.shape==(2,10,128) and b.shape==(2,10,1000) and c.shape==(2,6,1000)
