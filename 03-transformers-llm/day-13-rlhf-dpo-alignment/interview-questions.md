# 50 interview questions — model alignment
| # | Question | Interview-ready answer |
|---:|---|---|
| 1 | What is alignment? | Improve model behavior relative to intended human/task values and constraints; not a guarantee of truth or safety. |
| 2 | Why pretraining insufficient? | Next-token prediction learns text distribution, not necessarily instruction adherence and preferences. |
| 3 | SFT vs alignment? | SFT imitates desired demonstrations; later preference/reward techniques learn distinctions between alternatives. |
| 4 | What is RLHF? | RL from human feedback, commonly preferences used to train a reward model for policy optimization. |
| 5 | Classical InstructGPT stages? | Demonstrations and SFT, human-ranked responses and reward modeling, RL policy fine-tuning. |
| 6 | What is a policy? | Probability distribution over actions given state; for LLM, next-token distribution conditional on prefix. |
| 7 | State and action in autoregressive RL? | Prompt plus prefix; chosen next token; append token until termination. |
| 8 | What is reward? | Scalar evaluation signal, possibly at completion; not inherently a calibrated probability or truth. |
| 9 | Return vs reward? | Return aggregates current and future rewards, potentially discounted. |
| 10 | Value vs reward? | Value estimates expected future return from state; reward is observed score. |
| 11 | Q vs V? | Q estimates return given state and action; V estimates state return under policy. |
| 12 | Advantage? | Q−V, or an estimator of relative action quality; can be negative. |
| 13 | Reward model vs critic? | RM scores candidate outcomes; critic estimates expected return for policy updates. |
| 14 | Reference vs old policy? | Reference is frozen alignment anchor; old policy snapshot generated PPO rollouts. |
| 15 | What is a rollout? | Token/action trajectory sampled from policy, then evaluated for reward/advantages. |
| 16 | What is chosen/rejected data? | Same prompt, preferred and less-preferred response, with rubric and provenance. |
| 17 | Pairwise reward loss? | -log sigmoid(r_chosen−r_rejected), Bradley–Terry style. |
| 18 | Why reward offset unidentified? | Pairwise differences unchanged by adding same offset to both scores. |
| 19 | How handle ties? | Explicit tie/uncertain label or adjudication; don't force arbitrary preferences. |
| 20 | Why KL penalty? | Controls policy drift from reference while improving reward; does not guarantee safety. |
| 21 | What is KL(p||q)? | Σ p log(p/q); nonnegative for proper distributions, asymmetric. |
| 22 | Can sampled log ratio be negative? | Yes; its expectation under p is KL, which is nonnegative. |
| 23 | Policy gradient intuition? | Encourage actions with positive advantage, discourage negative ones via log-prob gradients. |
| 24 | What is PPO? | Policy gradient method using clipped surrogate and rollout data, often critic/advantage estimates. |
| 25 | PPO ratio? | π_new(a|s)/π_old(a|s)=exp(logp_new−logp_old). |
| 26 | PPO clipping for positive advantage? | Caps incentive to increase selected action probability past upper boundary. |
| 27 | PPO clipping for negative advantage? | Caps incentive to decrease selected action probability past lower boundary. |
| 28 | Does PPO enforce strict trust region? | No, clipping modifies surrogate incentives; other states/updates can still drift. |
| 29 | What is GAE? | Discounted weighted TD residuals for advantage estimates; λ balances bias/variance. |
| 30 | What is DPO? | Offline preference optimization directly training policy from chosen/rejected pairs relative to a reference. |
| 31 | DPO formula? | -logσ(β[(logπw−logπl)−(logπrefw−logπrefl)]). |
| 32 | DPO when policy equals reference? | Margin zero; loss ln2≈.6931. |
| 33 | Does DPO require a separate RM? | Standard DPO does not; derived from KL-regularized implicit reward. |
| 34 | Does standard DPO require rollouts during training? | No; it consumes fixed preference pairs, unlike online PPO. |
| 35 | Meaning of DPO beta? | KL coefficient in derivation and logit scaling in loss; tune empirically, no hard KL guarantee. |
| 36 | Sequence log probability? | Sum conditional token log probabilities for completion under prompt; mask prompt/pad. |
| 37 | DPO length bias? | Standard sums depend on completion length; use controlled pairs, inspect length/slices, evaluate. |
| 38 | DPO and LoRA together? | Yes, optimize LoRA parameters using DPO objective, keep reference fixed. |
| 39 | Precompute reference logps? | Yes if fixed reference, exact tokenizer/template, data and masks; version cached values. |
| 40 | What is GRPO? | Group-based relative advantage RL update; original method removes standalone learned critic, still needs reward and rollouts. |
| 41 | Group advantages all equal? | Centered advantages zero; other terms can still contribute. |
| 42 | What is RLAIF? | Reinforcement learning with AI-generated feedback; validate against humans/rules. |
| 43 | What is RLVR? | RL using objectively checkable reward, e.g. sandbox unit tests; verify reward integrity. |
| 44 | Reward hacking? | Optimize proxy while violating intended outcome; audit adversarial cases and true task metrics. |
| 45 | What is sycophancy? | Model agrees with user despite evidence; include counterexamples and evaluate factuality. |
| 46 | DPO vs PPO selection? | Offline reviewed pairs and simpler train path favor DPO; online reward/long-horizon exploration may warrant RL. |
| 47 | How evaluate alignment? | Blind held-out prefs, task success, safety, factuality, calibration, diversity, regressions, cost and uncertainty. |
| 48 | Can alignment enforce action security? | No. Separate authorization, validation, sandbox and human approval are mandatory for risky actions. |
| 49 | What registry items? | Immutable policy/reference, adapter, tokenizer, dataset/rubric, RM/verifier, code/config, evaluation and approvals. |
| 50 | Alignment of Java remediation agent? | Prefer evidence and validated tool plans; DPO pilot over reviewed pairs; sandbox verifier RL if justified; independent execution gates. |
