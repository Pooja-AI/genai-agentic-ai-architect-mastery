# Mock assessment — 100 marks
Attempt before opening answers. Target ≥85. Use 40–50 minutes for full test.
| # | Question | Marks |
|---:|---|---:|
| 1 | Explain pretraining, SFT and preference alignment. | 6 |
| 2 | Map state/action/reward/episode to autoregressive LLM. | 6 |
| 3 | Distinguish reward model, critic, old and reference policies. | 8 |
| 4 | Compute pair probability and loss for r_w=2,r_l=.5. | 7 |
| 5 | Compute discounted returns for [0,0,1], γ=.9 and first advantage given V=.4. | 6 |
| 6 | Compute KL for p=[.7,.3], q=[.5,.5]; explain sampled log ratio. | 7 |
| 7 | Compute PPO objective at ratio 1.4, A=2, eps=.2 and ratio .6,A=-2. | 8 |
| 8 | Describe classical RLHF pipeline and reward hacking mitigation. | 7 |
| 9 | Derive DPO loss from implicit reward expression. | 8 |
| 10 | Compute DPO loss for policy [-2,-4], ref [-3,-4.5], beta=.1. | 7 |
| 11 | Compare DPO and PPO, including trade-offs. | 6 |
| 12 | Explain GRPO group advantages and identical rewards. | 6 |
| 13 | Distinguish RLAIF and RLVR. | 5 |
| 14 | Design preference data and held-out evaluation for enterprise use. | 6 |
| 15 | Design release and runtime authorization of a remediation agent. | 7 |
| | Total | 100 |

<details><summary>Answer key — reveal after attempting</summary>

1. Raw text next-token pretraining; SFT demonstrations; preference/reward optimization of response comparisons or outcomes.
2. State prompt+prefix, action token, transition append, reward scoring, episode ends at EOS/cap.
3. RM scores response, critic estimates expected return, old rollout policy for ratios, reference frozen SFT anchor.
4. Margin 1.5; sigmoid .817574, loss .201413.
5. [.81,.9,1]; first advantage .41.
6. KL .082283; individual log-ratio may be negative; expectation under p nonnegative.
7. 2.4 and -1.6.
8. SFT → candidate ranking → RM → rollouts/score/reference KL/advantage/PPO → independent evaluate; verify rewards, adversarial checks and task metrics.
9. r=βlog(π/πref)+prompt constant; subtraction cancels constant, plug into pairwise logistic loss.
10. Margins 2,1.5; logit .05; loss .668460.
11. DPO fixed pairs, no separate RM/online sampling; PPO reward-based online exploration, more infrastructure and reward risk.
12. Subtract group mean and divide by std+epsilon, no relative signal for equal rewards; original GRPO no critic.
13. AI feedback vs externally verifiable reward; orthogonal to optimization algorithm.
14. Authorized representative prompts, rubrics, judge disagreement, order randomization, grouped split, private-data handling, blind human/task/safety/regression metrics.
15. Registry, independent release and canary, verified tool policies, least privilege, approval, audit, rollback, sandboxed RL.
</details>
