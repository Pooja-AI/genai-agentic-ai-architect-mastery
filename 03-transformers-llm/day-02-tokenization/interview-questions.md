# Interview questions and answers

## 1. Why tokenize?
To map text into discrete IDs compatible with the model vocabulary and embedding lookup.

## 2. Token vs ID vs embedding?
A token is a text unit, an ID its vocabulary index, an embedding a learned vector.

## 3. Why subwords?
They balance vocabulary size, sequence length and coverage.

## 4. How does BPE train and infer?
Train by frequent adjacent merges; infer using learned merge ranks.

## 5. WordPiece vs BPE?
WordPiece commonly uses longest-match inference and association-based training intuition; BPE uses ranked merges.

## 6. What is Unigram?
A probabilistic piece model that selects or samples segmentations and prunes candidates during training.

## 7. Is SentencePiece an algorithm?
It is a toolkit supporting BPE and Unigram among other modes.

## 8. Why byte-level BPE?
Full byte coverage can avoid unknown ordinary text bytes.

## 9. Why different token counts?
Different vocabularies, normalization and segmentation rules.

## 10. What are special tokens?
Model-specific markers for sequence boundaries, padding or control roles.

## 11. Padding vs causal mask?
Padding masks exclude padding; causal masks exclude future positions.

## 12. How does vocabulary affect memory?
Embedding parameters scale as V times d; untied output matrices may add similar cost.

## 13. Can we replace a tokenizer?
Not safely without adapting the learned ID mapping and model weights.

## 14. How does tokenization affect RAG?
It determines chunk length and generation context packing; retrieval and generation tokenizers can differ.

## 15. How do you control cost?
Count serialized input, reserve output, cap agent steps and measure tokens per successful task.

## 16. Does tokenization prevent injection?
No; enforce permissions, validation and trust boundaries independently.
