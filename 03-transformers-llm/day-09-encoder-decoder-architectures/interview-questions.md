# 50 interview questions

| # | Question | Answer |
|---|---|---|
| 1 | Three architecture families? | Encoder-only, decoder-only, encoder-decoder. |
| 2 | Encoder? | Contextualizes source tokens. |
| 3 | Decoder? | Produces target generation states. |
| 4 | Encoder-only? | Encoder stack with task head. |
| 5 | Decoder-only? | Causal blocks for autoregressive generation. |
| 6 | Encoder-decoder? | Separate stacks connected by cross-attention. |
| 7 | GPT encoder-decoder? | No, standard GPT is decoder-only. |
| 8 | BERT autoregressive? | Not standard. |
| 9 | T5 encoder-only? | No, encoder-decoder. |
| 10 | Decoder classification? | Yes, prompting or trained heads. |
| 11 | Bidirectional attention? | Both sides of valid input. |
| 12 | Causal attention? | Current and preceding positions. |
| 13 | Why causal mask? | Prevent future leakage. |
| 14 | Why BERT bidirectional? | Full available context. |
| 15 | Cross-attention? | Queries and KV from different sequences. |
| 16 | Cross Q source? | Decoder states. |
| 17 | Cross K/V source? | Encoder states. |
| 18 | Rectangular scores? | Yes, T by S. |
| 19 | Causal source mask? | Normally no, source padding mask instead. |
| 20 | GPT cross-attention? | Not in conventional text-only GPT. |
| 21 | MLM? | Predict selected corrupted tokens. |
| 22 | CLM? | Predict next token from history. |
| 23 | Seq2Seq? | Conditional source-to-target generation. |
| 24 | Teacher forcing? | Use correct previous target tokens. |
| 25 | Exposure bias? | Training and inference histories differ. |
| 26 | Why shift labels? | Align next-token targets. |
| 27 | Parallel causal training? | Yes, known tokens and mask. |
| 28 | Sequential inference? | Each output depends on prior outputs. |
| 29 | Span corruption? | Reconstruct removed spans. |
| 30 | T5 text-to-text? | Tasks expressed as text input/output. |
| 31 | CLS pooling? | Use designated classification state. |
| 32 | Mean pooling? | Average valid token states. |
| 33 | Raw BERT retrieval? | Not automatically strong. |
| 34 | Bi-encoder? | Encode query and document independently. |
| 35 | Cross-encoder? | Joint pair scoring. |
| 36 | Why bi-encoder retrieval? | Precompute indexed document vectors. |
| 37 | Why cross-encoder reranking? | Detailed joint token interactions. |
| 38 | Cross-encoder equals cross-attention? | No. |
| 39 | Decoder embeddings? | Possible with suitable training and pooling. |
| 40 | Specialized retrieval models? | Optimize relevance and efficiency. |
| 41 | Agent supervisor? | Often instruction-tuned decoder-only. |
| 42 | NER? | Encoder with token classification head. |
| 43 | Translation? | Encoder-decoder natural fit; decoder-only also works. |
| 44 | Seq2Seq always better summary? | No, benchmark models. |
| 45 | Seq2Seq always larger? | No, configuration matters. |
| 46 | Reuse encoder states? | Yes, fixed source. |
| 47 | Seq2Seq KV cache? | Yes, self and cross KV. |
| 48 | Cross complexity? | O(STd). |
| 49 | Why hybrid architectures? | Optimize quality, cost and latency. |
| 50 | Selection criteria? | Task, quality, latency, memory, deployment, cost. |
