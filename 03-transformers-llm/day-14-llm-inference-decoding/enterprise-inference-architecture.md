# Enterprise decoding architecture — Java remediation agent

```mermaid
flowchart LR
  U[Request] --> G[Auth, rate limit, budget]
  G --> P[Prompt + retrieval or tool evidence]
  P --> T[Tokenizer and context validation]
  T --> M[Versioned causal LLM]
  M --> D[Generation policy / constraints]
  D --> S{Finish reason and schema valid?}
  S -->|No| R[Bounded repair or safe failure]
  S -->|Yes| V[Semantic policy and tool argument validation]
  V --> A[Approval gate for write operations]
  A --> X[Authorized tool execution]
  X --> O[Verified result and audit]
  D -.-> L[Metrics: TTFT, TPOT, length, cost]
  O -.-> L
```

Use separate generation profiles, chosen by application route not arbitrary user parameters:
| Task | Suggested pilot configuration (not production defaults) | Evaluation |
|---|---|---|
| Dependency diagnosis/JSON plan | Greedy + constrained schema; bounded output | Schema validity, correct dependency graph and evidence |
| Tool call | Greedy/low variance + schema; tool allowlist | Tool and argument correctness, authorization, execution result |
| Engineering explanation | Sample τ=.5–.7, p=.9 as pilot | Grounding, clarity, length, cost |
| Brainstorming | Sample τ=.8–1.0, p=.9–.95 as pilot | Diversity, relevance, safety |
| Translation | Beam search B=2–4 if supported and improves metric | Target quality vs latency |
| Code generation | Low variance or N candidates, tests and review | Compiles, test pass, correctness |

No decoding profile makes incorrect facts correct; RAG and current authorized tools provide evidence. A low-temperature hallucination is still a hallucination. JSON schema ensures structure only; validate dependency coordinates, target branch, permission scope and approval independently. Do not let streamed partial tool calls execute. Bound tokens, time, requests, beam width, retries and total agent steps. On length stop or invalid output, fail closed or run a bounded repair with fresh validation. Log model/tokenizer/template revisions, policy settings, seed if supported, stop reason, input/output tokens, latency and errors without exposing secrets. A/B compare test set, repeated seeds for sampling, P50/P95 latency and cost. Version profiles and rollback.

Example: user asks "Upgrade a vulnerable library and open a PR." Agent uses approved dependency discovery, current advisory evidence, build/test tools; model chooses proposed call and args. Policy checks authorization and correct target; workflow verifies build/test before write and requires approval. Never treat model decoding as an authorization mechanism.
