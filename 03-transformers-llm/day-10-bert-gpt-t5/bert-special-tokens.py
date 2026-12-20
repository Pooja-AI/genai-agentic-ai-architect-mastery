from transformers import AutoTokenizer
t=AutoTokenizer.from_pretrained('google-bert/bert-base-uncased')
print(t.special_tokens_map); print(t('I love AI','AI is powerful'))
