# Day 04 — Embedding models for Retrieval-Augmented Generation
## 1. Absolute fundamentals
A retrieval embedding is a numeric representation designed to place text with related meaning or relevance near one another in a learned vector space. It is not a reversible database encoding, not a probability, not a compressed copy from which every fact can be reconstructed, and not guaranteed to preserve exact identifiers, negation, time, or numerical values. Keep the original evidence. Dense embeddings can have hundreds or thousands of dimensions whose individual coordinates generally have no simple human-readable label.

Example: “find indirect dependencies” and “trace the transitive library path” share few words, but a well-trained retrieval model can place them near one another. “upgrade a transitive artifact” and “do not upgrade a transitive artifact” may also be near one another; retrieval is not logical entailment. Validate actual evidence. Compare exact artifact identifiers with lexical search as well.

```mermaid
flowchart LR
 A[Day 03: chunk + lineage] --> B[Document encoder]
 B --> C[Vector + embedding version]
 C --> D[Index]
 Q[User query] --> E[Query encoder]
 E --> D
 D --> F[Ranked authorized evidence]
 F --> G[Context assembly and LLM]
```

## 2. Token embeddings versus retrieval embeddings
| Concept | Input | Output | Role |
|---|---|---|---|
| Token embedding matrix | token ID | hidden-size vector | learned lookup in a transformer |
| Contextual token hidden state | sequence and position | vector per token per layer | context-dependent representation |
| Retrieval embedding | query or chunk | one vector or multiple vectors | optimized for matching |
| LLM logits | final hidden state | vocabulary scores | next-token generation |
| LLM model parameters | weights | not query embeddings | define computation |

Token embeddings are parameters learned during training. Contextual hidden states are activations, not new model weights. Same token "spring" has the same lookup row, but its contextual state differs in Spring Framework vs spring season. Retrieval models aggregate context, normally use a trained encoder plus pooling/projection, and are optimized for a retrieval objective. Simply averaging a chat LLM's token lookup vectors is not equivalent to a trained retrieval model.

## 3. Evolution of text representation
| Method | Representation | Captures | Limitation |
|---|---|---|---|
| One-hot | sparse vocabulary size | token identity | no semantic geometry |
| Bag of words / TF-IDF | sparse weighted terms | term occurrence, rarity | limited paraphrase/order handling |
| Word2Vec | dense static word vectors | learned co-occurrence relations | one vector per word form |
| GloVe | dense static word vectors | global co-occurrence structure | context-insensitive |
| FastText | word/subword vectors | morphology, character n-grams | limited contextual semantics |
| LSA / SVD | dense low-rank projection | corpus co-occurrence | sparse vocabulary and fit limitations |
| BERT-style encoder | contextual token features | bidirectional context | base model alone not necessarily optimized for retrieval |
| Sentence / retrieval encoder | trained sentence or passage vectors | relevance across phrasing | domain, language, length limits |
| Learned sparse e.g. SPLADE | vocabulary-weighted sparse vector | expansion and term matching | sparse index and token expansion costs |
| Late interaction e.g. ColBERT | per-token vectors | fine-grained token matching | higher storage/compute |

Classical TF-IDF: TF is term frequency, IDF downweights common terms (formula depends on smoothing convention). Unit-normalized TF-IDF vectors can be matched by dot product. BM25 is a distinct lexical ranking function with saturation/length normalization; learn Day 08. LSA projects TF-IDF onto learned low-rank factors and can relate co-occurring terms, but can lose rare identifiers. Word2Vec CBOW predicts target from context, skip-gram predicts context from target. GloVe fits word/context co-occurrence; FastText uses subword features. These are not contextual sentence encoders. Dense and sparse are representations, not simply “semantic vs keyword.”

## 4. Internal architecture of a Transformer retrieval model
1. Apply model tokenizer including required prefixes and special tokens; check maximum sequence length, reserve tokens for instructions.
2. Lookup embeddings and add/apply positional information as architecture defines.
3. Transformer encoder layers create contextual hidden states [batch, seq, hidden].
4. Pool with trained strategy (CLS, masked mean, last valid token or attention pool).
5. Optional projection changes output dimension; optional L2 normalization.
6. Store output with dimension/metric/precision/version and chunk lineage.

Do not assume all models are bidirectional encoders: decoder-only models can be adapted for embeddings. Do not assume all use CLS or mean pooling. Follow the exact model card. Query/document prompts may differ; incorrectly using identical prefixes when asymmetrically trained can lower quality. Max input token budget is model-specific and includes prefix/special tokens; truncation can silently drop important tail evidence. Batch padding must be masked. Position information is not the same as pooling.

## 5. Pooling, dimensions and similarity
Masked mean: sum valid contextual token vectors divided by valid count. CLS: use trained special-token output. Last-token: selected token (not padded end). Weighted training can learn which tokens matter. Projection from hidden 768 to output 384 is a matrix multiplication, not vocabulary reduction. A 400-token chunk can yield one 384-dimensional retrieval vector, as can a 100-token chunk; variable text length, fixed output dimension for a given model configuration.
L2 normalize when model contract uses cosine; dot equals cosine on unit vectors. Raw dot also includes magnitude; some models deliberately train for raw dot. Normalize consistently on both sides or preserve contract. Cosine is undefined for zero vectors; reject/abstain. Day 05 goes deeper into geometry and metric.

