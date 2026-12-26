# Day 11 — 50 interview questions with answers

Attempt aloud before checking.

### 1. What is query rewriting in RAG?
Transform the user utterance into a more retrieval-effective query while preserving intent and constraints.

### 2. How does rewriting differ from final answer generation?
It prepares search probes; final generation uses verified retrieved evidence and the original request.

### 3. What is conversational contextualization?
Resolve references using authorized conversation context to create a standalone search query.

### 4. When should you ask for clarification?
When the referenced entity, required constraint, or intent cannot be resolved reliably.

### 5. What is query expansion?
Add related keywords, synonyms, acronyms or alternate expressions to improve coverage.

### 6. What is a vocabulary mismatch?
Relevant evidence uses different terms from the user's question.

### 7. What is multi-query retrieval?
Create multiple search variants of the same intent, retrieve each, merge and rerank.

### 8. Why retain the original query?
To reduce semantic drift and preserve constraints for final ranking and synthesis.

### 9. What is query decomposition?
Split a complex question into distinct required subquestions or evidence needs.

### 10. How does decomposition differ from multi-query?
Decomposition targets separate facets; multi-query variants generally target the same intent.

### 11. What is independent parallel decomposition?
Execute separate facets concurrently when no intermediate answer is required.

### 12. What is sequential decomposition?
Use a verified intermediate result to formulate the next retrieval question.

### 13. What is HyDE?
Hypothetical Document Embeddings: generate a synthetic answer-like probe, embed and retrieve similar real documents.

### 14. Is the hypothetical document evidence?
No. Use it only as a retrieval probe; cite actual retrieved and verified sources.

### 15. Why can HyDE help?
It may bridge question-vs-document phrasing and semantic representation mismatch.

### 16. What are HyDE risks?
Hallucinated specifics, drift, lost exact anchors, extra latency and cost.

### 17. What is step-back prompting?
Ask a higher-level conceptual question to obtain general principles alongside the specific evidence.

### 18. When to avoid step-back-only retrieval?
When exact identity or narrow constraints are necessary; keep the original precise branch.

### 19. What is query routing?
Choose an appropriate search strategy based on intent, certainty and budgets.

### 20. When prefer direct retrieval?
For clear, well-formed queries where extra transformation adds little value.

### 21. When prefer structured exact lookup?
For mandatory precise identifiers, coordinates, versions, dates or trusted metadata.

### 22. When prefer a rule-based rewrite?
For reliable known abbreviations, domain synonyms and constrained reference resolution.

### 23. When use an LLM planner?
For varied ambiguous/complex language where validated structured planning improves independent evaluation.

### 24. What must a planner output preserve?
Original intent, literal anchors, negation, required facets and immutable constraint references.

### 25. Should a rewrite modify tenant or ACL?
No. Scope is determined by authenticated backend policy.

### 26. Why validate planner JSON beyond schema?
Well-formed plans can still contain unsafe intent, hallucinated anchors or inadmissible retrieval targets.

### 27. How do you merge multi-query results?
Union stable IDs, deduplicate, fuse rankings/scores, rerank and preserve provenance.

### 28. How does RRF work across query variants?
Sum inverse shifted ranks from each list; absent contributes zero.

### 29. Why deduplicate similar query variants?
Prevent redundant cost and overweighting correlated evidence.

### 30. What is nested fusion?
Fuse lexical/dense per task, then fuse task lists; not equivalent to a single raw-branch fusion.

### 31. Why might global top-K lose a subtask?
Consensus and ranking budget may favor one facet; reserve evidence per required facet and check coverage.

### 32. What is candidate recall ceiling?
Fraction of relevant docs in candidate union; reranking cannot recover absent evidence.

### 33. What is complete evidence rate?
Fraction of labeled queries for which all judged required evidence is retrieved within a cutoff.

### 34. Why is MRR insufficient for compound queries?
It measures first relevant rank, not all required facets.

### 35. What are query drift and intent drift?
Transformation moves search toward unrelated concepts or changes the user's actual request.

### 36. What is a negative constraint?
Explicit exclusions or negations that must remain intact; unsupported constraints require clarification.

### 37. How do you handle a precise artifact not found?
Report no exact evidence or seek clarification; never silently substitute a different artifact.

### 38. How should exact identity and general policy be retrieved together?
Separate exact evidence slot and authorized general policy facet; do not force policy to have artifact metadata.

### 39. What is an appropriate max-query budget?
A measured workload-specific cap; the lab uses three tasks, not a universal recommendation.

### 40. How many searches for three hybrid tasks?
Six backend searches if each does one BM25 and one dense search.

### 41. How do you optimize fanout latency?
Parallelize independent branches, dedupe, bound concurrency, cache scoped results, set deadlines.

### 42. What if one branch fails?
Distinguish failure from no match; continue only if authorized evidence covers mandatory facets or disclose gap/abstain.

### 43. What should the cache key include?
Normalized query/route, scope/tenant/roles, index revision and other relevance settings.

### 44. What should not be logged?
Unnecessary sensitive content, raw secrets, unapproved private conversation; redact trace data.

### 45. How do you measure rewrite quality?
Intent/anchor preservation, relevance metrics, all-facet coverage, downstream grounding and cost.

### 46. Why are independently labeled test sets needed?
Synthetic rules and examples authored together can overfit; split by query/source/time and tune on validation.

### 47. Can generated query text authorize a tool call?
No; independent tool permissions and human approval govern actions.

### 48. What does Amazon Bedrock Knowledge Bases query decomposition do?
Supported managed orchestration can split complex prompts into multiple retrieval queries.

### 49. How does Day10 reranking complement Day11?
Rerank authorized real candidates against original question and required facets after query planning/fusion.

### 50. What is the architect-level objective?
Choose the simplest safe route meeting retrieval quality, coverage, latency, cost and governance requirements.
