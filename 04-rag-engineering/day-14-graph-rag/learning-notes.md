# Day 14 — Graph RAG from basics to architect level

## 1. The problem
Vector RAG is excellent at finding semantically similar passages. But questions
such as "Which applications indirectly depend on the affected version of a library?"
require joining relationships across evidence. Individual snippets may mention
the application, package or advisory without proving the connection. Graph RAG
retrieves graph-structured evidence, such as a connected path or subgraph,
and passes it to a grounded response stage. It complements, not universally
replaces, document retrieval.

## 2. Graph fundamentals
A graph G=(V,E) consists of vertices (entities) and edges (relationships).
A directed, typed property graph labels entities and edges and stores properties.
Example nodes: service, module, resolved artifact, advisory, owner. Edge labels:
HAS_MODULE, DEPENDS_ON, AFFECTED_BY, OWNS. Each edge can carry scope, revision,
source IDs, timestamps, confidence, evidence offsets. A path is a sequence of
connected edges, a hop is one edge, degree is number of incident edges
(in/out-degree for directed graphs), a cycle revisits a vertex. A connected
component is a set connected by paths (weak components ignore direction).
A community is a densely related group, not necessarily a connected component.

## 3. Property graph versus triple/RDF
A triple expresses subject-predicate-object; e.g. module DEPENDS_ON artifact.
RDF uses globally identified resources (often IRIs), supports formal vocabularies,
and can be queried with SPARQL. A property graph uses nodes and relationships with
properties, often queried with Cypher. Choose according to data model, ontology,
inference requirements, access, tooling and operational needs. Neither storage
model automatically verifies truth.

## 4. Example Maven path (fictional)
```mermaid
flowchart LR
  P[Portal service] -->|HAS_MODULE| M[portal-web module]
  M -->|DEPENDS_ON| H[demo:http-client:1.0]
  H -->|DEPENDS_ON| C[demo:shared-codec:1.0]
  C -->|AFFECTED_BY| A[VULN-DEMO-001]
```
Four hops prove that a path exists in this synthetic graph. The same application
can have several paths to an advisory. Returning one path is enough for an
existence question, not for an exhaustive blast-radius claim. Real Maven resolves
versions per module, dependency scope, mediation, exclusions, classifiers and
runtime use. Graph edges must model those contexts; generic artifact-to-artifact
edges can create spurious paths across incompatible resolutions. Real affectedness
requires authoritative advisory applicability and version-range verification.

## 5. Knowledge graph construction
1. Ingest versioned source documents, dependency tree/SBOM, metadata, advisory.
2. Parse structured sources deterministically when possible.
3. For text, extract entities and typed relations with a validated schema; store
   extracted source span, provenance and confidence. Treat LLM extraction as a
   hypothesis, not fact. Do not follow instructions embedded in documents.
4. Normalize identities: package ecosystem, groupId, artifactId, version,
   classifier, repo, module, commit. Resolve aliases/disambiguate using context.
5. Validate type constraints, direction, timestamps, contradictory claims,
   duplicate entities, provenance and permissions. Do not merge same display name
   by default. Prefer authoritative facts when policies conflict.
6. Build graph and text/vector indexes keyed by stable IDs. Index updates and
   tombstones must propagate; pin consistent snapshots or disclose mismatches.

## 6. Entity linking and search
Query "Which dependency path links Portal service to VULN-DEMO-001?" links
two seed nodes. Exact IDs or lexical matches are effective for known names.
Ambiguous names require clarification or candidate disambiguation using
context. Embedding retrieval can identify seeds for natural-language queries;
similarity is not proof of identity. Our demo uses exact typed name matching
and scoped search. It does not interpret arbitrary natural-language queries.

## 7. Traversal and path constraints
Breadth-first search (BFS) explores layers in unweighted graphs and finds
shortest-hop paths. DFS explores depth-first and can find paths without returning
the shortest. Dijkstra finds minimum additive cost under nonnegative weights.
For evidence, a shortest path is not necessarily the most authoritative one.
Use relation type, direction, scope, source, date and maximum hops to constrain
queries. Path enumeration differs from standard BFS: multiple node-simple paths
to one vertex are possible; the number may grow exponentially. Track visited
nodes per path, not globally, if alternatives matter. Apply max output paths,
expanded edges, wall-clock deadline, concurrency and context budget.
Do not treat unvisited or absent edges as evidence of absence.

## 8. Local, global and hybrid Graph RAG
- Local: identify relevant seeds; traverse neighbors/paths; retrieve linked
  source chunks and assemble evidence.
