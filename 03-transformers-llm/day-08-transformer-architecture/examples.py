import numpy as np

def relu(x): return np.maximum(0,x)
def gelu(x): return .5*x*(1+np.tanh(np.sqrt(2/np.pi)*(x+.044715*x**3)))
def silu(x): return x*np.exp(-np.logaddexp(0,-x))
def layer_norm(x,gamma=1,beta=0,eps=1e-5): return gamma*(x-x.mean(axis=-1,keepdims=True))/np.sqrt(x.var(axis=-1,keepdims=True)+eps)+beta
def rms_norm(x,gamma=1,eps=1e-6): return gamma*x/np.sqrt((x*x).mean(axis=-1,keepdims=True)+eps)
def softmax(x):
    e=np.exp(x-x.max(axis=-1,keepdims=True)); return e/e.sum(axis=-1,keepdims=True)
def parameters(v=128000,d=4096,n=32,hq=32,hkv=8,head=128,f=14336,tied=False):
    a=2*d*head*(hq+hkv); ff=3*d*f; block=a+ff+2*d
    return dict(embedding=v*d,attention_per_block=a,ffn_per_block=ff,block=block,total=v*d+n*block+d+(0 if tied else v*d))

if __name__=='__main__':
    x=np.array([1.,2.,3.,4.]); print(layer_norm(x),rms_norm(x)); print(parameters()); assert parameters()['total']==8028164096
