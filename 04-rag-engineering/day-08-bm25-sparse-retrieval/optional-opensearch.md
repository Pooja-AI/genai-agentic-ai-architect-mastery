# Optional OpenSearch Dev Tools lab — NOT executed
Use an approved disposable development OpenSearch cluster, authenticated least-privilege account, no production data. The REST examples are illustrative. Version-specific APIs/settings should be verified. Do not expose an unauthenticated cluster. User-supplied filter is not a DLS/auth boundary.

Create a uniquely named scratch index (choose another name if already present):
```json
PUT /day08-maven-demo
{
  "settings": {
    "index": {
      "number_of_shards": 1,
      "number_of_replicas": 0,
      "similarity": {
        "maven_bm25": {"type":"BM25","k1":1.2,"b":0.75}
      }
    }
  },
  "mappings": {
    "properties": {
      "body":{"type":"text","similarity":"maven_bm25"},
      "artifact":{"type":"keyword"},
      "tenant":{"type":"keyword"},
      "revision":{"type":"keyword"},
      "role":{"type":"keyword"}
    }
  }
}
```
```json
PUT /day08-maven-demo/_doc/core?refresh=wait_for
{"body":"Review Maven dependency declaration for Spring Security core.","artifact":"org.springframework.security:spring-security-core","tenant":"A","revision":"r1","role":"engineering"}

PUT /day08-maven-demo/_doc/web?refresh=wait_for
{"body":"Review Maven dependency declaration for Spring Security web.","artifact":"org.springframework.security:spring-security-web","tenant":"A","revision":"r1","role":"engineering"}
```

Full text score plus exact metadata filters, match on analyzed text and term on exact keyword:
```json
GET /day08-maven-demo/_search
{
  "query":{"bool":{
    "must":[{"match":{"body":{"query":"Maven dependency declaration","operator":"and"}}}],
    "filter":[
      {"term":{"tenant":"A"}},
      {"term":{"revision":"r1"}},
      {"term":{"role":"engineering"}},
      {"term":{"artifact":"org.springframework.security:spring-security-core"}}
    ]
  }},
  "size":5
}
```
Inspect analyzer (example standard analyzer; use the actual field analyzer in production):
```json
POST /day08-maven-demo/_analyze
{"field":"body","text":"spring-security-core 6.5.10"}
```
Explain a particular match:
```json
GET /day08-maven-demo/_explain/core
{"query":{"match":{"body":"Maven dependency declaration"}}}
```
Use approved scoped authorization and current revision before returning evidence; avoid logging private term stats or hits. No automatic cleanup requested; remove only your own disposable index when finished. Official docs:
- https://docs.opensearch.org/latest/search-plugins/keyword-search/
- https://docs.opensearch.org/latest/query-dsl/term/
- https://docs.opensearch.org/latest/im-plugin/similarity/
