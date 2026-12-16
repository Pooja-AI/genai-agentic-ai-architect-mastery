# Day 06 — Self-attention and QKV
Self-attention contextualizes tokens: bank in a financial sentence and bank near a river start with the same token embedding if token IDs match, but acquire different hidden states. Q asks, K matches, V supplies information. These are conceptual roles, not guaranteed grammatical labels. Separate learned projections specialize matching and aggregation; Q=K=V=X is possible but less expressive. Parameters are shared across positions, generally not across layers.

## Pipeline
X → Q=XW_Q, K=XW_K, V=XW_V → optional RoPE on Q/K → scaled scores → mask → row softmax → weighted values → output projection. Residuals, normalization and FFN belong to the full block.

## Worked example
X=[[1,0,1],[0,1,1],[1,1,0]], WQ=[[1,0],[0,1],[1,1]], WK=[[1,1],[1,0],[0,1]], WV=[[1,0],[0,2],[1,1]]. Q=[[2,1],[1,2],[1,1]], K=[[1,2],[1,1],[2,1]], V=[[2,1],[1,3],[1,2]]. Scores=[[4,3,5],[5,3,4],[3,2,3]]. Divide by sqrt(2), apply row softmax and multiply by V. See executed notebook for exact numerical outputs. Scores can be asymmetric. A separate projection example x=[.2,.5,.8,.1], W=[[.1,.2],[.3,.4],[.5,.6],[.7,.8]] gives [.64,.80].

## Training
Next-token cross-entropy gradients flow through attention to QKV and output weights; optimizer updates parameters, not individual attention activations. No separate attention labels are normally needed. The optional PyTorch lab uses MSE only to demonstrate gradient flow.

## Shapes
For B=2,L=128,d=4096,H=32, head dimension=128. X=[2,128,4096]; single-head Q/K/V=[2,128,128]; scores=[2,128,128] (last axis is positions, not features). Combined heads=[2,32,128,128]; concatenate to [2,128,4096], then output projection. General scores=[B,Lq,Lk], output=[B,Lq,dv].

## Masks and positions
BERT-style bidirectional attention allows both sides; GPT-style causal attention allows current and earlier positions. Training remains parallel. RoPE rotates projected Q/K, normally not V; this lab uses adjacent pairs and no offsets. Cross-attention takes Q from a different source than K/V.

## Parameters and cache
Conventional MHA without bias has 4d² parameters per layer: 67,108,864 at d=4096; 32 layers give 2,147,483,648. FP16 weights per layer 128 MiB; FP32 256 MiB; ideal INT8 64 MiB and INT4 32 MiB excluding metadata. GQA/MQA change K/V sizes. KV cache stores past keys and values, not past queries; newest query attends to cached and new K/V. Raw FP16 cache for 32 layers, 4096 tokens, 32 KV heads, head dim 128, batch 1 is 2 GiB; eight KV heads gives 512 MiB. Runtime overhead excluded.
