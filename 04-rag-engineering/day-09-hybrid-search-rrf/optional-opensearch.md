# Optional OpenSearch Dev Tools lab (not executed)
The documented score ranker processor was introduced in OpenSearch 2.19. Confirm installed/managed cluster support. The toy vectors below are illustrative only and production vectors must share the same embedding model, dimensions and metric. Use a disposable test index and authorized synthetic data. These commands are not a production authorization mechanism.
```json
PUT /_search/pipeline/day09-rrf
{
  "phase_results_processors": [
    {"score-ranker-processor":{"combination":{"technique":"rrf","rank_constant":60}}}
  ]
}
```
```json
PUT /_search/pipeline/day09-minmax
{
  "phase_results_processors": [
    {"normalization-processor":{
      "normalization":{"technique":"min_max"},
      "combination":{"technique":"arithmetic_mean","parameters":{"weights":[0.5,0.5]}}
    }}
  ]
}
```
```json
PUT /day09-hybrid-demo
{
  "settings":{"index.knn":true},
  "mappings":{"properties":{
    "body":{"type":"text"},
    "artifact":{"type":"keyword"},
    "tenant":{"type":"keyword"},
    "revision":{"type":"keyword"},
    "role":{"type":"keyword"},
    "embedding":{"type":"knn_vector","dimension":2,"method":{"name":"hnsw","engine":"lucene","space_type":"cosinesimil"}}
  }}
}
```
```json
POST /day09-hybrid-demo/_bulk?refresh=true
{"index":{"_id":"tree"}}
{"body":"Maven dependency tree","artifact":"","tenant":"A","revision":"r1","role":"engineering","embedding":[0.9,0.1]}
{"index":{"_id":"core"}}
{"body":"spring-security-core metadata","artifact":"org.springframework.security:spring-security-core","tenant":"A","revision":"r1","role":"engineering","embedding":[0.2,0.8]}
{"index":{"_id":"foreign"}}
{"body":"Maven dependency tree","artifact":"","tenant":"B","revision":"r1","role":"engineering","embedding":[0.9,0.1]}
```
Use hybrid common filter only if supported by your version; equivalent scope must be enforced by trusted service-side search/security across both clauses. Confirm vector filter support for selected engine/algorithm.
```json
GET /day09-hybrid-demo/_search?search_pipeline=day09-rrf
{
  "size":3,
  "_source":{"excludes":["embedding"]},
  "query":{"hybrid":{
    "filter":{"bool":{"filter":[{"term":{"tenant":"A"}},{"term":{"revision":"r1"}},{"term":{"role":"engineering"}}]}},
    "queries":[
      {"match":{"body":"Maven dependency tree"}},
      {"knn":{"embedding":{"vector":[0.9,0.1],"k":3}}}
    ]
  }}
}
```
Try the same query with day09-minmax pipeline. Confirm foreign never appears, and compare ranked results. Application must derive scope from trusted identity; no prompt-derived tenant/role. Real production query depth varies by shard and engine version; our Python lab uses global list depth. Official references:
- https://docs.opensearch.org/latest/search-plugins/search-pipelines/score-ranker-processor/
- https://docs.opensearch.org/latest/search-plugins/search-pipelines/normalization-processor/
- https://docs.opensearch.org/latest/query-dsl/compound/hybrid/
