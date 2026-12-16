# 40 interview questions
| # | Question | Answer |
|---|---|---|
| 1 | What is self-attention? | Q,K,V originate from the same sequence. |
| 2 | Why self-attention? | Contextualizes tokens using available positions. |
| 3 | What is Q? | Projected matching request. |
| 4 | What is K? | Projected matching feature. |
| 5 | What is V? | Projected information to aggregate. |
| 6 | How generate QKV? | Multiply hidden states by learned matrices. |
| 7 | Why separate projections? | Specialize matching and aggregation. |
| 8 | Are QKV parameters? | No, activations; matrices are parameters. |
| 9 | Are attention weights directly learned? | No, computed dynamically. |
| 10 | How train projections? | Backpropagate model objective. |
| 11 | What is WQ? | Query projection. |
| 12 | What is WK? | Key projection. |
| 13 | What is WV? | Value projection. |
| 14 | What is WO? | Transforms and mixes outputs. |
| 15 | Why transpose K? | Compare each query with every key. |
| 16 | Why scale? | Control variance and softmax saturation. |
| 17 | Are scores symmetric? | Not necessarily. |
| 18 | Can Q/K widths differ? | Not for direct dot product. |
| 19 | Can V width differ? | Yes. |
| 20 | What is contextual representation? | Hidden state influenced by context. |
| 21 | What is causal attention? | Blocks future positions. |
| 22 | What is bidirectional attention? | Allows valid positions on both sides. |
| 23 | GPT masking? | Typically causal. |
| 24 | BERT masking? | Typically bidirectional. |
| 25 | Cross-attention? | Q source differs from K/V source. |
| 26 | Where RoPE? | Projected Q and K. |
| 27 | Why not rotate V? | Standard RoPE encodes relative position through scores. |
| 28 | Separate matrices per layer? | Usually yes. |
| 29 | Separate matrices per token? | No, shared across positions. |
| 30 | Attend to itself? | Usually permitted, mask dependent. |
| 31 | KV cache? | Stores previous K/V activations. |
| 32 | Why not cache Q? | Old queries not needed for newest output. |
| 33 | Cache part of weights? | No, runtime state. |
| 34 | Conventional MHA parameters? | 4d² without bias. |
| 35 | Context increases projection parameters? | Not inherently. |
| 36 | Context increases cache? | Approximately linearly. |
| 37 | Replace RAG? | No, external retrieval is distinct. |
| 38 | Weights explain decisions? | Not definitive causal evidence. |
| 39 | Why parallel training? | Matrix operations and causal masks. |
| 40 | Enterprise relevance? | Latency, memory, context and cost. |
