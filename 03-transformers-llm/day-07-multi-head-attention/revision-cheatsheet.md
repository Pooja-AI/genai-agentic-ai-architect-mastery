# 50-concept revision table
| Concept | Takeaway |
|---|---|
| Multi-head attention | Multiple attention operations combined |
| Attention head | Individual attention computation |
| Head specialization | Learned behavior, not assigned |
| Head dimension | Feature width per head |
| Model dimension | Hidden state width |
| Query head | Produces attention distribution |
| Key head | Matching representations |
| Value head | Aggregated information |
| Head projection | Full input to subspace |
| Head splitting | Reshape projected features |
| Tensor transpose | Rearrange dimensions |
| Head concatenation | Preserve separate features |
| Output projection | Learned mixing |
| Fused QKV | Combined linear projection |
| Attention score matrix | Query-key compatibility |
| Attention weights | Normalized coefficients |
| Attention mask | Restrict interactions |
| Padding mask | Exclude padding keys |
| Causal mask | Exclude future keys |
| Combined mask | Multiple constraints |
| Additive mask | Zero or negative infinity |
| Boolean mask | API-dependent semantics |
| Fully masked row | Safe normalization needed |
| Sliding-window attention | Local window |
| Block-diagonal mask | Isolate packed sequences |
| Bidirectional attention | Both directions |
| Causal attention | Current and earlier positions |
| MHA | Independent KV heads |
| MQA | One shared KV head |
| GQA | KV shared across groups |
| Query head count | Number of distributions |
| KV head count | Independent KV representations |
| Group size | Hq/Hkv |
| KV cache | Previous keys and values |
| KV sharing | Reduce storage |
| Prefill | Process prompt |
| Decode | Incremental generation |
| Memory bandwidth | Memory transfer rate |
| Compute-bound | Arithmetic limited |
| Memory-bound | Memory movement limited |
| FlashAttention | Memory-efficient exact attention |
| Head pruning | Remove selected heads |
| Context window | Supported sequence length |
| Dense attention | All permitted interactions |
| Local attention | Restricted neighborhood |
| Context engineering | Manage supplied information |
| Attention interpretability | Not causal proof |
| Serving concurrency | Simultaneous requests |
| TTFT | Time to first token |
| Inter-token latency | Time between generated tokens |

# Mathematical reference
| Concept | Formula |
|---|---|
| Head width | D/H (conventional) |
| Projections | Q_i=XW_Qi, K_i=XW_Ki, V_i=XW_Vi |
| Head | softmax(Q_i K_i^T / sqrt(d) + M)V_i |
| Merge | concat(heads) W_O |
| MHA parameters | 4D² |
| General parameters | 2Dd(Hq+Hkv) |
| Fused width | (Hq+2Hkv)d |
| Group size | Hq/Hkv |
| Scores | B × Hq × Lq × Lk |
| Dense attention | O(L²D) |
| Projections | O(LD²) |
| Local attention | O(Lwd), with efficient kernel |
| KV bytes | 2 B N L Hkv d bytes_per_element |
| Cache reduction | old KV heads / new KV heads |

## Interview traps
- Heads see input slices → full input projections.
- Assigned roles → learned behavior.
- More heads always more parameters → fixed width unchanged.
- More heads always better → evaluate quality.
- Average heads → concatenate and project.
- Fusion reduces parameters → reorganizes computation.
- Boolean masks universal → API dependent.
- Mask after softmax → mask logits first.
- Causal training sequential → parallel with mask.
- All masked rows valid → may yield NaN.
- Local mask saves FLOPs automatically → efficient kernel required.
- GQA reduces query heads → reduces KV heads.
- MQA one distribution → multiple queries remain.
- 4x cache savings means 4x speed → benchmark.
- FlashAttention versus GQA → compatible.
- FlashAttention linear arithmetic → dense remains quadratic.
- Cache is parameters → runtime state.
- Masks authorize access → application authorization required.
