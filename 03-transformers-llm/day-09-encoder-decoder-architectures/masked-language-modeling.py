import numpy as np
rng=np.random.default_rng(42); ids=rng.integers(5,100,1000); selected=rng.random(ids.shape)<.15
r=rng.random(ids.shape); corrupted=ids.copy(); corrupted[selected & (r<.8)]=4
random_mask=selected & (r>=.8) & (r<.9); corrupted[random_mask]=rng.integers(5,100,random_mask.sum())
labels=np.where(selected,ids,-100); print('Selected:',selected.sum()); assert np.array_equal(labels[selected],ids[selected])
