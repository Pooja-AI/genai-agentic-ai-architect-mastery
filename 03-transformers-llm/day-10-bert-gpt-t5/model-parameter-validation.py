import torch
from transformers import BertConfig,BertModel,GPT2Config,GPT2LMHeadModel,T5Config,T5ForConditionalGeneration
bert=BertModel(BertConfig(vocab_size=1000,hidden_size=128,num_hidden_layers=2,num_attention_heads=4,intermediate_size=512))
gpt=GPT2LMHeadModel(GPT2Config(vocab_size=1000,n_embd=128,n_layer=2,n_head=4,n_positions=128))
t5=T5ForConditionalGeneration(T5Config(vocab_size=1000,d_model=128,d_kv=32,d_ff=512,num_layers=2,num_decoder_layers=2,num_heads=4,decoder_start_token_id=0,pad_token_id=0,eos_token_id=1))
for name,m in [('BERT',bert),('GPT',gpt),('T5',t5)]:
    m.eval(); print(name,sum(p.numel() for p in m.parameters()))
from pathlib import Path
import runpy
base=Path(__file__).parent
b=runpy.run_path(str(base/'bert-parameter-calculator.py'))['bert_parameters']; g=runpy.run_path(str(base/'gpt2-parameter-calculator.py'))['gpt2_parameters']; t=runpy.run_path(str(base/'t5-parameter-calculator.py'))['t5_parameters']
assert sum(p.numel() for p in bert.parameters())==b(1000,128,512,2)
assert sum(p.numel() for p in gpt.parameters())==g(1000,128,2,128)
assert sum(p.numel() for p in t5.parameters())==t(1000,128,512,4,32,2,2)
