# Mathematical intuition

## 1. Sequence log probability
For completion y=(y1,...,yT), logπ(y|x)=Σ_t logπ(yt|x,y<t). Token probabilities .8,.5,.25 yield P=.1 and logP=-2.302585. Sum log probs of completion target tokens only. Do not multiply raw probabilities for long sequences; underflow risk.

## 2. Pairwise reward modeling
σ(z)=1/(1+exp(-z)). P(chosen preferred)=σ(r_w-r_l); loss=-logσ(r_w-r_l). If r_w=2.0, r_l=.5, margin=1.5, P≈.817574, loss≈.201413. Derivative w.r.t. margin =σ(margin)-1≈-.182426. Adding same constant to both reward scores leaves loss unchanged.

## 3. Returns and advantages
G_t=Σ_{k≥0}γ^k r_(t+k). With rewards [0,0,1], γ=.9, returns [.81,.9,1]. If value estimate=.4 for first state, advantage estimate=.81-.4=.41. For GAE, δ_t=r_t+γV(s_(t+1))-V(s_t), A_t=Σ_l(γλ)^l δ_(t+l), respecting terminal boundaries. Critic predicts return; RM scores response.

## 4. KL regularization
KL(p||q)=Σ_i p_i ln(p_i/q_i). With p=[.7,.3], q=[.5,.5], KL≈.082283 nats. If reward for one response=1.2 and sampled log-ratio=.4, β=.1 yields an illustrative sample-adjusted reward 1.2-.1×.4=1.16. Sample log-ratios may be negative; KL expectation is nonnegative.

## 5. PPO clipping
ρ=exp(logπ_new(a|s)-logπ_old(a|s)); L_clip=min(ρA,clip(ρ,1-ε,1+ε)A). With ρ=1.4,A=2,ε=.2: min(2.8,2.4)=2.4. With ρ=.6,A=-2: min(-1.2,-1.6)=-1.6. Optimize by maximizing averaged surrogate (or minimizing negative). Clipping is not a hard trust-region guarantee. Distinguish frozen reference from old policy snapshot.

## 6. DPO worked example
Policy logps chosen=-2, rejected=-4; reference chosen=-3, rejected=-4.5.
Policy margin = 2; reference margin=1.5; difference=.5. β=.1 ⇒ z=.05.
L=-logσ(.05)=log(1+exp(-.05))≈.668460. 
∂L/∂margin = β(σ(z)-1)≈-.048750. If policy equals reference, loss≈.693147. 
The derivation uses optimal KL-regularized policy π*(y|x) ∝ π_ref(y|x) exp(r(x,y)/β). Then r=β log(π*/πref)+prompt constant. Subtracting rewards for a pair eliminates the constant. Plug into Bradley–Terry preference likelihood to get standard DPO. Reference must have support for scored outcomes.

## 7. GRPO toy
Rewards [1,0,.5,1.5] have mean .75 and population standard deviation ≈.559017. Relative advantages ≈[.447214,-1.341641,-.447214,1.341641]. This uses an illustrative population std and epsilon for stability. Advantages sum approximately zero. A group of equal rewards gives zero advantages and no relative reward signal; KL or other terms may still update the policy.

## 8. Task win rate
On held-out pairs, preference accuracy = fraction whose model preference margin has correct sign (ties need explicit convention). Do not confuse training reward/margin with human evaluation or actual end-to-end task completion. A/B tests need sample sizes, uncertainty and slice analysis.
