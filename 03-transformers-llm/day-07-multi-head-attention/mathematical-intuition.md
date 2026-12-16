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
