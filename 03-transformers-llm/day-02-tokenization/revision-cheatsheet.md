# Day 02 — Revision cheat sheet
| Concept | Key takeaway |
|---|---|
| Token | Discrete text or byte-derived unit |
| Token ID | Vocabulary index, not semantic similarity |
| Vocabulary | Mapping of tokens to IDs |
| Character tokenizer | Small vocabulary, longer sequences |
| Word tokenizer | Short sequences, unknown-word risk |
| Subword tokenizer | Balances coverage and length |
| BPE | Frequent pair merges during training; ranked merges at inference |
| WordPiece | Typically greedy longest-match inference |
| Unigram | Probabilistic segmentation and vocabulary pruning |
| SentencePiece | Toolkit supporting BPE and Unigram |
| Byte-level BPE | Full byte alphabet enables ordinary text coverage |
| BOS / EOS | Sequence boundary markers |
| PAD / UNK | Padding / unknown token markers where supported |
| Embedding lookup | ID selects a learned matrix row |
| Padding mask | Excludes padded positions |
| Causal mask | Excludes future positions |
| Context window | Budget for model-visible sequence |
| Truncation | Drops content; must be deliberate |
| Token fertility | Tokens per word or other text unit |
| RAG chunking | Use tokenizer-aware boundaries and separate generation budget |
| Chat template | Model-specific serialization of roles and messages |

## Formulas
| Formula | Meaning |
|---|---|
| count(a,b) | BPE pair frequency |
| count(a,b)/(count(a) × count(b)) | Illustrative WordPiece association score |
| sum log P(piece) | Unigram segmentation log score |
| V × d | Embedding parameter count |
| (input × input rate + output × output rate)/1,000,000 | Cost with rates per million tokens |

## Interview traps
- Token IDs are not embeddings; SentencePiece is not just one algorithm.
- BPE inference does not retrain on the prompt.
- Byte coverage does not guarantee equal multilingual efficiency.
- Padding and causal masks are distinct.
- Changing vocabulary IDs can invalidate a checkpoint.
- Tokenization is not a prompt-injection defense.
