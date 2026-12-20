# Day 13 — Alignment from fundamentals to architecture

## 1. Why alignment matters
Pretraining learns a distribution over text, not a guarantee that the model follows user intent. SFT teaches desired response patterns from demonstrations, but a single reference answer rarely specifies all desirable behavior. Preference/reward post-training can prefer truthful, helpful, safe, task-appropriate responses and discourage poor ones. No learned alignment procedure guarantees truth, security, or policy compliance.

A model that can explain vulnerability remediation may still hallucinate a fixed version, select the wrong tool, execute without approval, or fail to acknowledge uncertainty. Ask qualified reviewers which of two responses is better, and record why. Reward correctness, evidence, appropriate abstention, tool correctness and authorization—not generic agreement or maximum verbosity.

| Stage | Data/signal | Result |
|---|---|---|
| Pretraining | Raw text, next-token CE | Base model |
| SFT | Prompt + desired response, next-token CE | Instruction-following model |
| Preference reward modeling | Prompt + ranked responses | Reward model |
| PPO-style RLHF | On-policy samples scored by learned reward + constraints | Aligned policy |
| DPO | Fixed prompt/chosen/rejected examples, reference-relative objective | Aligned policy |
| GRPO | Groups of on-policy completions, rewards and relative advantages | Policy update without separate learned critic in original method |
| Inference | Prompt and context | Generated response, normally no weight update |

RLHF = reinforcement learning from human feedback. In the classical InstructGPT recipe, demonstrations were used for SFT, then response rankings for reward modeling, then RL fine-tuning; not every modern model follows exactly this pipeline. DPO is preference optimization from human or other valid preferences, but is not the conventional online reward-model-plus-PPO algorithm.

## 2. RL foundations for an LLM
An agent observes state s, chooses action a using policy π(a|s), transitions and receives a reward. A trajectory is sequence of states, actions and rewards. Return is discounted future reward; value V(s) predicts expected return; Q(s,a) predicts expected return for an action; advantage A(s,a)=Q(s,a)-V(s). Advantage can be negative.

For a language model, state is prompt plus generated prefix, action is a token, transition appends it; episode ends on stop or token cap. A response-level reward may be given at completion, and per-token penalties/rewards may also be applied. A simpler contextual-bandit view treats the whole completion as one action for a given prompt. Our toys use small discrete response choices and are not full autoregressive RL.

Policy optimization changes token probabilities through gradients. The REINFORCE intuition is to increase log probability for actions with positive estimated return/advantage and decrease it for negative advantage. PPO uses a surrogate objective to manage policy updates. A reference policy is an immutable anchor, often the SFT model. An old policy is a rollout-time snapshot used for PPO ratios; it changes over iterations. A value model/critic estimates future return; reward model scores outcomes. These are distinct roles even if parameters/components are shared in implementations.

## 3. Classical RLHF pipeline (PPO example)
1. Collect approved diverse prompts and expert demonstrations. Train SFT.
2. Generate multiple candidate responses for each prompt.
3. Reviewers rank candidates against a clear rubric. Store prompt/chosen/rejected pairs, provenance, confidence, rationale and disagreement.
4. Train a reward model (RM) to assign higher scalar score to chosen. For pair scores r_w, r_l, minimize -log sigmoid(r_w-r_l), a Bradley–Terry style pairwise likelihood.
5. Start policy from SFT; keep frozen reference. Collect rollouts from current/old policy for prompts.
6. Score generated outputs with RM (or combine valid rewards); regularize drift relative to reference, estimate returns/advantages with critic, optimize policy via PPO and train critic.
7. Re-sample, evaluate held-out, monitor reward/KL, diversity, length, safety and task success. Stop at validated quality, not maximum learned reward.
8. Publish policy checkpoint or adapter with registry metadata, evaluation and rollback.

A reward score is a learned preference signal, not a truth probability or calibrated safety measure. Pair labels encode relative comparisons; the absolute score offset is not identified from differences. Label quality, representativeness and rubric consistency matter.

