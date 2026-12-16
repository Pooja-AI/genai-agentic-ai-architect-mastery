# Revision cheat sheet
| Concept | Key takeaway |
|---|---|
| Transformer block | Attention, FFN, norms and residuals |
| Attention vs FFN | Mix positions vs transform features |
| Depth | Number of blocks |
| Width | Hidden dimension |
| Intermediate width | FFN internal feature count |
| Weight sharing across blocks | Usually independent |
| Residual | X+F(X) |
| Gradient path | Identity contribution to Jacobian |
| Nonlinearity | Prevents linear collapse |
| ReLU | max(0,x) |
| GELU | x times Gaussian CDF |
| SiLU | x times sigmoid |
| SwiGLU | SiLU gate times up projection then down |
| Gate range | Not limited to zero and one |
| Standard FFN parameters | 2df without biases |
| SwiGLU parameters | 3df without biases |
| LayerNorm | Center and scale features |
| RMSNorm | Scale without centering |
| Gamma | Learned scale |
| Beta | Learned shift |
| Epsilon | Numerical stability |
| Batch independence | Norm uses individual token features |
| Pre-Norm | Normalize before sublayer |
| Post-Norm | Normalize after residual |
| Final norm | Normalize before LM head |
| LM head | Projects hidden states to vocabulary |
| Logits | Unnormalized scores |
| Vocabulary softmax | Distribution over token IDs |
| Attention softmax | Distribution over key positions |
| Weight tying | Reuse embedding weights |
| Embedding parameters | Vd |
| RoPE | Rotate projected Q/K |
| GQA | Share KV heads across query groups |
| Causal mask | Block future positions |
| KV cache | Runtime state, not parameters |
| Activations | Input-dependent runtime tensors |
| Cross entropy | Negative log target probability |
| AdamW | Optimizer with decoupled weight decay |
| Random model | Not trained for language |
| Context length | May affect learned position parameters |
| Quantization | Reduced precision; cache separately configured |
| Prefill | Process prompt |
| Decode | Incremental token generation |
| Tensor parallelism | Partition tensor operations |
| Pipeline parallelism | Partition layers |
| MoE | Route tokens to selected experts |
| Inference memory | Weights, KV, activations, workspace |
| Causal isolation | Future changes cannot affect earlier outputs |
| Model selection | Benchmark quality, latency, cost and tool success |
| FFN parameter share | Often majority; 70.22% in example |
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

## Traps
Attention is not always the largest parameter group; FFN does not mix positions; SiLU is not SwiGLU; RMSNorm does not center; residuals do not guarantee stable gradients; logits are not probabilities; weight tying is optional; KV cache is not a parameter; weight quantization does not automatically quantize cache; random GPT is not a trained model.
