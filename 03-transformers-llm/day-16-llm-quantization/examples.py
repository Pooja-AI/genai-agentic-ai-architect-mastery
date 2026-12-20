"""Offline teaching examples. Synthetic weights; not actual GPTQ/AWQ kernels."""
import math
import numpy as np

def finite(x):
    x=np.asarray(x,dtype=float)
    if not x.size or not np.isfinite(x).all():raise ValueError("finite nonempty input required")
    return x

def symmetric(x,bits=4):
    x=finite(x)
    if not isinstance(bits,int) or not 2<=bits<=8:raise ValueError("bits in [2,8]")
    qmax=2**(bits-1)-1
    s=float(np.max(np.abs(x)))/qmax or 1.
    q=np.clip(np.rint(x/s),-qmax,qmax).astype(np.int8)
    return q,s,q.astype(float)*s

def affine(x,bits=4):
    x=finite(x)
    if not isinstance(bits,int) or not 2<=bits<=8:raise ValueError("bits in [2,8]")
    qmax=2**bits-1
    lo=min(0.,float(x.min()));hi=max(0.,float(x.max()))
    s=(hi-lo)/qmax or 1.
    z=int(np.clip(np.rint(-lo/s),0,qmax))
    q=np.clip(np.rint(x/s)+z,0,qmax).astype(np.uint8)
    return q,s,z,(q.astype(float)-z)*s

def grouped(x,bits=4,group_size=4):
    x=finite(x)
    if x.ndim!=1 or group_size<1:raise ValueError("rank-1 and positive group size")
    codes=[];scales=[];recon=[]
    for i in range(0,len(x),group_size):
        q,s,d=symmetric(x[i:i+group_size],bits)
        codes.extend(q);scales.append(s);recon.extend(d)
    return np.array(codes,dtype=np.int8),np.array(scales),np.array(recon)

def mse(x,y):
    return float(np.mean((np.asarray(x)-np.asarray(y))**2))

def simulated_bf16(x):
    """Round finite moderate FP32 values to BF16 then expand to float32."""
    f=np.asarray(x,dtype=np.float32)
    if not np.isfinite(f).all():raise ValueError("finite inputs only")
    b=f.view(np.uint32)
    rounded=b+np.uint32(0x7fff)+((b>>16)&1)
    return (rounded & np.uint32(0xffff0000)).view(np.float32)

def pack_int4(codes):
    a=np.asarray(codes)
    if a.ndim!=1 or not np.issubdtype(a.dtype,np.integer) or np.any(a<-8) or np.any(a>7):
        raise ValueError("signed int4 rank-1 codes required")
    n=len(a);u=(a.astype(np.int16)&15).astype(np.uint8)
    if n%2:u=np.append(u,np.uint8(0))
    return (u[::2]|(u[1::2]<<4)).astype(np.uint8),n

def unpack_int4(packed,n):
    p=np.asarray(packed,dtype=np.uint8)
    if not 0<=n<=2*len(p):raise ValueError("invalid count")
    u=np.empty(2*len(p),dtype=np.int16);u[::2]=p&15;u[1::2]=p>>4
    return np.where(u[:n]>=8,u[:n]-16,u[:n]).astype(np.int8)

def dot_int8(w,x):
    w=finite(w);x=finite(x)
    if w.shape!=x.shape or w.ndim!=1:raise ValueError("matching vectors required")
    qw,sw,_=symmetric(w,8);qx,sx,_=symmetric(x,8)
    # Tiny vector safe with int32; long reductions need overflow analysis.
    acc=int(qw.astype(np.int32)@qx.astype(np.int32))
    return float(w@x),acc,acc*sw*sx

def storage_bytes(n,bits,group_size=None,scale_bytes=0,zero_point_bytes=0):
    if n<0 or bits<=0:raise ValueError("invalid count")
    raw=math.ceil(n*bits/8)
    groups=math.ceil(n/group_size) if group_size else 0
    return raw+groups*(scale_bytes+zero_point_bytes)

def awq_intuition():
    W=np.array([[.04,1.0],[.12,-.8]])
    X=np.array([[20.,.3],[-10.,.5],[15.,-1.]]) # samples x features
    S=np.array([8.,1.])
    transformed=W*S
    input_scaled=X/S
    exact=X@W.T;equivalent=input_scaled@transformed.T
    assert np.allclose(exact,equivalent)
    _,_,naive=symmetric(W,4)
    _,_,scaled=symmetric(transformed,4)
    return mse(exact,X@naive.T),mse(exact,input_scaled@scaled.T)

def gptq_intuition():
    H=np.array([[2.,1.],[1.,2.]])
    e0=.2;e1=-H[1,0]/H[1,1]*e0
    before=np.array([e0,0.]);after=np.array([e0,e1])
    return float(before@H@before),float(after@H@after),e1

def run():
    a=np.array([-1.,-.31,0.,.52,1.])
    for bits in [8,4]:
        q,s,d=symmetric(a,bits);print("INT",bits,"codes",q,"scale",s,"recon",d.round(6),"MSE",mse(a,d))
    print("Affine:",affine([-1,0,1,3]))
    print("FP32/FP16/BF16:",np.array([1.0001,1.004,1.01],dtype=np.float32),np.array([1.0001,1.004,1.01],dtype=np.float16).astype(np.float32),simulated_bf16([1.0001,1.004,1.01]))
    b=np.array([-.31,.08,.21,-.12,9.,-8.,6.,-4.])
    _,_,d=symmetric(b,4);qg,scales,dg=grouped(b,4,4)
    print("Outlier tensor vs group MSE",mse(b,d),mse(b,dg),"group scales",scales)
    pack,n=pack_int4(np.array([-7,3,-2,0,7],dtype=np.int8))
    assert np.array_equal(unpack_int4(pack,n),[-7,3,-2,0,7])
    print("Packed bytes",pack.tolist(),"recovered",unpack_int4(pack,n))
    print("Dot (reference, int accumulator, reconstructed)",dot_int8([.8,-.4,1.2],[.2,.8,-.5]))
    print("8B storage in GB",[(b,storage_bytes(8_000_000_000,b)/1e9) for b in [32,16,8,4]])
    print("8B INT4 + scale per128 GB",storage_bytes(8_000_000_000,4,128,2)/1e9)
    print("AWQ-inspired output MSE before/after",awq_intuition())
    print("GPTQ-inspired quadratic loss before/after, e1",gptq_intuition())
    assert awq_intuition()[1]<awq_intuition()[0]
    assert gptq_intuition()[1]<gptq_intuition()[0]
if __name__=="__main__":run()
