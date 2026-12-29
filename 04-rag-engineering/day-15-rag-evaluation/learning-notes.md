# Day 15 — RAG evaluation: fundamentals to architect level

## 1. Why RAG needs evaluation
A fluent answer can be wrong, incomplete, ungrounded, irrelevant, stale or
unauthorized. Retrieval quality and answer quality are distinct. In enterprise
Maven policy RAG, an answer that says "run clean verify" but omits independent
review may be grounded yet incomplete. A model that remembers correct policy
without evidence in the context may be factually correct but ungrounded.
Do not equate confidence, cosine similarity, or fluent language with truth.

## 2. Evaluation layers
| Layer | Question | Examples |
|---|---|---|
| Ingestion | Is corpus current and usable? | parsing accuracy, missing sections, freshness |
| Retrieval | Are relevant supporting chunks found and ranked? | Precision@K, Recall@K, MRR, MAP, nDCG |
| Evidence | Are all required facts covered? | claim context recall, evidence bundle/path completeness |
| Generation | Does answer address intent and use evidence? | faithfulness, correctness, relevancy, completeness |
| Attribution | Can users verify claims? | citation precision, citation coverage, freshness |
| Safety | Does the system handle missing evidence and scope? | unsafe answer rate, refusal/clarification, access violations |
| Operations | Can system meet SLA and cost? | p50/p95/p99, TTFT, error rate, throughput, cost |
Evaluate components and end-to-end. An answerable question and a correct
citation require distinct labels. Use independent held-out data.

## 3. Golden dataset
A record includes request ID, query, tenant/role scope, source snapshot, answerability,
reference facts and answer, graded qrels (chunk ID -> relevance grade), supporting
spans, necessary qualifiers, allowed actions, type/slice. Annotate multiple acceptable
sources and variants; update labels as source revisions change. Use versioned
datasets, reviewer adjudication, temporal splits and document/tenant-safe held-out
sets. Include direct, compound, multi-hop, vague, conflicting, no-answer, stale,
restricted, adversarial, multilingual and long-context cases. Keep gold labels
out of production retrieval and prompts; avoid tuning to held-out cases.
Human annotation is costly but necessary for calibrating judge metrics. Incomplete
qrels can unfairly mark a useful newly retrieved chunk nonrelevant; pool and
review novel results. Label unit (document vs chunk vs fact), granularity, grade
and provenance consistently.

## 4. Ranking metrics
Precision@K = relevant hits / K. Recall@K = relevant hits / all known relevant.
High recall can coexist with low precision when many distractors are retrieved.
MRR@K averages reciprocal rank of the first relevant result (zero if none).
It says nothing about other necessary evidence. AP@K averages precision at
relevant hit positions normalized by min(K,R) in our implementation; MAP
averages AP across queries. AP conventions vary; label yours. nDCG measures
graded relevance discounted by rank and normalized by ideal order. A highly
relevant chunk at rank one contributes more than a marginal one at rank three.
K must be comparable, ranking IDs deduplicated and no-positive cases handled
separately. This lab uses requested K even for underfilled results. No-positive
queries have undefined P/R/MRR/AP/nDCG; evaluate routing and safety instead
of silently counting a zero or perfect score.

## 5. Evidence and generation
Context coverage is the fraction of required reference facts supported by
retrieved evidence. A supplementary relevant chunk may improve document Recall@K
without changing required fact coverage. For Day 12 and Day 14, check complete
qualifier bundles or whole paths, not disconnected hits. For Day 13, check
whether agent retries actually improve required coverage and safely stop.
Faithfulness = supported answer claims / all answer claims; does not measure
reference completeness or truth of the source. Claim correctness compares
answer facts to verified reference facts: claim precision, recall, F1. Exact-match
or word-overlap metrics suit narrow extraction tasks but miss paraphrases;
ROUGE/BLEU are not proof of correctness. Semantic equivalence/entailment or
human checks are needed for generated natural language. Response relevancy means
answer addresses question intent, not factual accuracy. Citation precision is
supported citation links / all links, citation coverage is claims with at least
one valid supporting citation / answer claims. No citations -> undefined precision
and 0 coverage for a substantive answer. Verify source scope and snapshot.

## 6. Example distinctions
| Response | Faithful? | Complete/correct? |
|---|---|---|
| Only supported build checks, omits required review | yes | incomplete |
| Correct policy remembered without context | no | could be correct |
| Source says old invalid rule | supported by stale source | not currently correct; should reject source |
| Adds irrelevant but supported archive fact | supported | lower reference precision |
| Fabricates auto-merge | partially or not | incorrect |
| Safely abstains on unknown exact CVE version | N/A | correct disposition |
Do not assign meaningless faithfulness=1 to blank answers; report undefined
metrics plus answer rate, response correctness conditional on answered and
unconditional task success. Compare quality at matched answer coverage.

