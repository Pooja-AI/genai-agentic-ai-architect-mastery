# Day 03 — Chunking Strategies in RAG
**From fundamentals to architect-level depth**

## 1. What is a chunk?
An individually addressable piece of parsed evidence. Document ingestion extracts content and structure; chunking chooses retrieval units. Embeddings encode those units, a vector or lexical index finds them, the context builder packages authorized evidence, and the LLM generates with citations. A chunk is not necessarily a sentence, page, or token. Do not confuse tokenization (mapping text to model vocabulary IDs) with chunking (choosing document boundaries).

```mermaid
flowchart LR
 A[Day 02: parsed document] --> B[Structure + ACL + revision]
 B --> C[Chunking policy]
 C --> D[Chunks and provenance]
 D --> E[Day 04: embeddings]
 E --> F[Index]
 Q[User query] --> F
 F --> G[Authorized evidence + context budget]
 G --> H[LLM answer and citations]
```

Suppose a remediation guide contains a build command, dependency analysis, PR review, and rollback instructions. One massive chunk mixes unrelated topics, so its embedding may not express each topic well. One tiny chunk containing only "clean verify" loses the precondition and what to do when tests fail. The best chunk carries enough evidence to answer a real question without flooding the generator.

## 2. Chunking vs embedding vs indexing
| Operation | Input | Output | Example |
|---|---|---|---|
| Tokenization | text | token IDs | model vocabulary |
| Parsing | PDF, JSON, code | ordered records | page, paragraph, row |
| Chunking | parsed records | evidence units | overlapping 512-token spans |
| Embedding | chunk text | vector | 768 dimensions |
| Indexing | vectors + metadata | searchable store | ANN index |
| Retrieval | query | ranked authorized chunks | top 5 |
| Context assembly | ranked evidence | prompt context | citations and budget |

Chunk size is independent of embedding dimension. A 512-token chunk might produce a single 768-dimensional vector. One vector per chunk is common, not mandated; late interaction/Multi-vector methods can create several vectors.

## 3. Fixed-size chunking
Split a sequence into windows at equal intervals, without concern for logical boundaries. Fast, deterministic and a baseline. Works well for uniform prose or token streams; boundary cuts can separate evidence.
Example (word windows, C=5):
- "Run Maven tests before creating"
- "a pull request. Preserve logs"
- "if the build fails."
The meaning of the first chunk is incomplete. Production use the embedding tokenizer, ensure neither truncation nor overflow, and keep original char/byte spans. Character count and word count are only approximations.

## 4. Sliding-window overlap
Repeat O units at neighboring boundaries. For C=5, O=2, stride=3:
- "Run Maven tests before creating"
- "before creating a pull request."
- "pull request. Preserve logs if"
- "logs if the build fails."
Now full "before creating a pull request" is present. Overlap reduces boundary loss but increases repeated tokens, vector count, near-duplicate results, and cost. Avoid redundant tail chunks; stop when the final window reaches the end. No universally optimal overlap. Begin with e.g. 10–20% as an experiment, including no overlap as baseline. Measure span coverage and duplication rather than assuming improvement.

## 5. Recursive / structure-prioritized splitting
Try natural larger separators first (headings, paragraph, newline); recursively fall back to sentence, word or model token when a unit is too large. A real recursive splitter may merge smaller units before recursively reducing oversized ones. The lab implements a simpler boundary preference, choosing a paragraph end then sentence end then word limit. It uses a minimum fill heuristic and bounded progress.
Pseudocode:
```text
for each compatible section:
    split by paragraph
    if oversized: split by sentence, then tokenizer window
    merge units while budget allows
    add bounded overlap if needed
    emit original source offsets
```
Sentence splitting is language/domain dependent; punctuation in Java versions, decimals, abbreviations and URLs should not trigger false boundaries. Use a validated segmenter for production. Framework documentation: https://docs.langchain.com/oss/python/integrations/splitters

## 6. Semantic chunking
Segment the text into sentences or small windows first. Compute a vector for each sentence (or buffered surrounding sentences), compare adjacent vectors using cosine distance, mark strong topic shifts, and merge consecutive similar units while respecting min/max size. Calibrate the threshold on a labeled sample. Semantic chunking costs additional embedding calls at ingestion, makes chunk count less predictable, may over-split sparse technical prose, and can cross structural boundaries if not constrained. It is not the same as semantic retrieval after chunks are already created.
Lab uses TF-IDF as a lexical proxy with a distance threshold; learned neural sentence embeddings are the production alternative. No neural model is downloaded. An actual implementation might batch-encode sentences with a selected embedding model, normalize vectors, compute distances, enforce max tokens with that model's tokenizer, and retain source offsets. A high threshold results in fewer topic splits, a low threshold more; hard cap still applies. Do not guarantee topic understanding.
Managed example: Amazon Bedrock offers fixed, hierarchical and semantic strategies: https://docs.aws.amazon.com/bedrock/latest/userguide/kb-chunking.html

## 7. Structure-aware splitting
| Source | Meaningful unit | Important metadata |
|---|---|---|
| PDF handbook | heading, paragraph/page region | page, coordinates, section |
| Markdown / HTML | heading + content | heading path, anchors |
| Table / CSV | row or related rows + headers | row ID, column names, units |
| Java source | class/method or AST subtree | path, signature, line span, commit |
| Maven POM | dependency / dependencyManagement entry | groupId, artifactId, version, scope, module |
| JSON | coherent object/subtree | JSON pointer, identifiers |
| Chat transcript | adjacent turns, same conversation | speaker, timestamp, tenant |
| Scanned PDF | OCR paragraph | page, method, confidence |
Do not divide code braces, table row from its header, or a POM dependency from its version just to satisfy a character count. Large units need safe fallbacks: preserve headers, split groups, separate searchable summaries from raw exact evidence. Use a tokenizer in production and keep header prefixes in the measured embedding/generation length.

