from transformers import AutoConfig
for name in ['google-bert/bert-base-uncased','openai-community/gpt2','google-t5/t5-small','google/flan-t5-small']:
    c=AutoConfig.from_pretrained(name); print(name,c.model_type,c.is_encoder_decoder,c.vocab_size,c.hidden_size,c.num_attention_heads,c.num_hidden_layers)
