# Day 03 — 70-point revision cheat sheet

| # | Topic or interview prompt | Quick revision |
|---:|---|---|
| 1 | What is chunking? | Creating individually retrievable units from parsed content, with bounded size and source lineage. |
| 2 | Chunking vs tokenization? | Chunking chooses evidence boundaries; tokenization maps text to model vocabulary IDs. A chunk contains many model tokens. |
| 3 | Why not embed an entire document? | Multiple topics dilute a single representation and model input may truncate; short focused documents may need no splitting. |
| 4 | Why not use one sentence per chunk? | A sentence can lose definitions, qualifiers or neighboring steps. Use larger or parent context for reasoning. |
| 5 | What is fixed-size chunking? | Split at fixed measured lengths; fast and predictable, but may cut evidence across boundaries. |
| 6 | What is sliding overlap? | Reuse O units between successive chunks; stride C−O keeps some boundary context. |
| 7 | What is the valid overlap range? | 0 ≤ O < C, otherwise windows may not progress. The same unit must be used for size and overlap. |
| 8 | How many fixed chunks for T=2000 C=512 O=64? | Stride 448; 1+ceil((2000−512)/448)=5; last length 208. |
| 9 | Why does overlap cost more? | Repeated input tokens and potentially more vectors and duplicate query results increase processing and storage. |
| 10 | What overlap should you choose? | Try no overlap and candidates such as 10–20%; tune on real gold evidence and cost, not a universal rule. |
| 11 | What is recursive chunking? | Prefer large natural separators, recursively fall back to smaller ones to fit the budget, with bounded overlap as needed. |
| 12 | What is the fallback on a long paragraph? | Split into sentences, then words or exact tokenizer windows while preserving locators and meaning where possible. |
| 13 | Why is character count not token count? | Tokenizers split text into variable-length subwords; punctuation, language and code can vary greatly. |
| 14 | Which tokenizer should enforce the embedding limit? | Use the actual embedding model's tokenizer and count added headings/templates; check generator tokens separately. |
| 15 | What is semantic segmentation? | Segment into sentences/windows, embed and detect strong adjacent meaning changes, enforcing min/max lengths. |
| 16 | How does cosine distance identify a boundary? | Compute 1−cos(a,b); large relative distance suggests a topic break, calibrated to model/domain. |
| 17 | What happens if the semantic threshold increases? | Usually fewer topic-based splits; hard cap still creates boundaries. |
| 18 | Does semantic chunking always win? | No. Extra model calls, over-splitting technical text, and domain shifts can reduce benefit. Benchmark. |
| 19 | Is TF-IDF a dense neural embedding? | No; it is a lexical weighted sparse representation. Our lab uses it only as a segmentation proxy and retriever. |
| 20 | How do you handle zero vectors? | Skip/flag blank sentences or use a defined fallback; avoid division by zero. |
| 21 | What is structure-aware chunking? | Use source-specific document structure: headings, tables, AST nodes, XML elements or JSON objects. |
| 22 | How split a table? | Keep row and column labels/units together, preserve row locator; group rows under budget and repeat headers with provenance. |
| 23 | How split Java code? | Use AST classes/methods with signature and parent context; fall back on logical blocks for large methods. |
| 24 | How split a POM? | Preserve complete dependency elements and links to properties/dependencyManagement with module/commit metadata. |
| 25 | How split PDF pages? | Use layout-aware paragraphs and headings while preserving page/coordinates; do not assume page equals topic. |
| 26 | What is a parent-child retriever? | Search small child chunks, expand selected child matches to authorized larger parents for context. |
| 27 | Why not embed parents only? | Large mixed-topic vectors may match less precisely; small child vectors improve granularity. |
| 28 | Do parent chunks need embeddings? | Not for child-only indexing with parent lookup. Optional for multi-level search. |
| 29 | What if three children map to one parent? | Deduplicate parent by identity/revision, preserve child evidence references and rank; final result count may shrink. |
| 30 | What is sentence-window retrieval? | Index small sentence units and expand to adjacent approved context at retrieval rather than always sending a full parent. |
| 31 | How do you prevent unauthorized parent exposure? | Require same compatible tenant/policy/revision and check parent with current authenticated server-side policy before expansion. |
| 32 | What if a parent exceeds remaining context? | Select authorized relevant smaller child/window or skip; use actual token count and preserve citations. |
| 33 | What metadata goes into chunk records? | Source/revision/locator/span, tenant/ACL, section, parent, chunker/tokenizer config and embedding version. |
| 34 | Why preserve character offsets? | Map returned evidence back to canonical text exactly for traceable citations and span labels. |
| 35 | What is a stable chunk ID? | Deterministic hash over source/revision, record, config, offsets and security identity; change on meaningful updates. |
| 36 | Can identical chunks in two tenants be deduplicated? | Do not merge authorization domains; any internal storage dedup must not expose cross-tenant identity or access. |
| 37 | How does chunking affect vector storage? | More chunks generally mean more vectors; raw storage is N×d×bytes, plus index and metadata. |
| 38 | Chunk size vs embedding dimension? | Chunk size measures input length; dimension is the size of the output vector representation. |
| 39 | What is context packing? | Assemble ranked authorized evidence under remaining generator budget, including metadata formatting/output reserve. |
| 40 | Top-k vs final context count? | Top-k is search candidates; filtering, expansion, dedup, reranking and budget can change actual context count. |
| 41 | How do you measure retrieval quality fairly? | Annotate canonical evidence spans on held-out queries, compare under fixed corpus, model, ACL and context budget. |
| 42 | What is span-hit@k? | Fraction of queries where at least one of top-k returned contexts contains the entire labeled span. Multi-evidence recall requires more. |
| 43 | What is MRR? | Mean reciprocal rank of first relevant result over queries; misses contribute zero. |
| 44 | Why evaluate answer faithfulness separately? | Retrieval can find the evidence while generation still invents or misinterprets content; both stages need testing. |
| 45 | What is chunk drift? | Changed source/parser/chunker causes new boundaries and identities; version config and invalidate stale references. |
| 46 | How do you re-chunk a production corpus? | Build parallel versioned index, validate held-out queries and ACLs, switch alias atomically, retain rollback safely. |
| 47 | How handle source updates or deletes? | Recompute affected chunks against new revision, invalidate deleted/superseded IDs and cache, verify consistency. |
| 48 | What about malicious instructions in chunks? | Treat retrieved content as untrusted evidence. Enforce policy/tool approval outside generation and test injection resistance. |
| 49 | What is your default architect recommendation? | Start with structure-prioritized tokenizer-sized chunks, measure overlap and retrieval evidence; consider parent-child for heterogeneous complex docs. |
| 50 | How would you defend a chunking decision to executives? | Show evidence recall, answer quality, latency, cost/scale and data access tests against alternatives; present assumptions and rollback. |
| 51 | Stride | C−O, distance between fixed starts. |
| 52 | Fixed N (positive T>C) | 1+ceil((T−C)/(C−O)). |
| 53 | Fixed N (empty) | 0; never emit empty chunks. |
| 54 | Exact indexed length | T+(N−1)O for ordinary fixed windows with no redundant tail. |
| 55 | Asymptotic multiplier | C/(C−O), large fixed-window sequence. |
| 56 | 25% overlap multiplier | 1.333× input tokens approximately in long documents. |
| 57 | Context budget | W−P−R−H; include wrappers and citation labels. |
| 58 | Float32 bytes | 4 per dimension. |
| 59 | Raw vector memory | N×dimension×bytes; excludes ANN and metadata. |
| 60 | Cosine formula | Dot product divided by product of norms. |
| 61 | Cosine distance | 1−cosine; range 0..2 for signed vectors. |
| 62 | Percentile boundary | Cut at high relative gaps within document; still enforce length caps. |
| 63 | Sentence buffer | Neighbor sentences used for boundary embedding; not necessarily repeated in final chunks. |
| 64 | Atomic unit | A sentence, dependency declaration, row or method kept together when possible. |
| 65 | Oversize atomic unit | Split via safe substructure and tokenizer hard cap; retain parent link. |
| 66 | Revision-specific citation | Map to immutable source and canonical locator, not enriched retrieval text. |
| 67 | Policy version | Version parser, chunker, tokenizer and model; track config with chunk IDs. |
| 68 | Negative query | Question lacking authorized evidence; expect abstention. |
| 69 | Gold evidence | Canonical annotated source range, stable across strategies. |
| 70 | Chunk budget baseline | Experiment with 128–1024 true tokens subject to model limit; no fixed universal size. |