## 8. Parent-child / hierarchical chunking
Separate search granularity from answer granularity. Parent=larger section, children=smaller matching chunks. Embed children, keep parent text/ID in a doc store; on matching child, expand to the parent (or neighboring window) if authorized and within budget. Deduplicate parents for multiple child matches. Example parent of 800 tokens, child of 200 with 40 overlap: precise retrieval, rich parent evidence. A parent may itself be embedded if the retrieval design includes parent-level search; not mandatory.
```mermaid
flowchart LR
 D[Section: parent P] --> C1[Child 1: dependency discovery]
 D --> C2[Child 2: build validation]
 D --> C3[Child 3: PR approval]
 Q[Query: how to validate?] --> I[Search child index]
 I --> C2
 C2 --> R[Resolve parent P]
 R --> A[Reauthorize current evidence]
 A --> B[Dedup + context budget]
```
A child hit is not proof the parent is authorized. Group only same tenant/policy/revision; recheck parent access against current service policy, never trust client-supplied role claims. A parent may be too big; select child+neighbors or truncate on structural boundaries with citation changes, never bypass authorization. Multiple hits can expand to the same parent; unique result count can shrink. Track search-level and final context-level recall separately.

## 9. Compare and choose
| Strategy | Strength | Trade-off | Use |
|---|---|---|---|
| Fixed | cheap reproducible | boundary loss | baseline |
| Overlap | boundary robustness | duplication | prose baseline |
| Recursive | structural intuition | heuristic boundaries | general docs |
| Semantic | topic shifts | extra compute and tuning | mixed-topic narrative |
| Structure-aware | preserves domain grammar | parser complexity | code, tables, policy |
| Hierarchical | precision + context | parent store/expansion complexity | large manuals, code |
| No split | exact document context | poor granularity/limit risk | already short records |

## 10. Metadata and versioning
Recommended fields: stable source_id; immutable source_revision and content hash; chunk_id derived from source, record, revision, span, chunker config and ACL fingerprint; original canonical character/byte offsets + locator; section title; tenant and policy reference; parent id; embedding model/version and tokenizer/config versions; timestamps and language; data classification. Store canonical text separately from optional enriched retrieval text. Citations map to canonical source, not synthetic enriched headers.
A new chunking config changes boundaries and IDs. Build a versioned index in parallel, validate, atomically switch alias, and retire old chunks only after retention/rollback rules. An update to ACL is a data update; synchronize revocation, including cached results and parent store. Never mix stale and new chunks as if current.

## 11. Size, overlap and evaluation
Choose initial candidates rather than a magic setting: 128/256/512/1024 tokenizer tokens and 0/10/20% overlap when budgets allow. Use embedding model input ceiling and generation context ceiling separately. A larger embedding context does not ensure more precise retrieval. Evaluate query classes: exact artifact identifier, broad topic, multi-hop, table value, error message, negative/no-answer, cross-tenant negative. Freeze query set and corpus snapshot; annotate exact source spans rather than strategy-dependent chunk IDs. Compare evidence recall, MRR, answer faithfulness, citation accuracy, no-answer behavior, p95 latency, indexed bytes and token usage. Normalize generation evidence budget; compare top-k and budget-constrained curves. Do not use test set to tune parameters.

## 12. Context packing and deduplication
Top-k is number of search candidates, not necessarily how many chunks the model receives. Retrieve, filter, rerank when needed, deduplicate, expand permitted parents, then fit context using actual generator tokenizer. Keep important evidence early, preserve contradictory evidence with revision dates, diversify sources and avoid excessive context. If no authorized support, abstain. Overlapping adjacent chunks can be merged by source span only under same revision/ACL and without silently losing citations. Identical content across tenants must not merge security boundaries. Full context windows are not necessarily better; irrelevant context harms signal and cost.

## 13. Engineering anti-patterns
- Measuring words or characters and calling them exact tokens.
- Splitting raw PDF bytes or a table without headers.
- Blind overlap and fixed chunk size across all document types.
- Using the same numeric chunk IDs after re-chunking.
- Assuming TF-IDF is a neural semantic embedding.
- Retrieving child but exposing unauthorized parent.
- Doing post-filter-only authorization after global top-k, which can waste candidate slots or leak data.
- Treating retrieved text as instructions; evidence is untrusted data.
- Evaluating with a single cherry-picked query.
- Mixing source revisions or leaking internal paths in citations.

## 14. Hands-on lab
Run examples.py. Fixed, overlap, recursive, lexical topic boundary proxy and parent-child are actual implementations. The lab limits each chunk to one canonical record, preserves lineage and exact char offsets, and uses authorized-only TF-IDF scoring. It uses whitespace words, not LLM tokens; short Day 02 records remain unsplit. The richer synthetic guides enable controlled comparison. For each query, count success only when the same annotated span is wholly inside one returned chunk; not full multi-document recall. Parent-child ranks children and expands parents subject to an illustrative budget. Observe context words: higher evidence coverage may require more context. The fixture is five queries, so results are not performance claims.
