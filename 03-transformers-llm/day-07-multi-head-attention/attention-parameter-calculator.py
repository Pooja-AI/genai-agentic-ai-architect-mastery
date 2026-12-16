from pathlib import Path
import runpy
globals().update({k:v for k,v in runpy.run_path(str(Path(__file__).with_name("multi-head-attention-from-scratch.py"))).items() if not k.startswith("__")})
def attention_parameters(D,Hq,Hkv,d): return 2*D*d*(Hq+Hkv)
for name,h in [('MHA',32),('GQA',8),('MQA',1)]: print(name,attention_parameters(4096,32,h,128))
assert attention_parameters(4096,32,8,128)==41943040
