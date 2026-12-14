# Interview questions and answers

## 1. Why Transformers?
Direct attention interactions and parallel training overcome key recurrent bottlenecks.

## 2. Static vs contextual embeddings?
Static lookup is fixed per token; contextual states depend on input.

## 3. Why vanishing gradients?
Repeated Jacobian products can shrink training signals.

## 4. How does LSTM help?
Gated additive cell-state path improves retention and gradient flow.

## 5. Why less parallel LSTM?
Each hidden state depends on its predecessor.

## 6. What is attention?
Relevance-weighted aggregation of values.

## 7. Does attention solve all long-range dependencies?
No; training, positions and context limits matter.

## 8. Why positional information?
Attention alone does not encode sequence order.

## 9. Always better than RNN?
No; streaming and resource constraints may favor recurrence.

## 10. Why quadratic attention?
Full attention computes n by n pairwise scores.

## 11. Why sequential generation?
Each generated token conditions the next.

## 12. Why traditional NLP?
Efficient exact matching, classification and hybrid retrieval.
