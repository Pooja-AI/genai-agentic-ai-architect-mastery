# NLP evolution and why Transformers

## Text representation
Raw text → tokenizer → token IDs → embedding lookup → neural layers → contextual states → prediction. IDs are arbitrary identifiers, not semantic distances. An embedding is a learned vector. Example: I love AI → [101,205,309] (illustrative IDs).

## Evolution
- Rules: manually specified patterns; a password rule may miss “login credentials”.
- Bag of Words: counts words, losing order. “Dog bites man” and “Man bites dog” have identical counts.
- TF-IDF: emphasizes rare terms; useful for exact identifiers and error codes. BM25 is a distinct lexical ranking method useful in hybrid RAG.
- Word2Vec/GloVe: dense static vectors learned from co-occurrence patterns; one base vector per word. FastText incorporates subword information.
- RNN: shared recurrent weights and hidden state preserve sequence information but create sequential dependencies.
- LSTM/GRU: gates improve information retention, but recurrence remains.
- Transformer: attention enables direct interactions across permitted positions and parallel training.

## Static versus contextual
“Bank” in “I deposited money in the bank” and “I sat on the bank of the river” has the same static word vector, but different contextual hidden states. The initial token embedding can be identical. Distinguish token lookup vectors, contextual hidden states, and sentence/document embeddings optimized for retrieval. Generative hidden states are not automatically good retrieval vectors. Causal models only see preceding context (and the current position), unlike bidirectional encoders.

## RNN and gradients
Each hidden state depends on the previous state and current input. The hidden state is a compressed summary. Backpropagation through time multiplies Jacobians, which can shrink or amplify gradients. Gradient clipping addresses exploding gradients, not vanishing gradients. LSTM uses forget, input and output gates and an additive cell-state update; GRU uses reset and update gates without a separate cell state. Neither guarantees perfect long-range memory.

## Attention
Attention computes relevance weights and aggregates value vectors. For “The animal didn't cross the street because it was tired”, animal is a plausible referent; with “flooded”, street is more plausible. Attention can support contextual relationships but attention weights are not guaranteed explanations. See mathematical intuition for a toy weighted sum.

## Transformer trade-offs
The 2017 paper Attention Is All You Need replaced recurrence with attention as the primary sequence mixing mechanism. Parallel token processing during training, short information paths, and accelerator-friendly matrix operations support scaling. Position information is needed to distinguish order. Standard full attention computes quadratic pairwise interactions; recurrent computation is linear in sequence length for fixed width. Standard autoregressive decoding remains sequential across generated tokens, despite parallel prompt prefill. Long context is expensive; context capacity does not guarantee reliable recall. Hallucinations require grounding and evaluation. RNNs may remain useful in streaming or resource-constrained workloads.

Reference: Attention Is All You Need, https://arxiv.org/abs/1706.03762
