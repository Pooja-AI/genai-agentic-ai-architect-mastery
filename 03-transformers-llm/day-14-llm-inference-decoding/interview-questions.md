# Day 14 — 50 interview questions
| # | Question | Interview-ready answer |
|---:|---|---|
| 1 | What is LLM inference? | Compute output using learned model weights, usually fixed; no optimizer update. |
| 2 | What is decoding? | Select next tokens or candidate sequences from conditional model scores. |
| 3 | Does LLM search its training corpus? | No, ordinary inference uses learned weights and context; retrieval is external if added. |
| 4 | How is one token generated? | Tokenize prefix, embed, run layers, project last valid hidden vector to vocab logits, select ID, append. |
| 5 | Vocabulary vs parameters? | Vocabulary IDs are discrete symbols; parameters are learned numerical weights. |
| 6 | What is logit? | Unnormalized real score before probability normalization. |
| 7 | Output projection shape? | For width d and vocab V, weight [V,d], logits [V] per position. |
| 8 | Logits vs probability? | Softmax normalizes logits over eligible tokens; probability sums to one. |
| 9 | Why subtract max? | Numerical stability, without changing softmax distribution. |
| 10 | What if all logits masked? | Invalid distribution; handle explicit error/safe failure, never silently bypass constraint. |
| 11 | Prefill vs decode? | Prefill processes prompt and often builds KV; decode generates incrementally using context/caches. |
| 12 | Why autoregressive? | Every new token depends on previous selected tokens. |
| 13 | Training vs inference sequence? | Teacher-forced training predicts positions in parallel; generation conditions on own outputs. |
| 14 | Why sum log probs? | Sequence likelihood product underflows; sum log probabilities is equivalent for ranking. |
| 15 | Greedy decoding? | Choose largest conditional score each step. |
| 16 | Is greedy global optimum? | No, a locally best token can lead to worse sequence likelihood. |
| 17 | What is beam search? | Keep top B partial hypotheses while expanding and scoring candidates. |
| 18 | Beam width 1? | Similar to greedy with same scoring/termination/ties. |
| 19 | Will beam find best sequence always? | No, finite-width pruning can discard optimal path. |
| 20 | Why beam memory larger? | Multiple active hypotheses and associated cache/state, implementation-dependent sharing. |
| 21 | Why length penalty? | Raw cumulative log likelihood can favor shorter hypotheses; adjust score to trade output length. |
| 22 | What is sampling? | Random categorical draw from effective next-token distribution. |
| 23 | Temperature formula? | softmax(z/τ), τ>0. |
| 24 | Effect of low temperature? | Sharper distribution, fewer diverse outcomes under sampling. |
| 25 | Effect of high temperature? | Flatter distribution over eligible tokens; potentially diverse or low quality. |
| 26 | Is temperature=0 valid mathematically? | No division by zero; use greedy flag, APIs vary. |
| 27 | Does temperature change greedy? | Positive scaling preserves order, so argmax same unless ties/numerical/other transforms. |
| 28 | What is Top-K? | Retain K highest scoring tokens and renormalize, then sample. |
| 29 | What is Top-P? | Retain smallest sorted prefix reaching p cumulative mass, include crossing token, renormalize. |
| 30 | Top-K vs Top-P? | Fixed candidate count vs dynamic probability mass. |
| 31 | Top-P=.8 guarantees exact .8 retained mass? | No, threshold crossing usually exceeds .8. |
| 32 | For [.4,.3,.15,.1,.05], p=.8? | First 3, mass .85, normalized [.470588,.352941,.176471]. |
| 33 | Combine K and P? | Possible, but order matters because K changes normalized mass used by P. |
| 34 | Top-K=1? | Only highest token remains; behaves like greedy with matching ties. |
| 35 | Entropy? | H=-Σ p ln p; spread of distribution, not factual confidence. |
| 36 | Repetition penalty? | History-aware logit adjustment; sign-aware method reduces previously used token scores. |
| 37 | Frequency vs presence penalties? | Frequency typically uses count, presence whether seen; API-specific. |
| 38 | What is no-repeat n-gram? | Hard block of repeating an n-gram; can overconstrain. |
| 39 | What is EOS? | Special token indicating end; stop if configured. |
| 40 | Stop strings vs EOS? | Decoded substring(s) can span tokens; stop handling differs from EOS ID. |
| 41 | max_new_tokens vs max_length? | Output budget vs often total prompt+output for decoder-only; check API. |
| 42 | What is finish reason? | Indicates why generation stopped (EOS, length, stop, error etc. depending API). |
| 43 | Constrained decoding? | Restrict allowed continuation tokens to grammar/schema; validate semantics separately. |
| 44 | Can low temperature eliminate hallucinations? | No; makes sampling less random, not evidence verification. |
| 45 | Seed guarantees exact reproducibility across platforms? | No; same RNG/setup helps, backend/precision/batching/model may differ. |
| 46 | What is TTFT and TPOT? | Request to first output token; subsequent per-token timing, define measurement convention. |
| 47 | How control token cost? | Context/output limits, stop conditions, routing, avoid unnecessary verbosity and retries. |
| 48 | Best profile for agent tools? | Start greedy/low variance plus schema; independent validation, authorization and approval. |
| 49 | When use beam vs sampling? | Structured target translation may benefit from beam; creative/open text often sampling; evaluate. |
| 50 | How choose enterprise decoding policy? | Pilot task-specific profiles; compare accuracy/grounding/schema/task success, latency/cost and multiple seeds, version and monitor. |