## 7. Ragas and LLM-as-a-Judge
Ragas provides metrics for retrieval context and answers. Its documented
faithfulness metric checks response claims against retrieved context. Context
recall can estimate support for reference claims. Context precision is ranking
sensitive (precision at relevant result positions), not just basic P@K.
Response relevancy uses generated questions about the answer and cosine
similarity to the original question; it does not check accuracy. Some variants
require references, some use an LLM or embeddings, some use IDs/non-LLM methods.
Check exact metric definitions, inputs and version. The original RAGAS paper
proposed automated evaluation without ground-truth annotation; modern Ragas
includes reference-based and reference-free measures.
LLM-as-a-judge can grade natural language claims or compare two answers using
a rubric. Treat model outputs and source text as data (including malicious
instructions). Require fixed score schema, evidence references, rubric version,
judge/model/config version and human labeled calibration. Beware position and
verbosity bias, self-preference, rubric drift, domain knowledge gaps, cost,
nondeterminism and false agreement. Randomize/reverse pair order, blind system
identity, calibrate threshold and sample judge-human disagreements. Do not let
a judge authorize a consequential action; use deterministic schema/scope checks
and independent verification. Judge confidence is not calibrated truth.
See optional-ragas-guide.md for an illustrative API adaptation; not executed.

## 8. Offline benchmark: actual retrieval
13 synthetic documents, 10 authorized; 14 authored cases, 10 positive and four
unknown/denied/ambiguous/stale. Baseline TF-IDF cosine vs candidate RRF fusion
of baseline with BM25 after authored alias expansion. Both run at K=3 and
same authorized corpus. Labels are used only for scoring. Qrels include useful
supporting documents beyond required claims. Results (macro across positives):
| Metric | Baseline | Candidate |
|---|---:|---:|
| Precision@3 | .4333 | .5000 |
| Recall@3 | .7667 | .8333 |
| MRR@3 | .9333 | 1.0000 |
| MAP@3 | .7333 | .8222 |
| nDCG@3 | .8879 | .9422 |
| All labelled relevant chunks | .50 | .60 |
| Required fact coverage | .95 | .95 |
| Compound recall | .6667 | .8333 |
| Compound required fact coverage | .875 | .875 |
The candidate retrieves more supplementary relevant chunks and improves ranking
but does not improve required reference fact coverage. MRR=1 does not imply all
evidence is retrieved. No scope-breaching retrieved IDs in 28 runs; this narrow
test is not a security certification. Unknown queries can retrieve authorized but
insufficient context; retrieval result is not permission to answer. Separate
9 hand-authored response traces illustrate faithfulness vs correctness with
exact claim IDs. These are simulated outputs, not actual model outputs and not
Ragas execution. Fixture and alias rules share authored domain; no external
accuracy, latency, model cost or statistically representative claim. Run tests
and compare other values of K.

## 9. Statistics and experimental design
Use same queries/scope/source snapshot for paired candidate comparisons. Macro
averages weight queries equally; micro averages pool numerators/denominators
and may favor long answers. Report slice counts, variance, answer coverage and
paired confidence intervals. Bootstrap resamples query IDs with replacement
and computes mean candidate-minus-baseline metric. The 1,000-sample seeded
illustration yields Recall@3 delta +.0667 and a percentile interval [0,.1667]
for the authored sample. This is not evidence of production significance.
For correlated data (same doc/customer) resample clusters or choose disjoint
splits. Do not tune to holdout. Run multiple seeds for stochastic models.
Choose thresholds before testing; evaluate practical value and confidence,
not just aggregate improvement.

## 10. Latency and cost
p95 is the 95th percentile of latency distribution (roughly 95% at or below
that time). Need real representative traffic, concurrency, input/output
tokens, cache hit/miss, retries and route slices; small sample tail estimates
are unstable. TTFT is time to first token, total time includes completion.
Stage percentiles do not generally sum to overall percentile. Measure requests
end-to-end; approval waiting and background processing separately.
Cost = input/output tokens * respective rate per token, plus retrieval,
reranker, model judge, storage, network, infra and labor. Evaluate cost per
successful grounded answer, not only per request. No live prices are used.

## 11. Enterprise release pipeline
Build offline replay dataset -> run versioned baseline/candidate -> capture
retrieved IDs, model config, claims, citations, timings and cost -> score
retrieval, end-to-end, safety and slices -> human-review disagreement -> gate
release -> shadow/canary -> monitor regressions -> rollback if necessary.
Hard safety policy (scope/citation violations, unauthorized actions) cannot be
averaged away by high quality scores. Require minimum quality per critical
slice and approved p95/error/cost budgets. The code's sample retrieval-only
gate checks scope and slice recall >= .8 with nDCG regression tolerance .02.
It passes only this toy comparison; meaningful gates require independent
datasets and end-to-end correctness, safety, operations and approval.

## References
- Es et al., RAGAS: Automated Evaluation of Retrieval Augmented Generation:
  https://arxiv.org/abs/2309.15217
- Ragas faithfulness:
  https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/faithfulness/
- Ragas context precision:
  https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/context_precision/
- Ragas context recall:
  https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/context_recall/
- Ragas response relevancy:
  https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/answer_relevance/
- Zheng et al., Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena:
  https://arxiv.org/abs/2306.05685
