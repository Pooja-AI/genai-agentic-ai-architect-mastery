# Parallel foundations revision (20 minutes)
- ML (5 min): train vs test, classification vs rank, precision/recall, representative query labels and distribution drift.
- DL (5 min): encoder weights fixed at inference; dense vector width and similarity; generator different hidden width; neural models can be adapted but modular retrieval need not retrain.
- NLP (5 min): BPE tokens vs simple word tokenizer in toy; stopwords, exact identifiers and out-of-vocabulary lexical failure.
- Module 03 (5 min): context budget, prefill creates cache, decode appends cache. If extra 2000 cached positions at 128 KiB/token, raw KV grows 256,000 KiB=250 MiB per sequence; real generator depends on architecture/dtype and sharing. Retrieval embedding vectors are not transferred as KV state.
