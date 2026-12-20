import numpy as np
rng=np.random.default_rng(42)
tokens=np.arange(1000,11000); selected=rng.random(len(tokens))<.15; r=rng.random(len(tokens))
corrupted=tokens.copy(); corrupted[selected & (r<.8)]=103
random=selected & (r>=.8) & (r<.9)
corrupted[random]=rng.integers(999,30522,size=random.sum())
labels=np.where(selected,tokens,-100)
assert np.array_equal(labels[selected],tokens[selected])
print('Selected:',selected.sum(),'Masked:',(selected & (r<.8)).sum(),'Random:',random.sum())
