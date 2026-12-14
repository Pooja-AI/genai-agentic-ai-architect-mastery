# Day 05 — Attention from scratch
## Motivation
RNN encoder-decoder models compress the source into a fixed context vector. Attention lets the decoder construct a different weighted combination of encoder states at each step. In “the animal did not cross the street because it was too tired”, context helps resolve “it”. Attention weights alone do not establish causal explanations.
## Query, key, value
Query requests information; key is used for matching; value carries information to aggregate. Scores are unnormalized; softmax converts scores to weights; weights multiply values. Soft attention combines multiple values; hard attention selects discretely.
## Worked example
q=[1,2], K=[[1,0],[0,1],[1,1]], V=[[10,0],[0,10],[10,10]]. Scores=[1,2,3]; softmax=[.09003,.24473,.66524]; output=[7.55272,9.09969]. The output is not merely the highest-scoring value.
## Scaling and shapes
Q=[Lq,dk], K=[Lk,dk], V=[Lk,dv]. Scores and weights=[Lq,Lk]; output=[Lq,dv]. Q and K dimensions match, K and V lengths match. Divide scores by sqrt(dk), not full model dimension. Under independent zero-mean unit-variance components, dot-product variance is dk, scaled variance is 1. Large logits can saturate softmax.
## Attention variants
Bahdanau: learned nonlinear score va^T tanh(Wq q + Wk k + b). Luong dot: q^T k; general: q^T Wa k. Transformer: scaled dot product. Self-attention derives Q,K,V from the same sequence; cross-attention derives Q from another source. Projection matrices are parameters; Q,K,V and weights are dynamic activations.
## Masks and complexity
Causal masks exclude future keys; padding masks exclude padding. Apply masks before softmax. Fully masked rows need explicit handling. Dense attention arithmetic is O(Lq Lk (dk+dv)); self-attention with equal dimensions is O(L²d). A materialized FP32 score matrix for one head at L=4096 occupies 64 MiB; at 32768 it occupies 4 GiB. FlashAttention avoids materializing the full matrix in high-bandwidth memory, not quadratic arithmetic.
