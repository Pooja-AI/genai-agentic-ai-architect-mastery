from transformers import pipeline
print(pipeline('fill-mask',model='google-bert/bert-base-uncased')('AI is changing the future of [MASK].'))
