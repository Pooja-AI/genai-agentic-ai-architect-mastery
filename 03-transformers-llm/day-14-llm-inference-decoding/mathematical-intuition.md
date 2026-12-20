# Day 14 — mathematical intuition

## 1. Vocabulary projection and stable softmax
Let h∈R^d and W_out∈R^(V×d). z=W_out h (+b when used). z has V scores. The full vocabulary head may share embedding weights. Probability p_i=exp(z_i−m)/Σ_j exp(z_j−m), m=max(z). For illustrative probability vector p=[.40,.30,.15,.10,.05], choose logits z=ln(p) to reproduce p exactly (up to rounding). Add any common constant without changing softmax. Max shift prevents overflow; all-masked logits must raise/handle explicitly.

## 2. Temperature calculations
p_i(τ)=p_i^(1/τ)/Σ_j p_j^(1/τ), equivalent to softmax(z/τ), with τ>0. For p=[.40,.30,.15,.10,.05]:
- τ=.5 → approximately [.561404,.315789,.078947,.035088,.008772].
- τ=1 → original vector.
- τ=2 → approximately [.300124,.259915,.183788,.150062,.106110].
As τ→0+, unique maximum gets almost all mass; τ→∞ approaches uniform over finite eligible logits. Shannon entropy H=-Σ p_i ln p_i in nats measures distribution spread, not correctness.

## 3. Top-K and Top-P
K=3 keeps .4,.3,.15 (mass .85), new probabilities [.470588,.352941,.176471,0,0].
p=.8: sorted cumulative [.4,.7,.85,.95,1], smallest prefix reaching .8 is 3. p=.7: prefix 2. At p=.9, peaked vector [.8,.1,.05,.03,.02] retains 2; uniform vector [.2,.2,.2,.2,.2] retains 5. Include threshold-crossing token, handle ties and numeric boundaries.
When combining K then P, compute P cumulative after K renormalization. Example K=3 then P=.8 on [.4,.3,.15,.1,.05]: first two normalized probabilities sum .823529, so P keeps two, unlike P alone.

## 4. Sequence likelihood and beam
P(y|x)=∏_t p(y_t|x,y_<t), score=Σ_t ln p(y_t|prefix).
Greedy A X: .6×.5=.30, log≈-1.203973. Beam width 2 B X: .4×.99=.396, log≈-.926341. Higher log score better. Beam finite width prunes paths, so no global guarantee. A common length-normalized score uses log P/L^α (negative numerator), α>0 may favor longer candidates relative to raw score. Different frameworks implement length/finished-beam policy differently; include EOS consistently.
 
## 5. Sampling
Given probabilities [.4,.3,.15,.1,.05], cumulative [.4,.7,.85,.95,1]. A uniform random draw u=.65 falls in second interval, choose token 1 (0-index). A seeded RNG makes a controlled local experiment reproducible with same implementation and inputs. Across 10,000 independent draws, relative frequencies approximate distribution; do not confuse one sampled token with deterministic argmax.

## 6. Repetition penalty
For repeat token score z and penalty r>1: z'=z/r if z>0 else r z. Example [2,-2,.5] previously used IDs [0,1], r=1.2 -> [1.6667,-2.4,.5]. Negative score multiplication decreases it rather than raises it. This is one common implementation, not all APIs.

## 7. Simple latency budget
TTFT=time from request to first output token; TPOT approximate time per output token after first (state what interval is measured). 100 output tokens, TTFT=200 ms, constant inter-token time=20 ms gives completion time ≈200+99×20=2,180 ms, ignoring extra overhead. Output cost/latency grows with generated tokens. Beam width B often increases concurrent hypotheses and KV/compute needs, not necessarily exactly B× elapsed time.
