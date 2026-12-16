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
