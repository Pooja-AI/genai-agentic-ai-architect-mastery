"""Optional PyTorch demonstration; compatible CUDA/version needed for Flash backend.
python optional-pytorch-sdpa.py
No model download. CPU uses math/default; GPU may choose a fused backend.
"""
import torch
import torch.nn.functional as F
from torch.nn.attention import sdpa_kernel,SDPBackend
device="cuda" if torch.cuda.is_available() else "cpu"
dtype=torch.float16 if device=="cuda" else torch.float32
q=torch.randn(1,4,128,64,device=device,dtype=dtype)
k=torch.randn(1,4,128,64,device=device,dtype=dtype)
v=torch.randn_like(k)
with torch.inference_mode():
    with sdpa_kernel(backends=[SDPBackend.MATH]):
        ref=F.scaled_dot_product_attention(q,k,v,is_causal=True,dropout_p=0.)
    auto=F.scaled_dot_product_attention(q,k,v,is_causal=True,dropout_p=0.)
    print("Auto vs math max error:",(auto-ref).abs().max().item())
    if device=="cuda":
        try:
            with sdpa_kernel(backends=[SDPBackend.FLASH_ATTENTION]):
                out=F.scaled_dot_product_attention(q,k,v,is_causal=True,dropout_p=0.)
            print("Flash vs math max error:",(out-ref).abs().max().item())
        except (RuntimeError,NotImplementedError) as e:
            print("Flash backend unavailable for this hardware/version/shape:",e)
