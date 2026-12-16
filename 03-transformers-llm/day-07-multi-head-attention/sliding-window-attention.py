from pathlib import Path
import runpy
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name("multi-head-attention-from-scratch.py"))).items() if not k.startswith("__")})
def sliding_window_mask(length,window):
    delta=np.arange(length)[:,None]-np.arange(length)[None,:]
    return (delta>=0)&(delta<window)
mask=sliding_window_mask(6,3)
assert mask[-1].sum()==3
print(mask.astype(int))
