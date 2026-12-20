# Mathematical intuition
| Concept | Formula |
|---|---|
| Encoder | H_enc = Encoder(X) |
| Decoder | H_dec = Decoder(Y,H_enc) |
| Self-attention | Q=XWQ, K=XWK, V=XWV |
| Cross query | Q=H_dec WQ |
| Cross key/value | K=H_enc WK, V=H_enc WV |
| Attention | softmax(QK^T/sqrt(dk)+M)V |
| Cross scores shape | B × H × T × S |
| Causal mask | 0 for j<=i, -inf otherwise |
| MLM loss | -sum over selected i log P(x_i given corrupted X) |
| CLM probability | product_t P(x_t given x_<t) |
| CLM loss | -sum_t log P(x_t given x_<t) |
| Seq2Seq probability | product_t P(y_t given y_<t,X) |
| Seq2Seq loss | -sum_t log P(y_t given y_<t,X) |
| Masked pooling | sum(m_i H_i)/sum(m_i) |
| Encoder attention | O(S²d) |
| Decoder attention | O(T²d) |
| Cross-attention | O(STd) |
| MHA weights | 4d² |
| FFN weights | 2d*dff |
| Encoder/causal block | 4d²+2d*dff |
| Seq2Seq decoder block | 8d²+2d*dff |

For d=768,dff=3072: MHA=2,359,296; FFN=4,718,592; encoder/causal block=7,077,888; cross-attending decoder=9,437,184. Excludes biases/norm, assumes conventional MHA and equal widths. Dense attention arithmetic for Seq2Seq: O(Ne*S²*d+Nd*T²*d+Nd*S*T*d); not total model compute.

Worked cross-attention: Q=[1,2], K=[[1,0],[0,1],[1,1]], V=[[10,0],[0,10],[10,10]]. Scores [1,2,3]/sqrt(2); softmax approximately [.140,.284,.576]; output approximately [7.16,8.60].
