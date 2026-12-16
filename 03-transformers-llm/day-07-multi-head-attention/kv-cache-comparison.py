from pathlib import Path
import runpy
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name("multi-head-attention-from-scratch.py"))).items() if not k.startswith("__")})
def kv_mib(B,N,L,Hkv,d,bytes_per_element=2): return 2*B*N*L*Hkv*d*bytes_per_element/1024**2
for L in [4096,8192,16384,32768,65536,131072]: print(L,[kv_mib(1,32,L,h,128) for h in [32,8,1]])
assert kv_mib(1,32,4096,8,128)==512
