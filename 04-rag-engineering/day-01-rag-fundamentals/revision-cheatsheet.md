# Day 01 revision — 70 concepts
| # | Concept | Interview-ready meaning |
|---:|---|---|
| 1 | RAG | Retrieve relevant external evidence, augment prompt, generate conditioned answer. |
| 2 | Parametric memory | Knowledge patterns encoded in trained model weights. |
| 3 | Non-parametric memory | External explicit evidence/index/source store, independently updateable. |
| 4 | Grounding | Claims supported by selected evidence, measured beyond citations. |
| 5 | Hallucination | Unsupported or false model output; RAG can mitigate not eliminate. |
| 6 | Corpus | Collection of permitted source documents. |
| 7 | Source of truth | Authoritative system/version, not derived index. |
| 8 | Ingestion | Acquire approved documents/records and track updates. |
| 9 | Parser | Extract readable text and structure from file formats. |
| 10 | OCR | Recognize text in images/scans; evaluate errors. |
| 11 | Chunk | Retrievable text segment with metadata. |
| 12 | Chunk size | Amount of text per segment, choose using actual tokenizer/structure. |
| 13 | Overlap | Shared neighboring chunk text to help boundaries at cost of duplication. |
| 14 | Metadata | Source, location, version, tenant, ACL, type and timestamps. |
| 15 | Provenance | Traceable evidence origin and version. |
| 16 | Indexing pipeline | Parse, chunk, encode, store; update/delete from authoritative events. |
| 17 | Query-time pipeline | Auth, retrieve, rerank, pack, generate, validate. |
| 18 | Embedding | Numeric vector representation of text or other modality. |
| 19 | Embedding model | Learned encoder used to represent query/doc for search. |
| 20 | Generator | LLM producing response tokens from supplied text context. |
| 21 | Token embedding | Lookup vector in generator, distinct from chunk retrieval embedding. |
| 22 | Bi-encoder | Encodes query and documents separately, supports precomputed retrieval. |
| 23 | Cross-encoder | Jointly scores query/document pair, often reranks shortlist. |
| 24 | Sparse vector | Mostly zero dimensions; lexical TF-IDF or learned sparse. |
| 25 | Dense vector | Usually many active real coordinates; learned representations common. |
| 26 | TF | Term frequency in document. |
| 27 | IDF | Inverse document frequency upweights less ubiquitous terms. |
| 28 | TF-IDF | Term-frequency times IDF lexical representation. |
| 29 | BM25 | Lexical scoring with term frequency saturation/length normalization. |
| 30 | Lexical retrieval | Search by term/identifier matching, often inverted index. |
| 31 | Semantic retrieval | Search by learned meaning/relatedness, not only exact word match. |
| 32 | Cosine | Normalized dot product of nonzero vectors. |
| 33 | Dot product | Sum elementwise products, affected by norms. |
| 34 | Euclidean distance | L2 distance, lower is closer. |
| 35 | L2 normalization | Divide nonzero vector by norm, unit dot equals cosine. |
| 36 | Exact search | Score all eligible vectors, deterministic with tie rule. |
| 37 | ANN | Approximate nearest-neighbor candidate search, recall/latency tradeoff. |
| 38 | Vector index | Data structure supporting vector similarity queries. |
| 39 | Vector database | Persistence, vector retrieval and often metadata/filter APIs. |
| 40 | Inverted index | Maps terms to matching document postings. |
| 41 | Top-k | Maximum ranked candidates returned, not guaranteed relevant. |
| 42 | Similarity threshold | Filter by chosen score, calibrated per representation/query population. |
| 43 | Hybrid retrieval | Combine sparse/lexical and dense candidates/ranks. |
| 44 | Reranking | Rescore shortlist for query relevance. |
| 45 | Context packing | Select evidence fitting generator input budget; preserve refs. |
| 46 | Context window | Input plus output token capacity, model/runtime-dependent. |
| 47 | Prompt augmentation | Include evidence and instructions with query. |
| 48 | Citation | Reference to source chunk/document/version, verify support and access. |
| 49 | Abstention | State insufficient evidence rather than guessing. |
| 50 | Precision@K | Relevant hits in first K divided by K (declare denominator). |
| 51 | Recall@K | Relevant hits in first K divided by all gold relevant. |
| 52 | Reciprocal rank | 1/rank first relevant, 0 if no hit. |
| 53 | MRR | Mean reciprocal rank over evaluation queries. |
| 54 | Faithfulness | Degree answer claims supported by provided evidence. |
| 55 | Answer correctness | Actual correct task response, compare reference and human judgment. |
| 56 | Gold dataset | Representative labeled query/evidence and expected outcomes. |
| 57 | Unanswerable query | No applicable authorized evidence; evaluate abstention separately. |
| 58 | SFT / LoRA | Model behavior adaptation, not live knowledge retrieval. |
| 59 | Fine-tuning vs RAG | Weight updates vs input evidence, complementary. |
| 60 | Structured retrieval | SQL/API/tool fetch of authoritative records under policy. |
| 61 | MCP | Standard integration protocol for tools/resources/prompts; not itself RAG. |
| 62 | Agentic RAG | Bounded dynamic retrieval/tool selection and response orchestration. |
| 63 | Graph RAG | Use graph-derived relational evidence for suitable queries. |
| 64 | ACL | Trusted access-control policy enforced before data reaches LLM. |
| 65 | Tenant isolation | Prevent cross-tenant retrieval, cache, storage or log leakage. |
| 66 | Indirect prompt injection | Untrusted source text attempts to override system behavior. |
| 67 | Index freshness | Derived index and metadata reflect allowed current source state. |
| 68 | Cache invalidation | Retract cached data when source/ACL/model/policy changes. |
| 69 | Retrieval latency | Time to encode/rank/fetch evidence; separate from generator TTFT. |
| 70 | Traceability | Correlate query, retrieval, prompt refs, response, version, eval and audit. |
