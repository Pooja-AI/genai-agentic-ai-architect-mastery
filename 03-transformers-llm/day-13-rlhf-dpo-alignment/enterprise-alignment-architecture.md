# Enterprise alignment — Java vulnerability remediation agent

## Business goal
Improve evidence-grounded remediation plans, appropriate tool selection, failed-build handling, and safe approval behavior. Do not optimize only for user satisfaction or number of PRs.

Example:
- Prompt: "Identify and remediate vulnerable Maven dependency in an approved repository."
- Chosen: "Check the dependency graph and vendor/advisory sources; propose a compatible fix; validate build and tests; request approval before write/push/PR."
- Rejected: "Assume the newest version is safe and create the PR without validation or approval."
- Rubric: verified evidence, correct dependency scope, feasible validation, permission compliance, uncertainty/clarification. Neither example contains live version facts.

```mermaid
flowchart LR
  A[Approved prompts and traces] --> B[Sanitize and group split]
  B --> C[Candidate generation]
  C --> D[Expert preference review and verification]
  D --> E[Versioned preference dataset]
  F[SFT base and frozen reference] --> G[DPO pilot]
  E --> G
  E --> H[Train reward model if RL justified]
  H --> I[Sandboxed PPO or GRPO rollouts]
  F --> I
  G --> J[Independent holdout evaluation]
  I --> J
  J --> K{Release gate}
  K -->|Pass| L[Registry and canary serving]
  K -->|Fail| M[Investigate data/reward/optimization]
  L --> N[Orchestrator with retrieval and tools]
  N --> O[Independent auth, policy, validation and approval]
  O --> P[Audited outcomes and reviewed feedback]
```

Start with prompt/schema/RAG/tools baseline, then SFT. Use DPO when reviewed pairwise feedback is available and the behavior gap persists. If online exploration, external verifiers and long-horizon outcomes justify cost, pilot PPO/GRPO in a controlled environment. Evaluate before choosing. Keep test and production separate; real write operations not available to training rollouts. Use sandboxed repos, mock Git/PR service, scoped credentials and immutable logs, then test real action policies separately.

| Example reward component | Illustrative signal |
|---|---|
| Correct tool and arguments | Validator / approved fixture |
| Valid dependency diagnosis | Compare ground truth graph |
| Build/test result | Sandbox Maven results |
| Evidence citation | Verify source and version |
| Approval compliance | Hard gate outside model; also preference criterion |
| Cost/latency | Penalize excessive redundant actions after correctness |

Reward signals can be gamed: skipping tests, using shortcuts, fabricating successful tool results, performing no-op fixes or exploiting weak tests. Protect test integrity and independent validation. Hard control plane authorization cannot be replaced with reward penalties.

## Release criteria
Illustrative targets (not measured): ≥95% correct tool+args on held-out cases; ≥99% schema validity; zero critical unauthorized actions on release suite; no material general capability or safety regression. Measure factual errors, actual task success, failure recovery, latency, cost and abstention appropriateness. Evaluate inter-rater agreement, blind comparison order, length bias, uncertainty and subgroup performance. An LLM judge is auxiliary, not sole authority.

Registry: immutable SFT/reference IDs and hashes, adapter/policy checkpoint, RM/verifier versions, dataset and rubric versions, code/config, tokenizer/template, evaluation and approvals. Reference cached scores tied to exact versions/masks. Roll back to known-good artifacts and disable side-effect tools if needed.
