from pathlib import Path
import runpy
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name("multi-head-attention-from-scratch.py"))).items() if not k.startswith("__")})
import matplotlib.pyplot as plt
for h in range(mha.h):
    plt.figure();plt.imshow(a[0,h],vmin=0,vmax=1);plt.colorbar();plt.title(f'Random attention head {h+1}');plt.show()
