import numpy as np
# Illustrative vectors, not trained embeddings.
q=np.array([1.,.2]); docs=np.array([[.9,.1],[.1,1.],[.7,.3]])
scores=docs@q/(np.linalg.norm(docs,axis=1)*np.linalg.norm(q)); print(scores,np.argsort(-scores)); assert scores[0]>scores[1]
