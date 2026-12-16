from examples import *
import matplotlib.pyplot as plt
x=np.linspace(-5,5,500)
for fn in (relu,gelu,silu): plt.plot(x,fn(x),label=fn.__name__)
plt.legend(); plt.show()
