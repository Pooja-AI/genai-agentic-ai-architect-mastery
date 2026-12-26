"""Optional Qdrant client local mode (not executed here).
Install qdrant-client on your own machine. Synthetic data, temporary path, no service.
Local mode is a development test, not a distributed server.
"""
import tempfile

def main():
    from qdrant_client import QdrantClient, models
    with tempfile.TemporaryDirectory() as p:
        client=QdrantClient(path=p)
        try:
            collection="day06_demo"
            client.create_collection(collection_name=collection,
                vectors_config=models.VectorParams(size=3,distance=models.Distance.COSINE))
            client.upsert(collection_name=collection,wait=True,points=[
                models.PointStruct(id=1,vector=[1,.1,0],payload={"tenant":"A","role":"engineering","revision":"r1","text":"Run Maven verify."}),
                models.PointStruct(id=2,vector=[1,0,0],payload={"tenant":"B","role":"engineering","revision":"r1","text":"Foreign tenant"}),
                models.PointStruct(id=3,vector=[1,0,0],payload={"tenant":"A","role":"security","revision":"r1","text":"Restricted approval"})])
            f=models.Filter(must=[models.FieldCondition(key="tenant",match=models.MatchValue(value="A")),
                                 models.FieldCondition(key="role",match=models.MatchValue(value="engineering")),
                                 models.FieldCondition(key="revision",match=models.MatchValue(value="r1"))])
            hits=client.query_points(collection_name=collection,query=[1,0,0],query_filter=f,limit=3,with_payload=True).points
            print([(h.id,h.score,h.payload) for h in hits])
            assert [h.id for h in hits]==[1]
            client.delete(collection_name=collection,points_selector=models.PointIdsList(points=[1]),wait=True)
            assert not client.query_points(collection_name=collection,query=[1,0,0],query_filter=f,limit=3).points
        finally:client.close()
        reopened=QdrantClient(path=p)
        try: print("Remaining points after reopen:",reopened.count(collection_name=collection,exact=True).count)
        finally:reopened.close()
if __name__=="__main__":main()