## 6. Bi-encoder versus cross-encoder versus late interaction
| Approach | Computation | Precompute documents? | Use |
|---|---|---|---|
| Bi-encoder / dual encoder | query and document separately mapped into compatible space | Yes | first-stage fast retrieval |
| Cross-encoder | joint query-document input produces relevance score | No full joint score precomputed | expensive second-stage reranking |
| Late interaction | separate token vectors, compare token matches at query time | Yes, multiple vectors | fine-grained retrieval |
Bi-encoder can share weights (Siamese) or use distinct encoders trained jointly as a compatible pair; different towers are valid. Not valid: arbitrary unrelated query and doc models with same dimensionality. Cross-encoder attends across the pair and often improves relevance, not automatically always; rerank limited candidates. Late interaction often aggregates per-query-token best document-token matches and increases index/computation.

## 7. Contrastive learning
Training uses positive query-document pairs, negatives, and sometimes relevance labels. A batch of B unique positives supplies B−1 candidate negatives per query (assuming others are actually irrelevant). Score matrix is B×B. Temperature-scaled cross entropy pulls positives toward higher scores than negatives. Learn with backprop, not manual coordinate labels. Reciprocal or symmetric loss optionally adds document-to-query term. Larger batches can improve negative diversity but increase memory and false negatives.
Hard negatives: exact library same domain but different version/question; difficult and verified irrelevant. Random negatives may be too easy. False negatives: alternate correct documentation passage accidentally treated as wrong. Avoid duplicate/near-duplicate positives and mask/label multiple true positives. Use split by source/time/task, no eval contamination. Train L2-normalized dot for cosine model, consistent inference.
Triplet loss compares relative similarity with margin. Distillation trains a faster encoder using a stronger teacher's scores; validate teacher bias and domain shift. Fine-tuning needs relevant pairs and negatives, reproducible config, held-out data. Do not infer good search from low training loss.

## 8. Retrieval model families and selection
Example official model card: all-MiniLM-L6-v2 outputs 384 dimensions; long input beyond 256 word pieces is truncated by default. It is an example of compact sentence embeddings, not a blanket enterprise choice. See https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2.
Other candidates to research by exact pinned version: BGE, E5, GTE, Jina, Nomic, multilingual sentence transformers, hosted embedding APIs. Their dimensions, maximum lengths, licensing, language coverage, query prefixes, normalization and availability differ. Do not treat brand/family as a stable contract.
Model selection use domain relevance judged queries, multilingual slice, identifiers/code, long vs short text, hard negatives and no-answer questions; compare recall, MRR, nDCG, latency p95, throughput, cost, dimensions/storage, model license and data residency. Public benchmarks such as MTEB help shortlist but aren't substitutes for enterprise eval. Greater dimensions or model size do not guarantee better quality. For asymmetric search, query is short and document typically longer; symmetric similarity often compares same-level texts. Follow encode_query and encode_document conventions where trained.
Official Sentence Transformers docs: https://www.sbert.net/examples/sentence_transformer/applications/semantic-search/README.html and https://www.sbert.net/docs/package_reference/sentence_transformer/losses.html.

## 9. Local versus hosted deployment
| Option | Trade-offs |
|---|---|
| Hosted API | managed compute and batching; network latency, quota, cost, data handling/provider terms |
| Local CPU | local control, simple small models; throughput may be limited |
| Local GPU | batch throughput, operational cost, capacity, model serving |
| Hybrid | local sensitive corpus, approved hosted public data; separate explicitly compatible index spaces/policies |
Evaluate exact provider terms before sending corporate content. Embedding vectors can reveal information through inference attacks or similarity; treat them as sensitive. Encrypt data, enforce ACLs and tenant isolation in retrieval, protect logs/caches, secrets and network. Never assume embeddings anonymize raw text.

## 10. Model versioning and migration
A vector space is an embedding contract: model ID and immutable version/weights, tokenizer and max length, query/document preprocessing, pooling, dimension, normalization, dtype, metric and chunk revision. The same dimension does not imply compatible geometry. Embed both with same trained pair/version. Store manifest, stable chunk ID, revision, tenant and ACL policy. Embedding cache keyed by content+model/preprocessing and appropriate access controls. New model generally requires re-embedding documents, new index, shadow eval, alias switch; can dual-read only if query encoded separately and results fused by ranking with policy. Never concatenate old/new vectors and compare directly unless explicitly designed jointly. Version query service alongside index. Rollback requires routing both model and index, without resurrecting revoked sources. Monitor drift, distribution, OOD, truncated fraction, zero/NaN, embedding latency, recall, and index freshness.

## 11. Hands-on experiment
Offline code fits TF-IDF on synthetic training pairs only, then LSA (8-dimensional SVD) and trains an 8-dimensional linear dual encoder using normalized contrastive loss. Separate query/document matrices are optimized jointly using gradient through normalization. Held-out eight synthetic query/doc wordings share training topic/vocabulary. Compute exact authorized cosine/dot ranking. Results illustrate that the small learned model can overfit despite falling loss. This is not a pretrained Transformer or broad semantic benchmark. Optional script shows genuine MiniLM inference with Sentence Transformers, not executed here. Use the official model card to check truncation and verify local environment.
Day 03 sample chunks are embedded using the trained demonstration encoder, retaining chunk IDs, revisions, tenant/roles, and a model fingerprint. These raw vectors only work with corresponding model contract; no production DB is created.