## 4. PPO: proximal policy optimization
PPO uses rollouts from an old policy and permits optimization on sampled data over limited minibatch epochs. The clipped surrogate uses a probability ratio ρ=πθ(a|s)/πold(a|s), with advantage A. Maximize min(ρA, clip(ρ,1-ε,1+ε)A). For positive A it caps incentive to raise probability beyond the upper clip boundary; for negative A it caps incentive to lower probability beyond the lower boundary. It does not impose a strict hard bound on all policy changes. In practice there may be critic loss, entropy terms, GAE advantages, KL against frozen SFT, reward normalization and other controls. PPO clipping and a reference KL penalty are different controls.

Useful conceptual RLHF objective: maximize expected reward minus β KL(πθ || πref). For completions, log ratio is sequence log-prob difference; sampled log ratios estimate KL in expectation under the current policy, and individual samples can be negative. Exact discrete KL is nonnegative. KL reduces drift but does not prevent every regression. Reward scale and β interact; tune with evaluation.

## 5. DPO: Direct Preference Optimization
DPO fits a policy directly on preference pairs using a reference-relative log-probability margin. It avoids the need for a separately trained reward model and on-policy sampling in the standard offline training procedure. The reference typically starts as the SFT policy and stays frozen. For each common prompt, compute chosen/rejected completion log-probabilities under policy and reference; sum the target token log-probabilities (not prompt tokens) and optimize logistic preference loss. Training may update all weights or a LoRA adapter.

DPO loss = -log sigmoid(β[(logπθ(yw|x)-logπθ(yl|x)) - (logπref(yw|x)-logπref(yl|x))]).
The expression compares **relative margins**, not merely the absolute chosen probability. If the policy equals reference, margin=0 and per-pair loss=ln2≈0.6931. The gradient encourages greater chosen-vs-rejected log odds than the reference on that pair. It does not guarantee the chosen absolute probability increases for every training sample in a real coupled network. Standard DPO uses summed completion log probs; length effects and dataset design need scrutiny. β comes from the KL-constrained derivation; larger β corresponds to stronger KL regularization in that theoretical objective, while its practical effect also depends on the fixed dataset, gradient scale and optimizer.

DPO derives from a reward-maximization view with KL regularization, reparameterizing implicit reward as β log(πθ/πref) plus a prompt-dependent constant that cancels in comparisons. It is a logistic classification-style loss on preferences, not online PPO. Reference log probs may be precomputed when reference, tokenizer, data and masks are fixed.

## 6. GRPO, RLAIF and verifiable rewards
GRPO (introduced in DeepSeekMath) samples a group of completions for one prompt, uses relative rewards to estimate advantages, and removes the separate learned value critic from the original approach. A simplified group advantage is (R_i-mean(R))/(std(R)+ε). Usually combine with policy ratio/clipping and reference KL per algorithm. If all rewards are equal, normalized relative advantages are zero; diverse samples and informative rewards matter. Rollout generation still costs compute; no critic does not mean no reward source.

RLAIF uses AI-generated feedback/preferences (often grounded in rules or expert review). RL with verifiable rewards (RLVR) uses externally checkable outcomes, e.g. unit tests on sandboxed code, exact mathematical answers or constrained structured checks. Verifiable rewards are not the same thing as human preferences. GRPO is an optimization algorithm and can use different reward types. DPO can also train on AI preferences; neither term implies a particular provider or guarantee of reasoning.

## 7. Dataset design and risks
- Select representative prompts and comparable candidate responses, annotate with task-specific, safety-aware rubrics; allow ties/uncertain labels and adjudication rather than forcing random preference.
- Split by prompt families/repository/task before augmentation; avoid benchmark leakage, duplicate near-identical pairs, sensitive or unapproved data.
- Avoid superficial shortcuts: length bias, style bias, position/order effects, evaluator bias, sycophancy, reward hacking, over-refusal, under-refusal. Randomize candidate order during review, measure inter-rater agreement, sample hard cases.
- Verify chat templates, EOS, completion masking, truncation, and same prompt/reference tokenizer. Prompt-only likelihood is excluded from completion score.
- Track task success on gold holdout, reference-relative wins, general capabilities, hallucination/factual grounding, adversarial robustness and unsafe action attempts; measure actual tool execution outcomes independently.
- Gate and canary releases; monitor drift and rollback. Human/AI preference alignment is not access control. Production tools require independent policy, sandboxing, scope, validation, human approval where relevant and audit.
