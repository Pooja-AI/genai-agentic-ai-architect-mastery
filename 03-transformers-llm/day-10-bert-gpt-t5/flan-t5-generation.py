from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
name='google/flan-t5-small'; t=AutoTokenizer.from_pretrained(name); m=AutoModelForSeq2SeqLM.from_pretrained(name)
print(t.decode(m.generate(**t('Summarize: Database connectivity failure delayed payments.',return_tensors='pt'),max_new_tokens=30)[0],skip_special_tokens=True))
