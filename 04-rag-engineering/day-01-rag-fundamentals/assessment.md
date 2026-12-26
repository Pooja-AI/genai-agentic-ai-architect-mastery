# Day 01 mock assessment — 15 questions, 100 marks
Time: 40–60 minutes, target 85. Answer before opening separate key.
## A. Ten questions × 4 = 40
1. Which describes RAG? A) Train all weights every query B) Retrieve external evidence and condition generation C) Only quantize model D) Cache outputs forever
2. Which is normally source of truth? A) Current approved source document/system B) Similarity score C) LLM guess D) Stale cache
3. Which belongs to indexing? A) Human approval to open PR B) Decode output token C) Parse/chunk/encode approved docs D) Stream answer
4. A 768-d retrieval model and 4096-d generator can work together because: A) Dimensions must be made equal B) Retrieve source text and pass to generator tokenizer C) Generator replaces search index D) Both must be same checkpoint
5. Unit-norm cosine and squared Euclidean distance rankings are: A) Opposite if both ascending B) Unrelated C) Both necessarily ascending D) Descending cosine equals ascending L2
6. A query with an exact dependency artifact coordinate may benefit from: A) Lexical or structured search B) Random sampling C) Higher temperature D) Ignoring identifier
7. Which operation is cross-encoder reranking? A) Embed every source once without query B) Convert ID to vocab C) Score query and candidate jointly D) Retrieve unauthorized results
8. What is MCP? A) Fine-tuning optimizer B) Integration protocol for tools/resources/prompts C) A vector-distance metric D) Neural model weights
9. Correct data access control must happen: A) Only after answer B) By telling LLM to ignore secrets C) By trusting prompt's role claim D) With trusted backend auth/ACL before evidence reaches model
10. RAG hallucination claim: A) It guarantees correctness B) It prevents all injection C) It may mitigate unsupported claims but still needs eval D) Citations prove answer
## B. Three ×10 =30
11. q=[0.8,0.6], D1=[1,0], D2=[.6,.8], D3=[0,1]. Compute cosine scores/rank and squared L2; explain why scores are not correctness confidence.
12. 1M dense chunks, 768-d FP32. Compute raw bytes, GiB, 3 replica raw GiB, explain overhead and why raw storage does not predict search latency.
13. Gold chunks {P1,P2,P3,P4}, ranked top3 [P2,X,P1]. Compute precision@3, recall@3, reciprocal rank. If no authorized gold labels, what should evaluate? Why correct citations need entailment check?
## C. Two ×15 =30
14. Design enterprise Maven vulnerability remediation assistant answering policy, querying exact dependency graph, opening PR. Explain RAG pipeline/index vs query, model/tool route, source metadata, access, approval, updates, citations, evaluation. What belongs in structured tools, not RAG?
15. Incident: user asks recent policy, system retrieved outdated and another tenant's paragraph, answer sounded confident, latency grew after K increased. Prioritize containment, diagnose components, propose retrieval/packing/ACL/index fixes, test and monitoring. State no single threshold guarantees safety.
