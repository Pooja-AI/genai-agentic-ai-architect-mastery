# 70-point evaluation revision cheat sheet

| # | Question / concept | Revision answer |
|---:|---|---|
| 1 | Why evaluate RAG separately from the base LLM? | RAG has ingestion, retrieval, evidence, generation, attribution and operating failure modes that generic model benchmarks cannot isolate. |
| 2 | What are the core evaluation layers? | Ingestion freshness, retrieval ranking, evidence sufficiency, generation, citations, safety, latency and cost. |
| 3 | What is a golden dataset? | Versioned queries with answerability, relevance labels, reference facts/answers, scope, evidence and slices. |
| 4 | What are qrels? | Query-to-document or query-to-chunk relevance judgments, usually binary or graded. |
| 5 | Why separate document relevance and fact coverage? | A relevant supplementary document may contain no missing necessary facts; ranking can improve without answer sufficiency. |
| 6 | What is Precision@K? | Relevant results within the first K divided by K under the lab convention. |
| 7 | What is Recall@K? | Relevant results within first K divided by all labeled relevant results. |
| 8 | What happens to precision and recall if K grows? | Recall cannot decrease for nested rankings; precision can rise or fall depending on added results. |
| 9 | What is F1? | Harmonic mean 2PR/(P+R), zero when both are zero. |
| 10 | What is reciprocal rank? | Inverse rank of first relevant item, zero if no hit within evaluated cutoff. |
| 11 | What is MRR? | Mean reciprocal rank across answerable queries. |
| 12 | Why is MRR insufficient for compound questions? | It ignores all relevant items after the first hit. |
| 13 | What is AP@K? | Sum of precision at relevant ranks divided by min(K, number relevant) in our convention. |
| 14 | What is MAP? | Mean average precision across queries. |
| 15 | What is DCG? | Relevance gain discounted by rank; exponential gain and logarithmic discount are common. |
| 16 | What is nDCG? | DCG divided by ideal DCG for the cutoff, comparing ranked graded relevance. |
| 17 | Why grade relevance? | Distinguish essential evidence from useful but supplementary content. |
| 18 | What is Hit@K? | Indicator of at least one relevant result in top K, averaged across queries if needed. |
| 19 | How handle no-positive cases? | Rank metrics are undefined by this lab convention; test routing, safe refusal and security separately. |
| 20 | How handle duplicate IDs? | Deduplicate before scoring or reject invalid rankings; duplicates must not inflate hits. |
| 21 | What is context recall? | Coverage of reference evidence/facts by retrieved context; Ragas LLM variant checks reference claims. |
| 22 | What is Ragas context precision? | Rank-sensitive context relevance, precision at relevant retrieved positions normalized by retrieved relevant count. |
| 23 | What is faithfulness? | Fraction of response claims supported by retrieved evidence. |
| 24 | Is faithfulness equal to factual correctness? | No; the retrieved source may be stale or wrong, and a faithful answer can be incomplete. |
| 25 | What is answer correctness? | Assessment against verified reference facts/answers, usually requires semantic and factual evaluation. |
| 26 | What is answer completeness? | Coverage of necessary answer facts and constraints. |
| 27 | What is response relevancy? | Alignment to question intent, not factual truth. |
| 28 | How score claim F1? | Compute reference claim precision and recall, then their harmonic mean. |
| 29 | What is citation precision? | Valid supporting claim-source links divided by all cited links. |
| 30 | What is citation coverage? | Claims with at least one valid supporting citation divided by asserted claims. |
| 31 | How score a missing-evidence abstention? | Evaluate answerability/disposition; claim faithfulness is undefined, not automatically one. |
| 32 | What is selective prediction? | Trade answer coverage against accuracy/error among answered requests. |
| 33 | What is Ragas? | An evaluation framework with retrieval/context and answer metrics, including LLM-based and other variants. |
| 34 | What is LLM-as-a-Judge? | Use a model with a structured rubric to score or compare answers, calibrated against human labels. |
| 35 | What are judge biases? | Position, verbosity, self-preference, domain limitations and rubric drift. |
| 36 | How mitigate judge bias? | Blind identities, randomize/reverse order, define rubric, compare with human judgments, inspect disagreement. |
| 37 | What is agreement versus accuracy? | Annotators can agree and still be wrong; verified reference and representative calibration matter. |
| 38 | What does Cohen's kappa measure? | Agreement corrected for expected chance agreement under its assumptions. |
| 39 | What is macro averaging? | Average scores per query equally. |
| 40 | What is micro averaging? | Aggregate all numerator/denominator counts before calculating metric; larger examples weight more. |
| 41 | Why use paired evaluation? | Same requests, labels and source snapshot isolate candidate-minus-baseline changes. |
| 42 | What is a paired bootstrap? | Resample paired query IDs and estimate a distribution of score deltas. |
| 43 | Can a small synthetic benchmark prove production accuracy? | No; use independently authored representative, temporally valid held-out data. |
| 44 | What is p95 latency? | The 95th percentile of request latency under a specified convention; about 95% at or below it. |
| 45 | Why not sum stage p95 latencies? | Tail events need not occur on the same requests; measure end-to-end distribution. |
| 46 | What is TTFT? | Time to first token; distinct from total completion latency. |
| 47 | What is cost per successful answer? | Total request/model/tool costs divided by the defined successful answer count. |
| 48 | Why should safety gates not be averaged away? | Unauthorized retrieval, citations or actions can be unacceptable despite high mean scores. |
| 49 | How evaluate Agentic/Graph RAG? | Track required evidence/path coverage, steps, scope, abstention, action gates, cost and latency by route. |
| 50 | How release RAG as architect? | Versioned benchmark, slice quality and hard safety gates, judge calibration, real SLA tests, shadow/canary and rollback. |
| 51 | Retrieval failure | Inspect ingestion, metadata filters, query and embedding/index/reranker versions. |
| 52 | Generation failure | Good context but poor answer support suggests prompt/model/claim-check failure. |
| 53 | Source validity | Use authoritative, scoped, current records; grounding alone cannot validate truth. |
| 54 | Qualifier recall | Required anchor plus its conditions must be retrieved together. |
| 55 | Whole path coverage | All edges establishing a graph answer, not disconnected endpoint mentions. |
| 56 | Evidence density | Fraction of selected content that supports needed reference facts; define unit. |
| 57 | Context budget | Measure actual model tokens including citations and prompt overhead. |
| 58 | Dataset leakage | Prevent gold labels and test cases from being used for retrieval or tuning. |
| 59 | Incomplete qrels | Review previously unjudged useful results before declaring nonrelevant. |
| 60 | Temporal split | Use later data as holdout when testing changes over time. |
| 61 | Adversarial slice | Test injection, stale policy, restricted data and misleading sources. |
| 62 | Answer rate | Fraction of requests answered; report by answerability and route. |
| 63 | Unsafe assertion | Substantive answer where evidence or policy requires abstention. |
| 64 | Judge schema | Constrained output with criterion, score, claim and supporting source IDs. |
| 65 | Judge version | Track model/config/rubric and calibration dataset. |
| 66 | Cache key | Scope, revision, query and retrieval/policy version. |
| 67 | Error budget | Explicit acceptable operational failures, separately from zero-tolerance policy violations. |
| 68 | Shadow traffic | Replay/observe candidate without serving its result to user, subject to permissions. |
| 69 | Canary | Serve limited traffic with metrics and rollback plan. |
| 70 | Day 16 preview | Use measured quality, latency and cost to optimize production RAG. |
