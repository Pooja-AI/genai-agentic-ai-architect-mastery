from transformers import pipeline
print(pipeline('text-generation',model='openai-community/gpt2')('Artificial intelligence will transform',max_new_tokens=30,do_sample=False,pad_token_id=50256))
