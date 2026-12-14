# Cheat sheet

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
