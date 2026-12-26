# Day 10 — 70-point cheat sheet

| # | Recall question | Answer |
|---:|---|---|
| 1 | What is reranking? | Reorder a limited candidate set using a more discriminative relevance scoring mechanism. |
| 2 | What is first-stage retrieval? | Fast candidate generation, usually optimized for coverage and scalability. |
| 3 | Why use a two-stage system? | Retrieve broadly with low latency, then spend more computation on a small shortlist. |
| 4 | What is a bi-encoder? | Encode query and document separately and compare their vectors. |
| 5 | What is a cross-encoder? | Jointly encode query and document and output a pair relevance score. |
| 6 | Why can bi-encoder documents be precomputed? | Their representations do not depend on the runtime query. |
| 7 | Why can't normal cross-encoder document states be precomputed? | Joint token contextualization depends on the query. |
| 8 | What is typical BERT-style pair formatting? | [CLS] query [SEP] document [SEP], with model-specific token/position/segment handling. |
| 9 | How does a cross-encoder output relevance? | A learned head maps a pooled joint representation to a score, often a logit. |
| 10 | What is scaled dot-product attention? | softmax(QK^T/sqrt(d_k))V. |
| 11 | What is the purpose of sqrt(d_k)? | Scale dot products to control magnitude and avoid excessively peaked softmax. |
| 12 | What is joint token interaction? | Query and document tokens attend to one another within a shared contextual sequence. |
| 13 | Is every reranker a cross-encoder? | No; feature rankers, late-interaction models, LLM rankers and rule-based methods also rerank. |
| 14 | What is a late-interaction approach? | Compare multiple token-level vectors, often precomputed for documents, rather than a singular global vector. |
| 15 | What is a pointwise objective? | Predict individual pair relevance labels or grades. |
| 16 | What is pairwise ranking? | Optimize relative score between more and less relevant candidates. |
| 17 | What is listwise training? | Optimize a ranking or probability distribution over a group of candidates. |
| 18 | What are hard negatives? | High-ranked or confusable but nonrelevant items used to teach discrimination. |
| 19 | Why use graded judgments? | Primary and secondary relevance differ; graded metrics and appropriate losses preserve this distinction. |
| 20 | Is a sigmoid score calibrated? | Not automatically; monotonic mapping alone does not prove probability calibration. |
| 21 | What does sigmoid change about ordering? | Nothing for finite scalar logits if ties are unchanged. |
| 22 | What is candidate recall? | Fraction of all judged relevant documents contained in the reranker's input. |
| 23 | Can reranking improve candidate recall? | No, it only changes order within that fixed candidate set. |
| 24 | What is Recall@K? | Fraction of judged relevant documents in top K. |
| 25 | What is fixed-denominator Precision@K? | Relevant results in top K divided by K, including unfilled positions as misses. |
| 26 | What is Hit@1? | One if the first result is relevant, otherwise zero. |
| 27 | What is MRR@K? | Mean reciprocal first relevant rank within K; no hit yields zero. |
| 28 | What is nDCG? | Discounted graded gain divided by ideal discounted gain. |
| 29 | How should you compare a reranker? | Hold candidate set and cutoff fixed, compare old vs new order, then evaluate candidate budgets separately. |
| 30 | What is a common failure with lexical identifiers? | Semantically similar artifacts may outrank the precise intended identity. |
| 31 | How should exact Maven GAV be enforced? | Use structured equality/metadata constraints and source verification, not only scores. |
| 32 | What is RRF vs reranking? | RRF combines rankings; reranking computes new relevance scores on candidate pairs. |
| 33 | How is context compression different? | Compression extracts or rewrites evidence; reranking changes ordering. |
| 34 | What does top-N mean in hosted rerank? | Number of results requested back, not necessarily number of input pairs scored. |
| 35 | How does candidate depth affect cost? | More candidates generally increase pair inference and transfer; may improve coverage. |
| 36 | How does sequence length affect vanilla attention? | Attention score matrix grows quadratically with combined sequence length. |
| 37 | What is the advantage of batching? | Amortized inference overhead and better hardware utilization; queues/padding can increase latency. |
| 38 | Why bucket documents by length? | Reduce padding waste and stabilize batch memory and latency. |
| 39 | What is truncation risk? | The passage containing the needed evidence may be removed. |
| 40 | How do you handle reranker timeouts? | Bound retries, use already-authorized baseline ranking when sufficient or abstain. |
| 41 | What is a circuit breaker? | Temporarily stop calling an unhealthy service to avoid cascading failures. |
| 42 | How to prevent tenant leakage? | Trusted server-side filters before pair scoring and downstream checks before fetch/generation. |
| 43 | Why not send raw private documents to any hosted reranker? | Provider must be approved for data classification, retention, region and access policy. |
| 44 | Can a relevance score authorize a tool? | No. Independent policy and approved tool permissions control execution. |
| 45 | Why split by query/document/time for evaluation? | Reduce memorization and leakage; test generalization to unseen workloads. |
| 46 | What is the toy pair ranker in today's lab? | Logistic regression using lexical overlap, handcrafted concept cosine, and artifact features. |
| 47 | Is the toy attention head trained? | No; identity projections show interaction, not learned semantic relevance. |
| 48 | What is Sentence Transformers CrossEncoder? | A pair-scoring wrapper for compatible pretrained cross-encoder models. |
| 49 | What is the Amazon Bedrock rerank option? | Direct Rerank or supported Knowledge Base reranking configurations. |
| 50 | How would an architect choose a reranker? | Compare independent quality, latency, cost, throughput, domain support, governance and fallbacks. |
| 51 | What was the Day 10 benchmark's candidate set? | RRF from Day09 BM25 and toy dense, depth=5 each, candidate cap=8, final K=3. |
| 52 | How many evaluation and training queries? | 15 evaluation queries and 18 distinct synthetic training query strings, same document corpus. |
| 53 | How many training examples? | 18*15=270 authorized query/document pairs with binary labels. |
| 54 | What was Hit@1 before and after rerank? | 86.67% to 100% on the small synthetic fixture only. |
| 55 | What was nDCG@3 before and after? | .9165 to .9864 on this fixture. |
| 56 | What was Recall@3 before and after? | Both 1.0; no recall improvement because all judged relevant docs already fit. |
| 57 | What was Precision@3? | Both .4222 with fixed denominator K. |
| 58 | What was identifier Hit@1 before and after? | .5 to 1.0 on the four identifier queries. |
| 59 | Why isn't the mixed ranking perfect? | Binary labels collapse graded relevance, so primary may rank after secondary. |
| 60 | What happens at branch depth 1? | Candidate recall falls to .9333; reranking cannot retrieve missing evidence. |
| 61 | What is the logistic decision score? | z=w·x+b, a raw logit. |
| 62 | What is sigmoid(2)? | Approximately .8808. |
| 63 | What is BCE for positive label at logit 2? | Approximately .1269. |
| 64 | What is pairwise softplus loss at margin 1.5? | Approximately .2014. |
| 65 | How many attention elements for 512 tokens per head? | 512 squared=262,144, four times the 256-token case. |
| 66 | What is efficient evidence selection? | Keep high-relevance authorized, nonredundant chunks under the prompt budget. |
| 67 | What is a safe fallback if exact identity is missing? | Ask clarification or abstain; never silently replace it with another artifact. |
| 68 | What should you trace? | Candidate count, source/revision IDs, rank shift, model version, token length, P95, failure and safe fallback. |
| 69 | What should a reranker not be expected to do? | Verify truth, grant access, perform tool approval or create absent candidates. |
| 70 | What is Day 11? | Query rewriting and expansion, including multi-query, decomposition and HyDE. |
