# Day 13 — 70-concept revision cheat sheet

| Concept | Definition/formula | Interview distinction |
|---|---|---|
| Alignment | Adapt model to desired behavior | Not guarantee of correctness |
| Pretraining | General next-token learning | No explicit user preference |
| SFT | Imitate desired responses | Can use PEFT or full tune |
| Preference data | Chosen/rejected same prompt | Relative not absolute |
| RLHF | Human feedback + RL | Classically separate RM then PPO |
| RLAIF | AI feedback | Validate quality |
| RLVR | Verifiable outcome rewards | Not necessarily human rating |
| DPO | Direct offline preference loss | No separate RM required |
| PPO | Clipped policy-gradient RL | On-policy rollout collection |
| GRPO | Group relative advantage | No separate original critic |
| Policy π | Action distribution | LLM next-token probabilities |
| State | Prompt + generated prefix | Context not weights |
| Action | Sample next token | Or whole response in bandit view |
| Transition | Append token | Episode terminates at stop/cap |
| Episode | One rollout | Can be variable length |
| Trajectory | State/action/reward sequence | Used for RL |
| Reward | Scalar signal | Not truth probability |
| Return | Discounted sum of rewards | G_t=Σγ^k r |
| Discount γ | Weight future rewards | Depends on horizon |
| Value V | Expected return from state | Not reward score |
| Q function | Expected return from action/state | Depends on policy |
| Advantage | Q−V estimate | Relative quality |
| Critic | Value estimator | Different from RM |
| Reward model | Learned scalar score | Surrogate proxy |
| Reference policy | Frozen base/SFT anchor | Not rollout snapshot |
| Old policy | Policy that generated rollout | Updated over iterations |
| On-policy | Samples from current/old policy | PPO reuses batch limited epochs |
| Offline pairs | Fixed reviewed data | Standard DPO |
| Sigmoid | 1/(1+e^-z) | Pair likelihood |
| Bradley–Terry | σ(rw−rl) | Offsets cancel |
| Pairwise loss | -logσ(rw−rl) | Stable softplus |
| Token logp | Log predicted token probability | Use causal conditioning |
| Sequence logp | Σ completion token logps | Exclude prompt and pad |
| KL | Σ p log(p/q) | Asymmetric nonnegative |
| Sample log ratio | log p(y)−log q(y) | May be negative |
| KL coefficient | β in reward−β KL | Trade-off, tune |
| Policy gradient | Advantage × gradient logπ | Maximize expected reward |
| PPO ratio | πnew/πold | Not πref |
| PPO clipping | min(ρA,clip(ρ)A) | Not hard trust region |
| GAE | Weighted TD residuals | λ bias/variance |
| DPO margin | Policy log odds − reference log odds | Not simply chosen likelihood |
| DPO loss | -logσ(β margin) | When equal ref → ln2 |
| DPO beta | KL derivation coefficient/logit scale | Not guarantee of drift |
| Implicit reward | βlog(π/πref)+C(x) | C cancels for pair |
| Reference caching | Precompute fixed reference logps | Match masks/versions |
| GRPO group score | Normalize group rewards | Equal rewards → no relative signal |
| Reward hacking | Exploit proxy | Measure real outcome |
| Overoptimization | Reward rises, quality falls | Stop by holdout |
| Sycophancy | Agree over truth | Test corrections |
| Length bias | Prefer long/short responses unfairly | Controlled pairs and slices |
| Position bias | Judge favors order | Randomize/blind |
| Inter-rater agreement | Reviewer consistency | Adjudicate ambiguity |
| Ties | No clear preferred response | Do not force labels |
| Data leakage | Train includes test families | Group split |
| Provenance | Source/rights/version | Redact sensitive data |
| Evaluator model | AI judge | Auxiliary not sole gate |
| Verification | Externally check outcome | Protect validator integrity |
| Preference win rate | Blind chosen preference frequency | Uncertainty and slices |
| Task success | Verified objective achieved | Not surrogate reward |
| Regression test | Detect degraded capabilities | Compare reference/base |
| Canary | Controlled gradual rollout | Monitor rollback signals |
| Adapter | PEFT trainable correction | DPO can use LoRA |
| Model registry | Version all training/eval artifacts | Reproducible release |
| Human approval | Independent execution gate | Not learned behavior |
| Least privilege | Scoped tools/credentials | Enforce in code |
| Sandbox | Constrain training rollouts | No real destructive writes |
| Audit log | Record authorized outcomes | Protect sensitive details |
| Grounded answer | Evidence-linked response | Preference alone no guarantee |
| Abstention | Clarify/decline when uncertain | Avoid over/under refusal |
| Stop criteria | Quality/safety gates | Not max reward only |

## Worked formulas
| Formula | Example |
|---|---|
| Sequence logp | ln(.8)+ln(.5)+ln(.25)=-2.302585 |
| Reward pair | r_w−r_l=1.5, σ=.817574, CE=.201413 |
| Return | [0,0,1], γ=.9 → [.81,.9,1] |
| KL | [.7,.3] vs [.5,.5] → .082283 |
| PPO positive A | ρ=1.4,A=2,ε=.2 → 2.4 |
| PPO negative A | ρ=.6,A=-2,ε=.2 → -1.6 |
| DPO | margins 2 and 1.5, β=.1 → .668460 |
| DPO equality | loss ln2=.693147 |
| GRPO | [1,0,.5,1.5] → [.4472,-1.3416,-.4472,1.3416] |
