# Enterprise Graph RAG — dependency lineage and remediation

Scenario: a Java engineering lead needs to identify services with evidence
linking a resolved affected artifact to an advisory, explain why, and route a
remediation proposal to the relevant team. This is fictional; no real CVE
claims or change instructions are delivered.

```mermaid
flowchart LR
 I[Versioned SBOM + dependency trees + advisories] --> P[Parsers and entity resolution]
 P --> V[Schema, provenance, scope validation]
 V --> G[Graph index]
 V --> T[Text / vector index]
 U[Authenticated user] --> C[Bounded Day 13 controller]
 C --> S[Resolve entity seeds]
 S --> G
 S --> T
 G --> R[Scoped path retrieval]
 T --> R
 R --> E[Complete evidence and authoritative version check]
 E -->|Supported| A[Cited explanation]
 E -->|Not supported| X[Clarify / abstain]
 A --> H[Independent approval for consequential action]
 C --> L[Redacted traces and audit]
```

## Suggested graph schema
- Service/serviceOwner and deployment environment.
- Repository/commit/module and resolved dependency graph instance.
- Artifact identity (ecosystem, coordinates, exact resolved version/classifier).
- Advisory with publication/update time, affected ranges and provenance.
- Dependency edge with resolved graph context, scope, direct/transitive,
  source record and evidence ID; version applicability as validated relation.
- Review policy, owner and approved change record as separate types.
Do not connect artifacts across separate resolved classpaths without retaining
resolution context; dependencies can differ by consumer module.

## Request flow
1. Resolve tenant, repo, version, role and purpose from authenticated request.
2. Resolve entities and ambiguity using typed identifiers. Use semantic retrieval
   as a seed discovery tool, not a permission check.
3. Query only scoped directed paths at allowed depth, bound expansion/time.
4. Validate entire path and current advisory scope; preserve source snippets.
5. Distinguish confirmed path exists, incomplete evidence, ambiguous entity,
   and authorization failure. Do not claim unaffectedness from missing evidence.
6. If proposing action invoke the Day 13 approval workflow; pin reviewed diff,
   exact target, revision, reviewer, expiry, idempotency; no auto-merge.

## AWS conceptual mapping
S3 for versioned documents, Step Functions or ECS/Lambda for parsing/index jobs,
Neptune for supported graph workloads (choose appropriate property graph or RDF
query language; not a drop-in Cypher compatibility promise), OpenSearch or
another controlled index for text/vector retrieval, Bedrock for optional
LLM-based extraction and generation, API Gateway/identity/IAM for ingress,
encrypted state and CloudWatch telemetry. Neo4j can alternatively be operated
as a separately secured graph service. These are architecture choices, not
deployed integrations.

## Failure matrix
| Risk | Mitigation |
|---|---|
| Entity identity collision | composite IDs, disambiguation, merge audit |
| LLM extraction hallucination | source offsets, schema checks, review, structured parsers |
| Edge access leak | scoped endpoints and edge before traversal; citations revalidated |
| Cross-classpath false path | resolution graph instance per module/commit |
| Stale graph/text index | snapshot consistency and update/tombstone pipeline |
| Hub/path explosion | allowed edge types, depth and expansion limit, deadline |
| Cypher injection | fixed templates, parameters, least privilege, no freeform writes |
| Missing/contradictory links | safe abstention and source conflict handling |
| Summaries leak data | scope-specific derived artifacts plus ACL checks |
| Cost growth | incremental indexing, query tiering, measured latency/quality |

## SLO & evaluation
Measure scope violations (zero tolerated in tests), source freshness lag,
positive path recovery, unsupported claims, negative/ambiguous behavior,
evidence completeness per route, query latency and total ingest + serve cost.
Benchmark on realistic dependency graphs and adversarial inputs. Compare
keyword, dense and hybrid baseline at matched quality/budget. Stage release
with shadow runs, canary, audit and rollback. Use graph when explicit
relationships add value; do not force it on all RAG use cases.
