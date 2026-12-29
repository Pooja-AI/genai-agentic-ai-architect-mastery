# Optional Neo4j/Cypher exercise (not executed)

Cypher uses node patterns such as (s:Entity), directed edges
-[:DEPENDS_ON]-> and parameterized values. The following read-only query
shows schema and bounded traversal conceptually. It assumes labels/kinds and
properties consistent with this lab. Production use requires DB-specific
privilege configuration, scoped database/subgraph, indexes, timeouts, tested
query plans and path validation; a WHERE guard alone is not tenant isolation.

```cypher
MATCH p=(s:Entity {kind:'service', name:$service})
  -[:HAS_MODULE]->(m:Entity {kind:'module'})
  -[:DEPENDS_ON*1..2]->(l:Entity {kind:'artifact'})
  -[:AFFECTED_BY]->(a:Entity {kind:'advisory', name:$advisory})
WHERE all(n IN nodes(p) WHERE
  n.tenant = $tenant AND n.repo = $repo AND n.revision = $revision
  AND n.role IN $roles)
AND all(r IN relationships(p) WHERE
  r.tenant = $tenant AND r.repo = $repo AND r.revision = $revision
  AND r.role IN $roles AND r.source IS NOT NULL)
AND all(i IN range(0,size(nodes(p))-2) WHERE
  single(n IN nodes(p) WHERE n = nodes(p)[i]))
RETURN [n IN nodes(p) | n.name] AS entities,
       [r IN relationships(p) | r.source] AS sources
ORDER BY length(p), entities
LIMIT 10
```

Four-hop maximum here: one module edge, one or two dependency edges,
one advisory edge. The node uniqueness check prevents repeated nodes
assuming the final node is an advisory (no other advisory in path under
this schema). A limit on returned rows does not guarantee bounded traversal
cost; inspect plans, apply query time and resource limits. For production,
also validate intermediate vertex kind/context, identity uniqueness and
source freshness. Do not expose arbitrary LLM-generated Cypher or write
privileges. Parameters should come from validated entity inputs and trusted
auth context, not untrusted prompt strings. Exact service and advisory
names are for this toy schema; prefer stable composite IDs.

Example driver call (requires separately configured server and driver):
```python
from neo4j import GraphDatabase, READ_ACCESS
import os
# query is the fixed, reviewed statement above
with GraphDatabase.driver(os.environ["NEO4J_URI"],
    auth=(os.environ["NEO4J_USER"], os.environ["NEO4J_PASSWORD"])) as driver:
    with driver.session(database=os.environ["NEO4J_DATABASE"],
                        default_access_mode=READ_ACCESS) as session:
        records = list(session.run(query, service="Portal service",
            advisory="VULN-DEMO-001", tenant="A", repo="platform",
            revision="r14", roles=["engineering"]))
```
READ_ACCESS is a routing hint, not a privilege boundary; enforce read-only
credentials and database authorization. No real DB loaded in this package.
See the official Neo4j manual links in learning-notes.md. For optional exercise,
load your own synthetic graph with an authorized admin migration, then test
the query using a separate least-privilege role. Do not use production secrets.
