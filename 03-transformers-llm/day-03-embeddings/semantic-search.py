from sentence_transformers import SentenceTransformer
model=SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
docs=['LangGraph supports stateful agent workflows.','AWS S3 provides object storage.','Multi-agent systems coordinate specialized agents.']
D=model.encode(docs,normalize_embeddings=True)
q=model.encode('How do agents coordinate workflows?',normalize_embeddings=True)
for i in (D@q).argsort()[::-1]: print(float(D[i]@q),docs[i])
