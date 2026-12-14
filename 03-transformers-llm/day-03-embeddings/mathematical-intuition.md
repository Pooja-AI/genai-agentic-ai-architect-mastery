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