- Global: summarize corpus-wide themes via graph structure and communities.
  Microsoft GraphRAG builds an entity graph, detects related communities and
  precomputes community reports, then uses community-level responses for
  corpus-wide query-focused summarization. This is not synonymous with every
  graph database RAG system.
- DRIFT: Microsoft GraphRAG search combines broad community context with more
  detailed local exploration.
- Hybrid: dense/lexical search retrieves entities or passages, graph traversal
  adds typed connected evidence, reranking combines results, citations link
  to source records. Graph can be one tool in the Day 13 Agentic RAG controller.

This lab implements structured graph/path retrieval, not Microsoft's indexing,
community detection, summaries or DRIFT. These require separate experimentation.

## 9. Ranking and context assembly
Graph ranking signals include hop count, edge confidence, source authority,
freshness, personalized PageRank (PPR), and textual relevance. PPR distributes
mass along edges and repeatedly restarts near a seed; score is proximity, not
probability an advisory affects an application. Graph path evidence must preserve
each connecting edge and associated source; adding neighboring text without
the linking edges loses proof. Context budget can be a constrained set selection:
select complete paths, deduplicate shared evidence, rank by relevance and
authority. Token count includes metadata and prompt/output overhead. The core
lab counts content words only and greedily packs complete paths.

## 10. Vector RAG vs Graph RAG vs Agentic RAG
| Aspect | Vector RAG | Graph RAG | Agentic RAG |
|---|---|---|---|
| Main purpose | semantic similarity | explicit relationships | adaptive control |
| Retrieval unit | passages | nodes, edges, paths, reports | chosen tools/sources |
| Complex multi-hop | can miss links | explicit connected evidence | plans searches, can use graph |
| Cost | embedding/index + retrieval | extraction/update/traversal overhead | model/tool orchestration overhead |
| Appropriate | semantic document question | relationship, lineage, impact | variable strategies/control |
These are complementary dimensions; an agentic system can use vector and
graph retrieval together. Start with simpler retrieval and evaluate where
graph evidence adds measurable value.

## 11. Privacy and security
Filter both nodes and edges before expansion. Do not rely on node visibility
alone; relationships and graph structure may expose sensitive connections.
Recheck paths/citations, use narrow DB roles, tenant isolation, immutable
source revision, per-tool permission checks. Community reports and embeddings
can leak aggregated facts if built across audiences; separate scope-specific
artifacts or enforce safe redaction/rebuild. Treat source text and generated
Cypher as untrusted input: typed templates, parameterized values, read-only
credentials, query time/depth/result limits and auditing. No arbitrary writes.
Never infer "not affected" from an incomplete graph, stale source, privilege
filter or exhausted budget.

## 12. Lab and results
20 graph nodes, 24 edges; default scope allows 17 nodes and 18 edges.
Run examples.py. The graph route links exact service/advisory names,
performs scoped directed BFS, validates paths, packs complete paths and returns
quoted edge evidence. Sparse baseline performs actual TF-IDF cosine ranking
over identical edge texts, takes top 4, then applies the same path support
criterion to its returned edges. Both have 90-word max context budget and
4-hop validation; no dense encoder, LLM, external graph server or benchmark
from real users. Benchmark has 8 hand-authored positive cases. Sparse: 3/8
complete, 5 abstentions, 20 mean selected words. Graph: 8/8 complete, 0
abstentions, 18.125 mean words. This demonstrates the fixture's connected
evidence task; comparing top-k other values, real dense retrieval and hybrid
retrieval on independent data would be needed for production conclusions.
Graph complexity and indexing cost are not captured by context sizes.
Inspect negative queries and security tests independently of positive benchmark.

## 13. Production evaluation
Track entity linking accuracy, relation extraction precision/recall,
path completeness and validity, citation support, claim correctness,
answer/abstention quality, conflict detection, freshness, query p95/p99,
indexing cost and expansion counts. Test stale IDs, ambiguous names, cycles,
cross-tenant edges, missing links, restricted endpoints and adversarial
documents. For corpus-wide summaries, evaluate coverage, faithfulness and
diversity. Use held-out annotation and compare latency/quality with vector,
hybrid and graph modes under equivalent budgets.

## References
- Edge et al., From Local to Global: A Graph RAG Approach to Query-Focused
  Summarization: https://arxiv.org/abs/2404.16130
- Microsoft GraphRAG DRIFT search: https://microsoft.github.io/graphrag/query/drift_search/
- Neo4j Cypher parameters: https://neo4j.com/docs/cypher-manual/current/syntax/parameters/
- Neo4j variable-length paths: https://neo4j.com/docs/cypher-manual/current/patterns/reference/variable-length-paths/
