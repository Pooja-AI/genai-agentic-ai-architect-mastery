# Mathematical intuition
| Quantity | Formula |
|---|---|
| Residual | X+F(X) |
| Jacobian | I+J_F |
| FFN | activation(XW1+b1)W2+b2 |
| GELU approximation | 0.5x(1+tanh(sqrt(2/pi)(x+0.044715x³))) |
| SiLU | x/(1+exp(-x)) |
| SwiGLU | (SiLU(XWgate) ⊙ XWup)Wdown |
| LayerNorm | gamma*(x-mean)/sqrt(var+eps)+beta |
| RMSNorm | gamma*x/sqrt(mean(x²)+eps) |
| Pre-Norm | X+F(Norm(X)) |
| Post-Norm | Norm(X+F(X)) |
| MHA | 4d² (usual head width) |
| GQA | 2d*head_dim*(Hq+Hkv) |
| Standard FFN | 2df |
| SwiGLU | 3df |
| Embedding | Vd |
| Untied LM head | Vd |
| RMSNorm | d per norm |
| LayerNorm | 2d with scale and bias |
| Logits | H Eᵀ if tied |
| Cross entropy | -log p(target) |
| Weight bytes | parameters × bytes per parameter |
| KV bytes | 2*B*N*L*Hkv*head_dim*bytes |

Hypothetical V=128000,d=4096,N=32,Hq=32,Hkv=8,head=128,f=14336, no biases, untied: attention 41,943,040; FFN 176,160,768; norms 8,192 per block; block 218,112,000; total 8,028,164,096. FFN ≈70.22% of total. FP16 raw weights 16.06 GB (14.95 GiB); INT4 ideal 4.01 GB. At 16,384 tokens KV FP16 is 2 GiB per sequence; ten sequences need 20 GiB before runtime overhead.
