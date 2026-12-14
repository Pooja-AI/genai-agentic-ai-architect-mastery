# Tokenization — fundamentals to architecture
## 1. Why tokenize?
A model consumes tensors, not raw strings. A tokenizer normalizes or segments text according to its configuration, maps units to vocabulary IDs, and may insert special tokens. The model looks up those IDs in an embedding matrix. A token ID is an arbitrary index, not a semantic score. A token can be a word, subword, punctuation, whitespace or byte-derived unit.

Example: `unhappiness` might become `un`, `happi`, `ness`; exact boundaries depend on the tokenizer. The tokenizer is usually trained before model pretraining and then kept fixed. Its vocabulary and ID mapping must match the checkpoint.

## 2. Granularity
| Method | Benefit | Limitation |
|---|---|---|
| Word | Short sequences | Large vocabulary, unknown words |
| Character | Small vocabulary | Long sequences, unseen characters possible |
| Subword | Balances vocabulary and length | Boundaries may be unintuitive |
| Byte | Can represent arbitrary UTF-8 bytes | Longer sequences for some text |

## 3. BPE
Start with small symbols, count adjacent pairs across the training corpus, merge the most frequent pair, repeat until the merge budget is reached. At inference apply learned merges in rank order, not by recounting frequencies in each prompt. See the mathematical notes and runnable toy implementation. Production BPE may use byte-level symbols, pre-tokenization and special boundary markers.

## 4. WordPiece
Used by classic BERT tokenizers. A common explanation of training selects merges by association rather than raw frequency (exact original training implementation is not public). Inference typically uses greedy longest-match-first within a word; `##` marks continuation pieces in BERT. If segmentation fails, the word may become UNK.

## 5. Unigram and SentencePiece
Unigram starts with a large candidate vocabulary, assigns probabilities to pieces and prunes pieces while preserving corpus likelihood. Segmentation can use Viterbi decoding to find the highest probability path. SentencePiece is a tokenizer toolkit supporting BPE and Unigram, among other modes; it can learn directly from raw text and represent whitespace explicitly (often `▁`). Normalization and byte fallback depend on configuration.

## 6. Byte-level BPE
Represent UTF-8 bytes using a reversible symbol mapping, then learn merges. A full byte alphabet allows coverage without unknown ordinary text bytes. This does not mean all languages have equal token efficiency. Unicode characters can span several bytes and token boundaries can split a character's byte sequence.

## 7. Special tokens and batching
BOS begins a sequence; EOS marks an end; PAD fills batch positions; UNK represents unknown units where applicable. Chat models may use role/control tokens. Not all models have all these tokens. Use the checkpoint's chat template rather than inventing delimiters. Padding masks distinguish real tokens from padding; causal masks restrict attention to current and earlier positions. They serve different purposes. Truncation discards content; choose a policy explicitly. Left/right padding depends on model and serving implementation.

## 8. Context and production
The context budget includes serialized messages, retrieved text, tool schemas/results and generated tokens, subject to provider-specific accounting. More tokens generally increase prefill work and KV cache usage. A larger vocabulary increases embedding/output projection size, but may shorten sequences. Different tokenizers produce different lengths for identical text; measure on representative languages, code, identifiers and numbers. Never assume a fixed words-to-tokens ratio.

## 9. Changing a tokenizer
Replacing a tokenizer changes ID semantics and invalidates the learned embedding mapping. Adding tokens requires resizing relevant matrices and training new representations; evaluate regression and deployment compatibility. Prefer the original tokenizer unless a measured domain need justifies adaptation.

## Resources
- Hugging Face LLM Course: https://huggingface.co/learn/llm-course/
- SentencePiece paper: https://arxiv.org/abs/1808.06226
- BPE for neural machine translation: https://arxiv.org/abs/1508.07909
