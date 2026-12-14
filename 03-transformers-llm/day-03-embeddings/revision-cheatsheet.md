# Revision cheat sheet

| Concept | Key takeaway |
|---|---|
| What is an embedding | A learned numerical representation. |
| Why not token IDs | IDs are arbitrary. |
| Why not one-hot | Sparse and no inherent semantic geometry. |
| Matrix shape | V by d. |
| Lookup | Select rows by ID. |
| Initialization | Typically random from scratch. |
| Learning | Backpropagation from objective. |
| Word2Vec | Static context-trained vectors. |
| CBOW | Context predicts target. |
| Skip-gram | Target predicts context. |
| Negative sampling | Distinguish observed and sampled pairs. |
| Static vs contextual | Fixed per ID versus context-dependent. |
| Initial Transformer embeddings contextual | No, later layers contextualize. |
| Cosine | Normalized dot product. |
| Dot vs cosine | Dot includes magnitude. |
| Normalization | Divide by nonzero norm. |
| Pooling | Aggregate token states. |
| Mask pooling | Exclude padding. |
| Contrastive learning | Rank positives above negatives. |
| Dedicated RAG encoders | Retrieval-specific objectives. |
| Higher dimension always better | No, benchmark quality and cost. |
| Same dimension compatible | Not necessarily. |
| Weight tying | Share input and output weights. |
| Evaluation | Recall@K, MRR, nDCG and operational metrics. |
| Migration | Re-embed in new index, validate and switch. |
| Euclidean distance | Straight-line distance |
| InfoNCE | Positive softmax loss |
| Mean pooling | Average valid states |
| CLS pooling | Designated token state |
| Max pooling | Component maxima |
| Vector storage | Count × dimensions × bytes |

# Mathematical intuition
| Concept | Formula |
|---|---|
| Matrix shape | $V\times d$ |
| Batch output | $B\times L\times d$ |
| Parameters | $Vd$ |
| Dot product | $\sum_i a_i b_i$ |
| L2 norm | $\sqrt{\sum_i a_i^2}$ |
| Cosine | $a\cdot b/(\|a\|\|b\|)$ |
| Euclidean | $\sqrt{\sum_i(a_i-b_i)^2}$ |
| Masked mean | $\sum_i m_i h_i/\sum_i m_i$ |
| Gradient update | $E-\eta\nabla_E L$ |
| InfoNCE | $-\log[\exp(s_+/\tau)/\sum_j\exp(s_j/\tau)]$ |
| Storage bytes | $Ndb$ |
| Tied logits | $hE^T$ |

Example: A=(1,2), B=(2,4). Dot=10, norms=sqrt(5), sqrt(20), cosine=1. For V=50,000 and d=4096, there are 204.8M weights or 409.6 MB at FP16. One million 768-dimensional FP32 vectors require 3.072 GB before index overhead.
