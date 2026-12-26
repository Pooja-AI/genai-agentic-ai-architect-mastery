# Day 12 — 70-point revision cheat sheet

| # | Recall question | Answer |
|---:|---|---|
| 1 | What is hierarchical RAG? | Organize evidence at multiple granularities such as document, section and span; retrieve and assemble the most suitable level. |
| 2 | Why separate retrieval granularity from generation context? | Small chunks offer local precision while broader evidence preserves surrounding meaning and qualifications. |
| 3 | What is small-to-large retrieval? | Find small child spans, map to parent sections and hydrate sufficient authorized surrounding context. |
| 4 | What is a parent chunk? | A larger source unit containing related child spans. |
| 5 | What is a child chunk? | A smaller searchable passage with a stable parent link and source boundaries. |
| 6 | What is a root node? | Document-level or high-level source grouping supporting routing and provenance. |
| 7 | What should a child record store? | Stable child/parent/root IDs, text, source URI, offsets, revision and access metadata. |
| 8 | What should a parent record store? | Stable source identity, ordering/child references, metadata and revision; raw text must remain access controlled. |
| 9 | Why use structure-aware chunking? | Preserve headings, code blocks, policy sections and semantic coherence where possible. |
| 10 | What is fixed-size chunking overlap? | Repeat boundary tokens across adjacent windows to reduce context loss, increasing redundancy. |
| 11 | What is stride? | Chunk capacity minus overlap for sliding windows. |
| 12 | Why not index only whole documents? | Long documents may blend unrelated topics and miss precise local relevance. |
| 13 | Why not provide only the smallest chunks? | They can omit necessary source context, negations, qualifications or preceding definitions. |
| 14 | How do you map retrieved children to parents? | Use stable parent references, group results and fetch eligible source spans. |
| 15 | Why deduplicate parents? | Several children can map to the same section; avoid duplicated context and cost. |
| 16 | How can parent scores be aggregated? | Max, sum/top-m, rank fusion or learned reranking, evaluating redundancy bias. |
| 17 | Why may sum aggregation be biased? | Parents with more redundant child hits can receive larger total scores. |
| 18 | What is bottom-up retrieval? | Retrieve precise leaves and expand to authorized ancestors or neighbors. |
| 19 | What is top-down retrieval? | Find relevant coarse nodes then descend to selected sections or leaves. |
| 20 | What is top-down pruning risk? | Relevant information may lie in a root that was excluded. |
| 21 | How do you handle multi-root questions? | Search multiple roots or global leaves, decompose facets and preserve evidence for each. |
| 22 | What is recursive retrieval? | Follow hierarchy or evidence links in bounded steps to gather context. |
| 23 | How do you prevent recursive loops? | Visited IDs, cycle validation, depth/call/time limits and explicit termination. |
| 24 | What is RAPTOR? | A method that recursively embeds, clusters and summarizes text into a multi-level retrieval tree. |
| 25 | How is RAPTOR different from structural parent-child chunking? | RAPTOR builds abstraction summaries from clusters, while structural trees preserve source boundaries. |
| 26 | What is a summary-node risk? | It can omit or distort details; verify against original authorized leaves. |
| 27 | What is multi-vector retrieval? | Store and query multiple representations associated with the same source, then group results. |
| 28 | What is contextual compression? | Remove irrelevant content from retrieved evidence to fit context while retaining meaning. |
| 29 | What is extractive compression? | Select original source spans or sentences without generating new text. |
| 30 | What is abstractive compression? | Generate a shorter summary; factual fidelity and citations need validation. |
| 31 | What is LLMLingua? | A prompt compression method using learned token-level compression and budget control. |
| 32 | How is reranking different from compression? | Reranking changes order; compression changes the amount/content included. |
| 33 | Why preserve mandatory qualifiers? | Removing a condition or negation can change the meaning of an instruction. |
| 34 | What is the demo qualifier bundle? | A retrieved source span plus explicitly linked required spans, kept atomically. |
| 35 | What happens when a qualifier is unauthorized? | Suppress the dependent anchor or obtain authorized evidence; do not reveal or silently omit required conditions. |
| 36 | Why recheck access at parent hydration? | Parents or neighbors can contain restricted or stale spans not allowed by the child's scope. |
| 37 | How preserve citation correctness? | Map each returned span to exact original source ID/revision and character or page offsets. |
| 38 | How should mixed-ACL parent text be handled? | Reconstruct from eligible spans or use permission-homogeneous sections, never expose raw parent. |
| 39 | How to handle source updates? | Versioned IDs, consistent snapshots, reindex affected descendants/summaries, invalidate stale caches. |
| 40 | How do you compute evidence budget? | Context limit minus system/tools, history/query, reserved output and margin, using target tokenizer. |
| 41 | What is atomic packing? | Include complete evidence group only if budget allows; do not truncate a mandatory qualifier. |
| 42 | Is greedy ranked packing optimal? | No; relevance/coverage optimization may choose a different combination. |
| 43 | What is evidence recall? | Fraction of judged required evidence spans contained in final context. |
| 44 | What is complete evidence rate? | Fraction of queries with every required gold evidence span included. |
| 45 | What is evidence density? | Relevant content words or tokens divided by total context words or tokens. |
| 46 | How should retrieval methods be evaluated? | Compare same evidence budgets, independent labels, coverage, citation quality, safety and latency/cost. |
| 47 | What is the offline lab limitation? | Authored synthetic spans, manually linked qualifiers, BM25 and word budgets; no neural embeddings or independent benchmark. |
| 48 | What is Bedrock hierarchical chunking? | Managed child retrieval followed by broader parent context replacement for supported configurations. |
| 49 | Why may Bedrock return fewer results than requested? | Multiple retrieved children can collapse to the same parent. |
| 50 | What is the most important production rule? | Retrieve precisely, expand only authorized context, preserve qualifiers and citations, fit the budget and abstain when evidence is insufficient. |
| 51 | How many roots, parents and spans in the fixture? | 6 roots, 11 parent sections, 37 spans; 31 authorized usable spans. |
| 52 | Why are six spans excluded? | Two stale/foreign, three restricted, one dependent anchor with inaccessible qualifier. |
| 53 | What are the five retrieval modes? | Child only, direct parent, small-to-large, compressed, topdown. |
| 54 | What is default context budget in the demo? | 90 whitespace-separated content words; not actual model tokens. |
| 55 | What is default candidate seed count? | k=3; seed units differ between leaf and parent ranking. |
| 56 | What is child-only mean evidence recall? | 64.58% on the small synthetic fixture. |
| 57 | What is direct parent and small-to-large recall? | Both 91.67% at budget90. |
| 58 | What is compressed recall and complete rate? | 100% each on the authored fixture, not a general result. |
| 59 | What is topdown recall? | 95.83%, with the multi-root question missing a facet. |
| 60 | Why can full-parent approaches return zero at budget30? | No atomic whole-parent group fits; the lab skips groups rather than truncating them. |
| 61 | What is compressed mean words at budget130? | 63.33, vs small-to-large 98.17 at same recall. |
| 62 | How is compression saving computed? | 1-compressed_size/original_size; around 35.5% versus small-to-large at budget130 in the fixture. |
| 63 | What does child-only incomplete anchor count measure? | Retrieved anchors lacking required qualification; the production render guard rejects them. |
| 64 | What is the fixed chunk count formula? | 1+ceil(max(0,N-C)/(C-O)) for nonempty source and positive stride. |
| 65 | What is raw float32 vector memory for 13 vectors of 768 dims? | 13*768*4=39,936 bytes excluding ANN/metadata overhead. |
| 66 | What is the evidence budget in the 8192-token example? | 5000 tokens after accounting for prompts/history/output/margin. |
| 67 | Can a compressed context grant execution authority? | No; trusted policy and approval control tools. |
| 68 | What should be logged about hierarchy? | Scoped IDs/revision, seed hits, expanded groups, skipped context, token count, coverage and latency, redacted. |
| 69 | What is next Day 13? | Agentic RAG: bounded retrieval decisions, state, evidence and fallback. |
| 70 | What happens when a query has relevant spans in multiple roots? | Single-root top-down retrieval can miss a facet; use broader routing, decomposition or global child fallback. |
