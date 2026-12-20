# Architecture: from token stream to weight update

```mermaid
flowchart TD
  A[Approved documents] --> B[Clean and deduplicate]
  B --> C[Split, tokenize, pack and shard]
  C --> D[Batch input IDs and shifted labels]
  D --> E[Token and position embeddings]
  E --> F[Repeated causal attention and FFN blocks]
  F --> G[Final norm and vocabulary projection]
  G --> H[Masked cross entropy]
  D --> H
  H --> I[Backpropagation]
  I --> J[Gradient accumulation, sync and clipping]
  J --> K[AdamW and LR schedule]
  K --> E
  K --> L[Checkpoint and evaluation]
```

Batch B=8, context T=32, vocabulary V=character set size, width d=64, heads=4, two layers, feed-forward dimension=256. Head dimension d/h=16. Each position gets token + learned positional representation; the causal mask prohibits attention to later positions. The blocks use pre-norm residual attention and FFN; final normalization precedes a tied vocabulary projection. Logits [B,T,V] and labels [B,T] flatten into [B·T,V] and [B·T] for CE.

The PyTorch implementation uses TransformerEncoderLayer as a reusable self-attention block with a strictly causal mask; despite the library class name the resulting stack is decoder-only causal LM, not bidirectional BERT. Weight tying shares the input embedding and output projection. MiniGPT is deliberately tiny and trains on a repeated synthetic character story. Its generated text demonstrates the mechanics, not language competence or held-out generalization.

Production changes: subword tokenizer, billions of parameters, distributed checkpoints, efficient attention, optimized kernels, larger and curated corpus, data-parallel and model-parallel topology, validation gates, monitoring and reproducibility.
