# Day 08 — 70-point revision cheat sheet

| # | Recall prompt | Answer |
|---:|---|---|
| 1 | What is sparse retrieval? | A query and document are represented by a small number of active vocabulary terms; a postings index retrieves shared terms efficiently. |
| 2 | What is dense retrieval? | A learned encoder maps inputs to typically dense fixed-length vectors; similarity search retrieves nearest candidates. |
| 3 | What is an inverted index? | A term-to-postings mapping, often storing document IDs, frequencies and positions. |
| 4 | What is a forward index? | A document-to-terms representation useful for document operations; inverted is better for lookup by term. |
| 5 | What is a posting? | An entry associating a term with a document and optionally counts, positions and offsets. |
| 6 | What is TF? | The number of occurrences of a term within a document; variants normalize or transform it. |
| 7 | What is DF? | The number of distinct corpus documents containing a term; repeated instances within one doc count once. |
| 8 | What is IDF? | A corpus rarity weight that increases the relative contribution of terms occurring in fewer documents. |
| 9 | What is TF-IDF? | A representation weighting document terms by local frequency and corpus rarity, often compared by cosine. |
| 10 | What is BM25? | A probabilistic-IR-inspired lexical ranking function using rarity, saturated TF and length normalization. |
| 11 | Give the positive BM25 IDF formula. | ln(1+(N-df+0.5)/(df+0.5)), equal to ln((N+1)/(df+0.5)). |
| 12 | What is the BM25 TF factor? | f*(k1+1)/(f+k1*(1-b+b*dl/avgdl)) in this educational variant. |
| 13 | Why use log in IDF? | It compresses large rarity ratios and decreases smoothly as DF increases. |
| 14 | Why does BM25 reward repeated terms less? | The factor approaches k1+1, so additional occurrences have diminishing marginal benefit. |
| 15 | What does k1 control? | The rate of saturation; larger values usually reward additional term frequency more. |
| 16 | What does b control? | How much relative document length adjusts the TF denominator. |
| 17 | What happens with k1=0? | Present terms have factor 1 and absent ones contribute zero; no frequency or length effect. |
| 18 | What happens with b=0? | Document length is removed from the normalization term. |
| 19 | What happens with b=1? | The length adjustment uses the full ratio dl/avgdl. |
| 20 | What if dl=avgdl and f=1? | The factor is 1 for any valid k1, regardless of b. |
| 21 | Why is BM25 not a probability? | It is a sum of query- and corpus-relative weights without calibrated probability mapping. |
| 22 | Do scores compare across queries? | Not reliably, because lengths, matched terms and rarity change. |
| 23 | Why might two search engines differ in BM25 score? | Analyzer, variants, encoded norms, fields, boosts and distributed term statistics differ. |
| 24 | What is a text field? | An analyzed field intended for token-based full-text search and ranking. |
| 25 | What is a keyword field? | An entire value preserved as a single exact term, subject to configured normalization. |
| 26 | Why store Maven GAV separately? | Exact artifact and version identity should not depend on a tokenizer or partial lexical overlap. |
| 27 | What does an analyzer do? | It transforms input into searchable tokens through tokenization and optional normalization, stemming or filters. |
| 28 | What is stemming risk? | It may conflate technically distinct terms; avoid aggressive analysis on IDs. |
| 29 | How does Boolean AND work? | Intersect postings of analyzed query tokens; require every term to be present. |
| 30 | How does Boolean OR work? | Union postings; any matching token can produce a candidate. |
| 31 | How does phrase retrieval work? | Use postings positions to require ordered contiguous terms or configured slop. |
| 32 | Why not remove all stopwords? | Some are meaningful in phrases, codes or domain terms; evaluate analyzer choices. |
| 33 | What is learned sparse retrieval? | A learned model produces sparse vocabulary weights, potentially expanding related terms without exact literal match. |
| 34 | How does synonym expansion help? | It bridges controlled vocabulary mismatch, but can add irrelevant candidates; test carefully. |
| 35 | What is a typical lexical failure? | A paraphrase shares no useful indexed term, leaving no candidate. |
| 36 | What is a dense failure? | An embedding model may blur precise versions or symbols, or fail under domain shift. |
| 37 | What is WAND/block-max WAND? | Top-k pruning approaches using score upper bounds on postings or blocks. |
| 38 | What are index segments? | Typically immutable searchable units merged over time; deletions are reconciled during maintenance. |
| 39 | What is shard-level scoring risk? | Local statistics can vary across shards; check ranking stability and distributed scoring strategy. |
| 40 | What is Recall@k? | Fraction of relevant documents retrieved in top k; average over queries. |
| 41 | What is MRR? | Mean reciprocal rank of the first relevant result; missing gold yields zero. |
| 42 | What is nDCG? | Graded relevance discounted by position and normalized against ideal ordering. |
| 43 | How do you tune k1 and b? | Use validation relevance labels, evaluate slices and resource costs, keep final test held out. |
| 44 | How do you avoid tenant leakage? | Resolve authorization on the server; enforce scoped candidates at search, rerank and generation and test negative cases. |
| 45 | What if a scoped search has no results? | Abstain, ask clarification or use another authorized retrieval path; never remove entitlement filters. |
| 46 | What about document prompt injection? | Treat retrieved text as untrusted data; policy, tool permissions and approvals remain independent. |
| 47 | How do you handle freshness? | Revision-aware upserts/deletion, snapshot consistency, provenance and monitoring. |
| 48 | Why use hybrid retrieval? | Lexical and semantic signals cover different failure modes; fusion should be evaluated. |
| 49 | What is RRF? | Rank-based fusion using summed reciprocal ranks with a damping constant; independent of raw score scales. |
| 50 | How would you explain a BM25 result in production? | Show matched analyzed terms and contribution or engine explain, evidence identity, scope and provenance; avoid exposing sensitive statistics. |
| 51 | What is the practical BM25 default starting point? | Lucene commonly defaults to k1=1.2 and b=.75; tune to your own data. |
| 52 | What is the positive IDF at N=100 and df=5? | ln(101/5.5)≈2.91037. |
| 53 | What is the TF factor at f=2 and average length, k1=1.2? | 4.4/3.2=1.375. |
| 54 | What is the score for f=2, dl=80, avgdl=100, N=100, df=5? | Approximately 4.24028 for k1=1.2 and b=.75. |
| 55 | How do you interpret a longer document penalty? | Other inputs fixed, b>0 reduces the factor as relative length grows. |
| 56 | What does IDF do for a ubiquitous term? | Positive IDF approaches zero when df approaches N; the term is discounted. |
| 57 | Do repeated query terms increase scores here? | No; the lab deduplicates analyzed query terms, unlike some variants. |
| 58 | Is phrase matching a guarantee of document relevance? | No; phrase is a pattern match, not a complete relevance judgment. |
| 59 | Why keep document positions and offsets? | Positions support phrase/proximity; offsets support highlighting and snippet extraction. |
| 60 | What does the exact lookup return in our lab? | The structured artifact field returns only the authorized matching record. |
| 61 | What is the lab's eligible corpus size? | Twelve authorized documents from fifteen synthetic records. |
| 62 | What was BM25 Recall@1 / Recall@3 in this lab? | 10/11≈90.9% and 11/11=100%; not a production benchmark. |
| 63 | What did the four exact queries show? | Both lexical methods returned all four gold targets at rank one. |
| 64 | What is the dense baseline caveat? | The Day04 tiny linear contrastive encoder has a tiny vocabulary; it is not a production neural embedding model. |
| 65 | How does ANN recall differ from relevance recall? | ANN recall compares nearest-vector retrieval to exact neighbors; relevance recall compares results to judged relevant docs. |
| 66 | What should a query planner do with a precise identifier? | Use a validated structured equality filter or lookup, scoped to authorized data. |
| 67 | Why not compare raw BM25 and cosine directly? | Their scales and distributions differ; rank fusion or calibrated combination is safer. |
| 68 | Why separate retrieval from generation quality? | A correct retrieved source does not guarantee a faithful answer, and missing evidence limits generation. |
| 69 | What should be logged? | Redacted query/trace IDs, strategy, authorized evidence IDs/revision, rank, latency and outcome. |
| 70 | What is the next study topic? | Hybrid retrieval and rank-based reciprocal rank fusion. |
