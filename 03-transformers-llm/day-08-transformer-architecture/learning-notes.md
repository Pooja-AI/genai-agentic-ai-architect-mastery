# Day 08 — Complete Transformer Architecture
## From text to prediction
Tokenizer → token IDs → embeddings → positional information → repeated Transformer blocks → final normalization → vocabulary logits → token selection. A modern Llama-style block uses pre-RMSNorm, QKV projections, RoPE on Q/K, causal GQA, output projection, residual addition, pre-RMSNorm, SwiGLU and another residual addition. The educational MiniGPT below instead uses learned absolute positions and MHA; it is not a replica of Llama.
## Residual stream
Y = X + F(X); Jacobian = I + J_F. The identity path helps gradients but does not guarantee stability. Example [0.2,0.5,0.8] + [0.1,-0.2,0.4] = [0.3,0.3,1.2].
## FFN and activation
Attention mixes positions; standard FFN transforms features independently at each position using shared weights. Up projection d→f, activation, down projection f→d. Without nonlinearity two linear maps collapse into one. ReLU=max(0,x); GELU=xΦ(x); SiLU=x sigmoid(x). SwiGLU uses SiLU(XWgate) * (XWup), then Wdown. Gates are not bounded to [0,1]. Bias-free standard FFN has 2df parameters; SwiGLU has 3df. Matching a standard 4d FFN budget gives f≈8d/3 for SwiGLU.
## Normalization
LayerNorm subtracts feature mean and divides by sqrt(variance+epsilon), then applies gamma and beta. For [1,2,3,4], mean=2.5, variance=1.25, normalized≈[-1.3416,-0.4472,0.4472,1.3416]. RMSNorm divides by sqrt(mean(x²)+epsilon), with learned scale; output≈[0.3651,0.7303,1.0954,1.4606]. Neither needs batch statistics. Learned affine parameters can change output statistics. Pre-Norm: X+F(Norm(X)); Post-Norm: Norm(X+F(X)). Pre-Norm often aids deep optimization.
## Output and training
Blocks generally have separate weights but preserve hidden width. LM head maps [B,L,d] to [B,L,V]. Logits are not probabilities. Attention softmax normalizes key positions; vocabulary softmax normalizes token IDs. Weight tying reuses embedding E for output H Eᵀ. Training uses shifted targets and cross entropy on raw logits; generation uses last-position logits. Random weights do not produce meaningful language.
## Architecture and deployment
Original Transformer: encoder-decoder, sinusoidal positions, MHA, ReLU, post-LayerNorm. Modern Llama-style: decoder-only, RoPE, GQA or MHA, SwiGLU, pre-RMSNorm. Model weights, activations, KV cache and workspace are distinct. Quantizing weights does not automatically quantize KV cache. Evaluate task quality, tool success, TTFT, inter-token latency, throughput, concurrency and cost per successful task.
