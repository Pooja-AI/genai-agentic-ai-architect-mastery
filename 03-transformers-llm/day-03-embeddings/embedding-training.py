import numpy as np
rng=np.random.default_rng(42)
E=rng.normal(size=(5,3)); target=np.array([.8,.9,.1]); before=E.copy()
for _ in range(100):
    grad=2*(E[1]-target)/3
    E[1]-=.1*grad
print('before:',before[1],'after:',E[1])
assert np.allclose(E[[0,2,3,4]],before[[0,2,3,4]])
# Stable InfoNCE example
scores=np.array([.9,.2,.1])/.1
loss=np.log(np.exp(scores-scores.max()).sum())+scores.max()-scores[0]
print('contrastive loss:',loss)
