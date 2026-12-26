# Day 04 — 70-point revision cheat sheet

| # | Topic | Quick answer |
|---:|---|---|
| 1 | What is a retrieval embedding? | A vector representation trained or constructed to support relevance/similarity retrieval; retain original evidence separately. |
| 2 | Is an embedding a compressed document? | It is a lossy representation, not reversible text compression or a guaranteed fact store. |
| 3 | Token embedding vs contextual embedding? | Token lookup is a learned row of model parameters; contextual states are activations depending on the sequence. |
| 4 | Token embedding vs document embedding? | Lookup represents one vocabulary token at model hidden size; retrieval embedding represents an entire query/chunk via trained aggregation. |
| 5 | What is embedding dimension? | Number of scalar coordinates in output vector; independent of chunk token count. |
| 6 | What is a sparse embedding? | Many zero values, often term-indexed weights; TF-IDF and learned sparse models are examples. |
| 7 | What is a dense embedding? | Usually most coordinates nonzero; learned vectors or low-rank projections capture relationships. |
| 8 | What is one-hot encoding? | A vocabulary-length vector with one active coordinate; exact identity but no learned semantic geometry. |
| 9 | What is TF-IDF? | Term-frequency/inverse-document-frequency weighting; lexical representation with common terms downweighted. |
| 10 | What is BM25? | A lexical ranking function with frequency saturation and length normalization, distinct from TF-IDF. |
| 11 | What is Word2Vec? | Static word-vector learning by predicting words/context with CBOW or skip-gram. |
| 12 | How does GloVe differ from Word2Vec? | GloVe fits global co-occurrence relations; Word2Vec uses prediction-based local context objectives. |
| 13 | What is FastText? | Static word representation using character n-gram features to help morphology/unseen word forms. |
| 14 | What is LSA? | Truncated SVD projection of term-document features into a low-rank dense space; corpus-specific and lossy. |
| 15 | Why does contextual embedding matter? | Same token can represent different meanings according to its surrounding sequence and position. |
| 16 | Does BERT automatically give strong sentence embeddings? | No; pooling and retrieval-specific training/objective matter. Use task-trained models and evaluate. |
| 17 | How is a retrieval embedding produced? | Tokenize, encode contextual states, pool/project as specified, optionally normalize, output vector(s). |
| 18 | What is masked mean pooling? | Average valid contextual token states while excluding padding; handle empty inputs explicitly. |
| 19 | What is CLS pooling? | Select a special token's trained contextual representation; effective only if model/training supports it. |
| 20 | What is projection? | Learned mapping from hidden dimension to retrieval dimension; e.g. 768×384 matrix. |
| 21 | Why L2-normalize? | Unit vectors allow cosine via dot and consistent norm, when contract calls for it. |
| 22 | What if vector norm is zero? | Cosine undefined; reject/abstain or explicit fallback, never divide blindly. |
| 23 | Cosine vs probability? | Cosine measures angle similarity; not calibrated answer correctness or probability. |
| 24 | What is a bi-encoder? | Separate query and document encodings into jointly compatible space; precompute docs for fast search. |
| 25 | Does dual encoder share weights? | May share or use independently parameterized towers trained jointly; compatibility is essential. |
| 26 | What is a cross-encoder? | Jointly consumes query/document and scores relevance; useful to rerank candidates, more expensive per pair. |
| 27 | What is late interaction? | Precompute multiple token vectors and score fine-grained token matches at query time. |
| 28 | Symmetric vs asymmetric retrieval? | Same-level text similarity vs short query to longer evidence; asymmetric models may require separate prompts/towers. |
| 29 | Why use encode_query/encode_document? | Applies model-specific query/document prompts and task settings where supported. |
| 30 | What is contrastive learning? | Optimize matching pairs to outrank negatives in representation space. |
| 31 | What are in-batch negatives? | Other documents in batch are candidate negatives for a query; needs correct labels/duplicate control. |
| 32 | What is temperature in InfoNCE? | Positive scalar scales logits by inverse temperature, affecting sharpness and gradients. |
| 33 | What is hard negative mining? | Find confusable but genuinely irrelevant documents, e.g. same artifact different question. |
| 34 | What is a false negative? | Relevant passage incorrectly labeled negative; penalizes correct retrieval and hurts training. |
| 35 | What is triplet loss? | Margin objective requiring positive similarity above negative by a set gap (or distance analogue). |
| 36 | Why might low training loss not mean good retrieval? | Training overfit, false negatives, distribution shift, narrow features; measure held-out recall/MRR. |
| 37 | What is metric learning? | Learning representations whose distances/angles support desired similarity or relevance. |
| 38 | Does larger embedding dimension guarantee quality? | No; task, data, training and architecture matter; dimension affects cost and can lose information if reduced. |
| 39 | How choose max sequence length? | Use model tokenizer/model limit, include prefixes/special tokens; avoid silent truncation of chunk evidence. |
| 40 | How do query/document models stay compatible? | Pin trained pair, preprocessing, model revision, dimensions, metric/normalization; arbitrary equal-dim models differ. |
| 41 | What is embedding drift? | Changes in representation or relevant data distribution from model/preprocessing/corpus; monitor labeled performance. |
| 42 | How to migrate an embedding model? | Re-embed corpus into separate versioned index, shadow eval, route matching query encoder, atomic switch and policy-safe rollback. |
| 43 | How calculate raw vector storage? | N×d×bytes per scalar; exclude index graph, text, replicas and metadata. |
| 44 | How handle embedding privacy? | Treat both text and vectors as sensitive; ACL, encryption, access logging, residency and approved provider terms. |
| 45 | When prefer local inference over hosted? | For privacy/control/offline requirements if capacity and operational economics work; compare against approved hosted options. |
| 46 | How evaluate an embedding model? | Domain held-out labeled queries, recall@k/MRR/nDCG, exact IDs, multilingual and negatives, latency/cost. |
| 47 | What is MTEB useful for? | Public embedding model benchmark shortlisting; domain eval is still required. |
| 48 | Why hybrid retrieval for Maven libraries? | Dense handles semantic paraphrases; lexical and metadata filters preserve precise group/artifact/version and identifiers. |
| 49 | How prevent cross-tenant retrieval? | Server-side authorization/filtering in index and canonical store; validate current ACL, cache and citations; no client-trusted roles. |
| 50 | What is your architect recommendation? | Select using measured domain relevance, compatible contracts, operational budget, security and migration plan, not brand or dimension alone. |
| 51 | Lookup size | Vocabulary V × hidden h parameters (e.g. 50,000×768). |
| 52 | Contextual feature shape | Batch × sequence × hidden. |
| 53 | Pooled output shape | Batch × hidden before optional projection. |
| 54 | Projection output shape | Batch × retrieval dimension. |
| 55 | Masked mean formula | Sum valid states / number valid tokens. |
| 56 | Euclidean vs cosine | For unit vectors, squared L2 = 2−2cos. |
| 57 | InfoNCE logit | q_i dot d_j / temperature. |
| 58 | InfoNCE gradient | For scaled logits, (softmax−I)/batch size. |
| 59 | Batch score shape | B×B for B paired query and document examples. |
| 60 | Uniform CE baseline | log(B) if all B logits equal. |
| 61 | Multiple positives | Use labels/masks or compatible objective so other relevant passages aren't negative. |
| 62 | No-answer behavior | Abstain when no supported authorized evidence; threshold calibrated on held-out data. |
| 63 | Embedding cache key | Content/revision + model/preprocess contract + required policy boundary. |
| 64 | Version contract | Model weights, tokenizer, prefixes, projection/pooling, dimension, normalization, metric/dtype. |
| 65 | Batching trade-off | Throughput vs queue latency/memory; batch by token count. |
| 66 | Out-of-vocabulary | Toy word-feature models return zero for entirely unknown terms, contextual subword models differ. |
| 67 | MiniLM example | all-MiniLM-L6-v2 model card: 384 dimensions; default truncation beyond 256 word pieces. |
| 68 | Float32 capacity | 4 bytes per vector coordinate. |
| 69 | Float16 capacity | 2 bytes per coordinate; evaluate quality/resolution impact. |
| 70 | Recall@k (one gold) | Fraction of queries whose gold document appears in top k. |
