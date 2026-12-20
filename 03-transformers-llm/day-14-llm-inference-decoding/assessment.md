# Day 14 mock assessment — 100 marks
Attempt before opening the answer key. Target ≥85. Full exam ~40–50 minutes.
| # | Question | Marks |
|---:|---|---:|
| 1 | Trace generation from prompt/token IDs through logits and appended token. | 8 |
| 2 | Distinguish training, prefill and autoregressive decoding. | 6 |
| 3 | Explain stable softmax and last relevant position. | 6 |
| 4 | For p=[.4,.3,.15,.1,.05], calculate greedy and Top-K=3 probabilities. | 7 |
| 5 | Calculate Top-P=.8 and=.7 retained sets and explain crossing token. | 7 |
| 6 | Derive temperature-scaled distribution at T=.5 and describe T=0. | 8 |
| 7 | Compare greedy path A X with B X for start .6/.4, after A X=.5, after B X=.99. | 8 |
| 8 | Explain beam width, log score, length penalty and finite pruning. | 7 |
| 9 | Calculate combined K=3 then P=.8 on given distribution. | 6 |
| 10 | Calculate sign-aware penalty for [2,-2,.5], seen [0,1], r=1.2. | 5 |
| 11 | Explain EOS, stop strings, max_new_tokens and truncation. | 6 |
| 12 | Compare factual confidence vs token probability and seed limitations. | 6 |
| 13 | Estimate completion latency with first token 200ms, 99 intervals ×20ms. | 5 |
| 14 | Choose decoding profiles for structured agent, creative writing and translation. | 7 |
| 15 | Design safe enterprise generation, schema validation and metrics. | 8 |
| | Total | 100 |

<details><summary>Answer key — reveal after attempting</summary>

1. Tokenize → embeddings → Transformer → last relevant hidden vector → vocab projection → constraints/normalization → choose ID → append → stop/decode.
2. Training updates weights; prefill consumes prompt; decode incrementally generates conditioned on prefix, fixed weights.
3. exp(z_i−max z)/sum exp; next token distribution uses last valid prompt/current position, padding requires care.
4. First token; [.470588,.352941,.176471,0,0].
5. .8 retains first 3 mass .85; .7 retains first 2 mass .7, crossing token included.
6. .5 squares base probs then normalizes: [.561404,.315789,.078947,.035088,.008772]; T=0 invalid in formula, greedy flag.
7. A X=.30; B X=.396; beam width 2 finds B X in toy.
8. Top B hypotheses, cumulative log score, length normalization varies; pruned optimum may be lost.
9. K normalized first two sum .823529, P retains 2 → [.571429,.428571,0,0,0].
10. [1.666667,-2.4,.5].
11. EOS ID, substring stop possibly across tokens, output cap; length stop may truncate JSON and must validate.
12. Likelihood not verified truth; seed reproducible only under controlled conditions; model/backend/batch can change outputs.
13. 2,180 ms (ignoring extra overhead).
14. Greedy/low variance + schema for agent, sampling for diversity, beam pilot for translation; test.
15. Versioned profiles, budget/rate limits, schema and semantic validation, independent auth and approvals, no partial streaming tool calls, log metrics and rollback.

</details>
