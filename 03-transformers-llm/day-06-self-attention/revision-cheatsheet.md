# Revision cheat sheet
| Concept | Key takeaway |
|---|---|
| Self-attention | Same source for QKV |
| Input hidden state | Representation entering layer |
| Token embedding | Initial lookup |
| Contextual representation | Context-dependent hidden state |
| Query | Matching request |
| Key | Matching feature |
| Value | Information aggregated |
| Query projection | XWQ |
| Key projection | XWK |
| Value projection | XWV |
| Output projection | Mixes/transforms outputs |
| Projection matrix | Trainable linear map |
| Shared parameters | Across positions |
| Layer-specific parameters | Usually separate per layer |
| QKV activations | Runtime tensors |
| Attention score | Unnormalized compatibility |
| Attention matrix | Query-by-key matrix |
| Scaled dot product | Divide by sqrt(dk) |
| Softmax | Normalized weights |
| Attention output | Weighted values |
| Attention asymmetry | Scores need not be symmetric |
| Head dimension | Head feature width |
| Model dimension | Hidden width |
| Batch dimension | Sequence count |
| Sequence dimension | Token positions |
| Bidirectional attention | Both sides |
| Causal attention | Current and earlier |
| Causal mask | Blocks future |
| Padding mask | Blocks padding |
| Cross-attention | Different query source |
| RoPE | Rotate Q/K |
| Residual stream | Hidden states across layers |
| Backpropagation | Parameter gradients |
| Cross-entropy | Next-token objective |
| Optimizer | Updates parameters |
| KV cache | Previous keys/values |
| Prefill | Process prompt |
| Decode | Generate tokens |
| MHA | Multiple heads |
| GQA | Grouped query heads share KV |
| MQA | One KV head |
| Context engineering | Manage supplied information |
| Attention interpretation | Not causal proof |
| RAG | External retrieval |

# Formula reference
| Concept | Formula |
|---|---|
| Query | Q=XW_Q |
| Key | K=XW_K |
| Value | V=XW_V |
| Scores | S=QKᵀ |
| Scaling | S/√d_k |
| Weights | A=softmax(S/√d_k) |
| Context | Z=AV |
| Output | Y=ZW_O |
| Masked attention | softmax(QKᵀ/√d_k+M)V |
| Head width | d_model/H (conventional) |
| Parameters | 4d_model² (conventional MHA, no bias) |
| Total | 4Nd_model² |
| Weight storage | parameters × bytes |
| RoPE | q′_i=R(i)q_i; k′_j=R(j)k_j |
| Gradient update | W′=W−η∇L |
| KV bytes | 2BNLH_KV d_head × bytes |
| Dense attention | O(L²d) |

## Interview traps
| Concept | Key takeaway |
|---|---|
| QKV are weights | They are activations |
| QKV identical | Separate projections |
| Per-token weights | Shared across positions |
| Weights directly trained | Dynamically calculated |
| Scores symmetric | Not necessarily |
| Output vocabulary prediction | Intermediate hidden state |
| RoPE rotates V | Normally Q/K only |
| Causal training sequential | Parallel with mask |
| BERT/GPT same masks | Bidirectional vs causal |
| Cache stores queries | Standard cache stores K/V |
| Cache model parameters | Runtime memory |
| Context increases projection parameters | Generally independent |
| Attention retrieves documents | RAG retrieves externally |
| All LLM QKV shapes identical | MHA/GQA/MQA differ |
| Weights prove reasoning | Not causal evidence |
