-- Optional scratch PostgreSQL + pgvector session, NOT executed here.
-- Use a disposable development database with extension installation permission.
-- Demo only: the tenant/role filter does not replace database RLS/authentication.
CREATE EXTENSION IF NOT EXISTS vector;
BEGIN;
CREATE TEMP TABLE day06_chunks(
    tenant text NOT NULL, chunk_id text NOT NULL, revision text NOT NULL,
    role_name text NOT NULL, body text NOT NULL, embedding vector(3) NOT NULL,
    PRIMARY KEY(tenant,chunk_id));
INSERT INTO day06_chunks VALUES
 ('A','build','r1','engineering','Run Maven verify.','[1,0.1,0]'),
 ('B','build','r1','engineering','Foreign text.','[1,0,0]'),
 ('A','private','r1','security','Restricted text.','[1,0,0]');
CREATE INDEX ON day06_chunks(tenant,role_name,revision);
-- Cosine distance operator <=> returns smaller = better; 1-distance is cosine.
SELECT chunk_id,body,1-(embedding <=> '[1,0,0]'::vector) AS similarity
FROM day06_chunks WHERE tenant='A' AND role_name='engineering' AND revision='r1'
ORDER BY embedding <=> '[1,0,0]'::vector LIMIT 3;
-- Demonstrate optional ANN index. Tiny table planner may still choose seq scan.
CREATE INDEX ON day06_chunks USING hnsw (embedding vector_cosine_ops);
EXPLAIN SELECT chunk_id FROM day06_chunks WHERE tenant='A' AND role_name='engineering'
ORDER BY embedding <=> '[1,0,0]'::vector LIMIT 3;
UPDATE day06_chunks SET revision='r2',body='Run Maven clean verify.',embedding='[1,0.2,0]'
WHERE tenant='A' AND chunk_id='build';
DELETE FROM day06_chunks WHERE tenant='A' AND chunk_id='build';
ROLLBACK;
