import numpy as np
from examples import simulated_bf16
x=np.array([1.0001,1.004,1.01],dtype=np.float32); print(x,x.astype(np.float16).astype(np.float32),simulated_bf16(x))
