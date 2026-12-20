# Enterprise architecture — domain-adapted Java remediation agent

## Business problem
A general LLM is good at explaining Java dependencies but inconsistent at selecting tools, producing structured plans and respecting approval boundaries. Advisory and repository contents change rapidly.

## Recommendation
- RAG or live vulnerability/dependency tools for evidence and up-to-date facts; do not teach hard-coded "safe version" claims into static weights.
- Prompt and schema-constrained output baseline first; fine-tune for observed behavior failure only.
- LoRA SFT on reviewed planning, tool-selection and recovery transcripts (not secrets or private code without explicit approved rights).
- Maven dependency graph/build/test, Git operations, and PR creation remain deterministic, least-privilege tools. The LLM may propose, but policy and validation decide execution.
- Keep a read-only analysis path, separate approval-gated write path, idempotency keys and audit logs.

```mermaid
flowchart LR
  A[Approved examples] --> B[Dedup, redact, validate and split]
  B --> C[Chat template and loss mask]
  D[Versioned base model] --> E[LoRA or QLoRA SFT]
  C --> E
  E --> F[Adapter registry]
  F --> G[Independent evaluation]
  G --> H{Release gate}
  H -->|Pass| I[Base + adapter serving]
  H -->|Fail| E
  I --> J[Agent orchestrator]
  J --> K[Retrieval and approved tools]
  K --> L[Policy, validation and approval]
  L --> M[Audit and feedback]
```

Illustrative gates (tune with business owners): held-out JSON parse/schema ≥99%, verified correct tool selection ≥95%, no critical unauthorized action in release test set, no material regression on general QA, cost/latency within budget. These are proposed targets, not claimed achieved results. Include adversarial prompt injection and failure tests, evaluate against baseline and disclose remaining risk. Never rely on model obedience alone.

| Serving design | Benefits | Considerations |
|---|---|---|
| Base plus runtime adapter | Share base across tasks/tenants; switch adapters | Ensure tenant authorization and adapter-version pairing, memory and batching |
| Merged dense model | Simplifies single-model inference | Separate artifact per task; storage/rollback; rounding |
| Quantized base plus adapter | Smaller base-storage footprint | Kernel/precision compatibility and quality regression tests |

Artifact registry: base model ID and immutable revision, adapter files and config, tokenizer/chat template, dataset hash/version, training code revision, metrics, approvals, privacy/license metadata. Monitor drift, action success, refusal/clarification, latency, cost, tool failures and human review. Protect data and registry with IAM, encryption, audit and isolation. Roll back by switching to verified adapter/base pair.
