import numpy as np

def sinusoidal_positional_encoding(length, d_model):
    if length < 0 or d_model <= 0: raise ValueError('Invalid dimensions')
    angles=np.arange(length)[:,None]*10000.0**(-np.arange(0,d_model,2)/d_model)
    pe=np.zeros((length,d_model))
    pe[:,0::2]=np.sin(angles)
    pe[:,1::2]=np.cos(angles[:,:d_model//2])
    return pe

print(np.round(sinusoidal_positional_encoding(5,4),4))
assert np.allclose(sinusoidal_positional_encoding(1,4),[[0,1,0,1]])
assert sinusoidal_positional_encoding(5,5).shape==(5,5)
