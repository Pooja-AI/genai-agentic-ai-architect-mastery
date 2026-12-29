# 70-point Graph RAG revision cheat sheet

| # | Question / concept | Revision answer |
|---:|---|---|
| 1 | What is Graph RAG? | Retrieval augmented generation that uses nodes, edges, paths, subgraphs or graph-derived summaries as evidence. |
| 2 | How does Graph RAG differ from Vector RAG? | Vector search emphasizes semantic similarity; graph retrieval emphasizes explicit connected relationships. |
| 3 | Does Graph RAG replace Vector RAG? | No; combine semantic seed discovery with graph traversal and source text when useful. |
| 4 | Is Graph RAG the same as Agentic RAG? | No; Graph RAG is a retrieval representation/strategy; Agentic RAG is adaptive workflow control. |
| 5 | What is a knowledge graph? | A representation of entities and typed relationships, usually with identifiers and provenance. |
| 6 | What is a node? | An entity or concept, e.g. a module, artifact, service or advisory. |
| 7 | What is an edge? | A relationship between entities, usually directed and typed. |
| 8 | What is a property graph? | Nodes and edges can store labels and properties such as source, scope and version. |
| 9 | What is RDF? | A resource-oriented graph model using subject-predicate-object triples and formal vocabularies. |
| 10 | What is a graph schema? | Allowed entity types, relationships, properties and validation constraints. |
| 11 | What is a graph hop? | Traversal across one edge. |
| 12 | What is a path? | An ordered sequence of connected vertices and relationships. |
| 13 | What is a cycle? | A closed walk/path structure returning to a previously visited vertex. |
| 14 | What is node degree? | Number of incident edges; directed graphs distinguish in-degree/out-degree. |
| 15 | What is a weakly connected component? | A maximal connected vertex set when ignoring edge direction. |
| 16 | How is a community different from a component? | A community captures densely related nodes; a component only requires connectivity. |
| 17 | What is entity extraction? | Identifying mentions/entities from text or structured input. |
| 18 | What is entity resolution? | Determining which mentions refer to the same canonical entity; avoid incorrect merges. |
| 19 | Why use exact artifact coordinates? | Similar artifact names may refer to distinct ecosystems, versions or classifiers. |
| 20 | Why link edges to source records? | Each relationship must be auditable and revalidated, not merely asserted. |
| 21 | How construct a reliable enterprise graph? | Parse structured sources, normalize IDs, validate relationships, provenance and permissions, update consistently. |
| 22 | What limitations arise with LLM-extracted graphs? | Hallucinated entities or relations, missed facts, inconsistency, ambiguity and extraction cost. |
| 23 | What is entity linking in query processing? | Mapping query mentions to scoped graph node IDs. |
| 24 | How should ambiguous entities be handled? | Disambiguate from context or clarify rather than silently choosing a similar name. |
| 25 | What is BFS? | Layer-wise traversal; finds shortest-hop distances in an unweighted graph. |
| 26 | What is DFS? | Depth-first traversal; explores branches deeply and does not guarantee shortest paths. |
| 27 | When use Dijkstra? | Find minimum additive-cost paths when edge weights are nonnegative. |
| 28 | Does a shortest path necessarily prove the best evidence? | No; scope, source authority, validity, freshness and semantic constraints matter. |
| 29 | What does an adjacency matrix represent? | A_ij represents directed connection from node i to j. |
| 30 | What does (A^k)_ij count? | Directed walks of length k (under an appropriate adjacency representation), including repeated vertices. |
| 31 | What is Personalized PageRank? | A graph ranking algorithm that propagates scores with restarts biased to seed nodes. |
| 32 | Is PageRank a factual confidence score? | No; it measures structural prominence/proximity under its transition assumptions. |
| 33 | Why can path enumeration become expensive? | Number of simple paths may grow exponentially with branching and depth. |
| 34 | How do you prevent graph traversal explosion? | Bound depth, scanned edges, result paths, wall time, concurrency and context. |
| 35 | Why use a per-path visited set? | Avoid cycles while preserving alternate valid paths to the same vertex when needed. |
| 36 | What is Microsoft GraphRAG local search? | Localized query retrieval around relevant entities and related source evidence. |
| 37 | What is Microsoft GraphRAG global search? | Corpus-wide query-focused summarization using precomputed community reports and aggregation. |
| 38 | What is DRIFT search? | A GraphRAG search method combining broad community context and detailed local exploration. |
| 39 | How is the offline lab different from Microsoft GraphRAG? | It performs scoped typed path lookup, not LLM extraction, community detection, reports or DRIFT. |
| 40 | What is Cypher? | Graph query language using pattern matching over graph nodes and relationships. |
| 41 | Why parameterize Cypher queries? | Supply validated values separately from query structure, reducing injection risks. |
| 42 | Is a read-routing hint enough for security? | No; database privileges and isolation enforce permissions. |
| 43 | Why check both edge and node ACLs? | Visible nodes may be linked by a confidential edge, or a visible edge may lead to a restricted node. |
| 44 | How can community summaries leak information? | A report may aggregate facts from unauthorized nodes/edges even if final retrieval filtering is applied. |
| 45 | What is complete path recovery? | Fraction of known queries retrieving at least one acceptable complete supporting path. |
| 46 | Why not claim no vulnerability if no path is found? | Graph data or traversal may be incomplete, stale, filtered or too tightly bounded. |
| 47 | What is hybrid retrieval? | Combine text/vector search with graph structure and ranking to improve evidence retrieval. |
| 48 | How do graph and text indexes stay consistent? | Stable IDs, versioned snapshots, update pipelines, tombstones and consistency checks. |
| 49 | What metrics evaluate Graph RAG? | Entity/edge quality, path completeness, source support, abstention, scope, latency and ingest/query cost. |
| 50 | How would you introduce it as architect? | Start with high-value relationship questions, build validated graph, compare independent baselines, scope and budget every path, deploy gradually. |
| 51 | Graph database vs graph RAG | A graph database stores/traverses; Graph RAG uses retrieved graph evidence to ground responses. |
| 52 | Adjacency list | Sparse representation mapping each vertex to neighbors or outgoing edges. |
| 53 | Parallel relationships | Multiple edges can connect the same nodes with different scopes or types. |
| 54 | Direction | Service depends on library does not imply library depends on service. |
| 55 | Typed path | Sequence follows allowed relation and node types. |
| 56 | Path provenance | Retain each supporting edge source and revision. |
| 57 | BFS complexity | O(V+E) for standard reachability, not enumerating all simple paths. |
| 58 | Branching bound | Ideal tree count sum b^i for i=0 through d; real paths can vary. |
| 59 | Damping factor | Controls propagation versus restart in PageRank. |
| 60 | Dangling vertex | Redistribute probability mass according to the chosen restart distribution. |
| 61 | RRF | Fuse ranked lists using reciprocal ranks, without treating scores as probabilities. |
| 62 | Graph seed | Authorized linked start node selected from query. |
| 63 | Global summarization | Answer across corpus-wide themes, not just one entity. |
| 64 | Snapshot revision | Keep paths and citations tied to consistent source versions. |
| 65 | Maven dependency mediation | Resolve per module and context; generic links may overstate impacts. |
| 66 | Atomic path packing | Include all required edges or omit the path. |
| 67 | False negatives | Missing graph data, linking errors, budget caps or permissions. |
| 68 | False positives | Incorrect extraction, stale sources or invalid linked identities. |
| 69 | Graph evaluation slice | Simple, multi-hop, cycles, ambiguity, missing, denied and stale cases. |
| 70 | Day 15 preview | Evaluate retrieval, faithfulness, correctness, cost and latency. |
