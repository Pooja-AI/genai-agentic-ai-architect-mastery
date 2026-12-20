# Mathematical reference
| Concept | Formula |
|---|---|
| BERT input | E_token + E_position + E_segment |
| Head dimension | d/H |
| Embeddings | V*d |
| Absolute positions | Lmax*d |
| Segment embeddings | S*d |
| MHA weights | 4*d² |
| MHA with bias | 4*d²+4*d |
| FFN weights | 2*d*f |
| FFN with bias | 2*d*f+f+d |
| Two LayerNorms | 4*d |
| Two RMSNorms | 2*d |
| BERT block | 4*d²+2*d*f+f+9*d |
| MLM loss | -sum selected log P(original token given corrupted input) |
| BERT loss | MLM + NSP |
| CLM loss | -sum log P(x_t given x_<t) |
| Vocabulary logits | H @ W_LM |
| Tying | W_LM = E transpose |
| GQA weights | 2*d²+2*d*Hkv*dh |
| SwiGLU weights | 3*d*f |
| SwiGLU | (SiLU(XWg) * XWu) @ Wd |
| Conditional generation | product P(y_t given y_<t, X) |
| Cross attention | softmax(QK transpose / sqrt(dk)) V |
| Raw memory | parameters * bytes |
| KV cache | 2*B*N*L*Hkv*dh*bytes |

Assumptions: conventional projections for BERT/GPT2, bias-free modern example and original T5. See executable calculators for exact counts. T5 relative bias is added to scores; original T5 does not explicitly scale by sqrt(dk).
