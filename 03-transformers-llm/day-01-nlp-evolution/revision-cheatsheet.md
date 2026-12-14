# Cheat sheet
# Day 01 — Revision Cheat Sheet

## NLP Evolution and Transformer Fundamentals

| Concept | Key takeaway |
|---|---|
| Tokenization | Converts text into token units and IDs |
| Embedding | Learned numerical representation |
| TF-IDF | Statistical term importance |
| Word2Vec | Static word embeddings |
| RNN | Sequential hidden-state processing |
| BPTT | Backpropagation through sequence steps |
| Vanishing gradient | Training signal becomes very small |
| Exploding gradient | Training signal becomes excessively large |
| LSTM | Gated cell-state architecture |
| GRU | Simplified gated recurrent architecture |
| Attention | Context-dependent weighted information aggregation |
| Transformer | Attention-based sequence architecture |
| Training | Parallel computation across token positions |
| Autoregressive inference | Sequential token generation |
| Standard self-attention | Quadratic sequence-length computation |


- **Why Transformers?** Direct attention interactions and parallel training overcome key recurrent bottlenecks.
- **Static vs contextual embeddings?** Static lookup is fixed per token; contextual states depend on input.
- **Why vanishing gradients?** Repeated Jacobian products can shrink training signals.
- **How does LSTM help?** Gated additive cell-state path improves retention and gradient flow.
- **Why less parallel LSTM?** Each hidden state depends on its predecessor.
- **What is attention?** Relevance-weighted aggregation of values.
- **Does attention solve all long-range dependencies?** No; training, positions and context limits matter.
- **Why positional information?** Attention alone does not encode sequence order.
- **Always better than RNN?** No; streaming and resource constraints may favor recurrence.
- **Why quadratic attention?** Full attention computes n by n pairwise scores.
- **Why sequential generation?** Each generated token conditions the next.
- **Why traditional NLP?** Efficient exact matching, classification and hybrid retrieval.
