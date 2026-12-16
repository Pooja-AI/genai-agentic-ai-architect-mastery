# 50 interview revision questions
| # | Explain | Expected answer |
|---|---|---|
| 1 | Transformer block | Attention, FFN, norms and residuals |
| 2 | Attention vs FFN | Mix positions vs transform features |
| 3 | Depth | Number of blocks |
| 4 | Width | Hidden dimension |
| 5 | Intermediate width | FFN internal feature count |
| 6 | Weight sharing across blocks | Usually independent |
| 7 | Residual | X+F(X) |
| 8 | Gradient path | Identity contribution to Jacobian |
| 9 | Nonlinearity | Prevents linear collapse |
| 10 | ReLU | max(0,x) |
| 11 | GELU | x times Gaussian CDF |
| 12 | SiLU | x times sigmoid |
| 13 | SwiGLU | SiLU gate times up projection then down |
| 14 | Gate range | Not limited to zero and one |
| 15 | Standard FFN parameters | 2df without biases |
| 16 | SwiGLU parameters | 3df without biases |
| 17 | LayerNorm | Center and scale features |
| 18 | RMSNorm | Scale without centering |
| 19 | Gamma | Learned scale |
| 20 | Beta | Learned shift |
| 21 | Epsilon | Numerical stability |
| 22 | Batch independence | Norm uses individual token features |
| 23 | Pre-Norm | Normalize before sublayer |
| 24 | Post-Norm | Normalize after residual |
| 25 | Final norm | Normalize before LM head |
| 26 | LM head | Projects hidden states to vocabulary |
| 27 | Logits | Unnormalized scores |
| 28 | Vocabulary softmax | Distribution over token IDs |
| 29 | Attention softmax | Distribution over key positions |
| 30 | Weight tying | Reuse embedding weights |
| 31 | Embedding parameters | Vd |
| 32 | RoPE | Rotate projected Q/K |
| 33 | GQA | Share KV heads across query groups |
| 34 | Causal mask | Block future positions |
| 35 | KV cache | Runtime state, not parameters |
| 36 | Activations | Input-dependent runtime tensors |
| 37 | Cross entropy | Negative log target probability |
| 38 | AdamW | Optimizer with decoupled weight decay |
| 39 | Random model | Not trained for language |
| 40 | Context length | May affect learned position parameters |
| 41 | Quantization | Reduced precision; cache separately configured |
| 42 | Prefill | Process prompt |
| 43 | Decode | Incremental token generation |
| 44 | Tensor parallelism | Partition tensor operations |
| 45 | Pipeline parallelism | Partition layers |
| 46 | MoE | Route tokens to selected experts |
| 47 | Inference memory | Weights, KV, activations, workspace |
| 48 | Causal isolation | Future changes cannot affect earlier outputs |
| 49 | Model selection | Benchmark quality, latency, cost and tool success |
| 50 | FFN parameter share | Often majority; 70.22% in example |
