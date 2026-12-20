# Day 14 — 70-concept revision cheat sheet

| Concept | Definition/formula | Interview distinction |
|---|---|---|
| Inference | Fixed weights, compute activations | No optimizer step |
| Decoding | Select output tokens | Does not train model |
| Prompt | Input context | Not training corpus |
| Tokenizer | Text → IDs | Model-specific splits |
| Vocabulary | Discrete token IDs | Not parameter count |
| Embedding | ID → vector | Lookup from learned matrix |
| Position signal | Encode/order positions | Mechanism differs |
| Hidden state | Contextual vector | Input to vocabulary head |
| Vocabulary head | Project d→V logits | May tie embedding |
| Logit | Unnormalized score | Not probability |
| Softmax | exp normalized scores | Subtract max |
| Log-softmax | Log probabilities | Stable sequence scoring |
| Argmax | Index of highest score | Tie policy matters |
| Prefill | Process prompt | May build KV cache |
| Decode | Generate next token incrementally | Autoregressive dependency |
| Causal mask | No future context | Next-token prediction |
| Teacher forcing | Ground-truth prefix during training | Different from sampled prefix |
| Token probability | p(id|context) | Not factual confidence |
| Sequence probability | Product conditional probs | Use log sum |
| Categorical sampling | Draw from distribution | Not argmax |
| Greedy | Pick maximum each step | Local optimum |
| Beam search | Retain B hypotheses | Approximate search |
| Beam width | Number of candidates | Compute/cache trade-off |
| Beam score | Cumulative log likelihood | Heuristic normalization varies |
| Length penalty | Adjust by length | Can change ranking |
| Finished beam | EOS hypothesis | Policy differs by backend |
| Temperature | softmax(z/T) | T>0 |
| Low T | Sharp distribution | Not safety guarantee |
| High T | Flat distribution | May reduce coherence |
| T=1 | Original softmax | Other controls may transform |
| T=0 | Invalid division | API may map to greedy |
| Top-K | Highest K tokens | Fixed count |
| K=1 | Only maximal token | Greedy-like |
| Top-P | Smallest prefix reaching mass p | Include crossing token |
| Nucleus mass | May exceed threshold | Renormalize |
| Order of controls | K then P changes candidate set | Backend-specific |
| Min-P | Relative-to-max probability threshold | Not same as nucleus |
| Typical sampling | Select information content near entropy | Alternative |
| Contrastive search | Trade confidence and degeneration | Different algorithm |
| Renormalization | Divide by remaining mass | Needed for valid sampling |
| Entropy | -Σ p ln p | Spread not truth |
| Seed | Sampling RNG initialization | Not cross-platform guarantee |
| Repetition penalty | Adjust seen token scores | Sign-aware method |
| Frequency penalty | Often based on count | API-specific |
| Presence penalty | Often based on seen flag | API-specific |
| No-repeat ngram | Hard rule on continuation | May overconstrain |
| Logits processor | Modify scores/mask | No weight update |
| Constrained decoding | Grammar/legal-token constraints | Syntax not semantics |
| All masked | No eligible token | Fail safely |
| BOS | Start special token | Model-specific |
| EOS | End special token | Configured stop |
| PAD | Batch alignment | Mask as needed |
| Stop string | Substring termination | May span tokens |
| max_new_tokens | Output budget | Context constraint still applies |
| max_length | Often total length for decoder-only | Check API |
| Context limit | Prompt + output capacity | Budget before generation |
| Finish reason | Why stopped | Handle truncation |
| Streaming | Send incremental output | Do not execute partial calls |
| TTFT | Time to first token | Includes queue/prefill depending metric |
| TPOT | Subsequent time per output token | Define convention |
| Throughput | Tokens per unit time | Distinguish per-request/aggregate |
| Latency budget | TTFT + decode intervals + overhead | Output length matters |
| Schema validation | Check parsed structure | Not authorization |
| Semantic validation | Check actual meaning/args | External evidence |
| Tool policy | Check allowed action | Independent of LLM |
| Grounding | Evidence from RAG/tools | Sampling alone not truth |
| A/B eval | Compare same tasks/profiles | Multiple seeds for sampling |
| Cost control | Bound tokens/retries/candidates | Avoid overgeneration |
| Generation profile | Versioned task-specific config | Pilot, validate, monitor |
| Rollback | Restore previous profile/model | Track version and finish reason |

## Formula flash cards
| Formula | Worked example |
|---|---|
| Softmax | exp(z-max z)/Σ exp(z-max z) |
| Temperature | softmax(z/T); T=.5 → square p and renormalize |
| Top-K=3 | [.4,.3,.15] / .85 |
| Top-P=.8 | crossing mass .85, 3 tokens |
| Top-K then Top-P | K3 then .8 → [.571429,.428571] |
| Sequence score | Σ ln p_t |
| Beam example | .6×.5=.30 vs .4×.99=.396 |
| Entropy | -Σ p ln p |
| Repetition | [2,-2] → [1.6667,-2.4] at 1.2 |
| Completion time | 200+99×20=2180 ms |
