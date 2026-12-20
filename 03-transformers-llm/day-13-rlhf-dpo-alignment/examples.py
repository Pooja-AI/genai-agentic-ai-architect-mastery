"""Offline NumPy objective labs for RLHF/PPO/DPO/GRPO."""
import numpy as np

def sigmoid(z):
    z=np.asarray(z,dtype=float)
    return np.exp(-np.logaddexp(0,-z))

def logsoftmax(z):
    z=np.asarray(z,dtype=float)
    a=z-z.max(axis=-1,keepdims=True)
    return a-np.log(np.exp(a).sum(axis=-1,keepdims=True))

def pair_loss(chosen,rejected):
    return np.logaddexp(0,-(np.asarray(chosen)-np.asarray(rejected)))

def seq_logp(probabilities):
    p=np.asarray(probabilities,dtype=float)
    if np.any(p<=0) or np.any(p>1): raise ValueError("probabilities must be in (0,1]")
    return float(np.log(p).sum())

def returns(rewards,gamma=.9):
    result=np.zeros(len(rewards)); g=0.
    for i in reversed(range(len(rewards))):
        g=rewards[i]+gamma*g; result[i]=g
    return result

def kl(p,q):
    p=np.asarray(p,dtype=float); q=np.asarray(q,dtype=float)
    if p.shape!=q.shape or np.any(p<0) or np.any(q<=0) or not np.isclose(p.sum(),1) or not np.isclose(q.sum(),1):
        raise ValueError("valid probability distributions required; q must have full support")
    mask=p>0
    return float(np.sum(p[mask]*(np.log(p[mask])-np.log(q[mask]))))

def ppo_surrogate(ratio,adv,eps=.2):
    ratio=np.asarray(ratio); adv=np.asarray(adv)
    return np.minimum(ratio*adv,np.clip(ratio,1-eps,1+eps)*adv)

def dpo_loss(pc,pr,rc,rr,beta=.1):
    z=beta*((np.asarray(pc)-np.asarray(pr))-(np.asarray(rc)-np.asarray(rr)))
    return np.logaddexp(0,-z)

def group_advantages(rewards,eps=1e-8):
    r=np.asarray(rewards,dtype=float)
    return (r-r.mean())/(r.std()+eps)

def train_reward_model(steps=250,lr=.2):
    """Synthetic pairwise ranking using linear features, not an LLM."""
    rng=np.random.default_rng(7)
    true_w=np.array([1.7,-.8,.7])
    def make(n):
        a=rng.normal(size=(n,3)); b=rng.normal(size=(n,3))
        pick=(a-b)@true_w>0
        return np.where(pick[:,None],a-b,b-a)
    X=make(300); V=make(120); w=np.zeros(3); losses=[]
    for _ in range(steps):
        margin=X@w
        losses.append(float(np.logaddexp(0,-margin).mean()))
        g=X.T@(sigmoid(margin)-1)/len(X)
        w-=lr*g
    acc=float(np.mean(V@w>0))
    assert losses[-1]<losses[0] and acc>.9
    return losses,acc,w

def train_dpo_toy(steps=120,beta=.5,lr=.3):
    """One prompt, two candidate actions, fixed preference pair and reference.
    In this special 2-class setting, chosen-minus-rejected logp equals logit gap.
    """
    ref=np.array([0.,0.]); theta=ref.copy()
    ref_lp=logsoftmax(ref); losses=[]; probs=[]
    for _ in range(steps):
        lp=logsoftmax(theta)
        losses.append(float(dpo_loss(lp[0],lp[1],ref_lp[0],ref_lp[1],beta)))
        probs.append(float(np.exp(lp[0])))
        z=beta*((theta[0]-theta[1])-(ref[0]-ref[1]))
        g=beta*(float(sigmoid(z))-1)*np.array([1.,-1.])
        theta-=lr*g
    assert losses[-1]<losses[0] and probs[-1]>probs[0]
    return losses,probs,theta

def train_kl_bandit(steps=200,lr=.15,beta=.5):
    """Exact-gradient contextual bandit objective E[r]-beta*KL; not PPO.
    Demonstrates regularized RL optimum for three discrete responses.
    """
    rewards=np.array([1.,.2,-.4]); ref=np.array([.45,.35,.2]); theta=np.log(ref)
    values=[]
    for _ in range(steps):
        lp=logsoftmax(theta); p=np.exp(lp)
        score=rewards-beta*(lp-np.log(ref))
        obj=float(p@rewards-beta*kl(p,ref)); values.append(obj)
        grad=p*(score-(p@score))
        theta+=lr*grad
    p=np.exp(logsoftmax(theta))
    optimum=np.exp(logsoftmax(np.log(ref)+rewards/beta))
    assert values[-1]>values[0] and np.linalg.norm(p-optimum)<.05
    return values,p,optimum

def run():
    print("Sequence logp:",seq_logp([.8,.5,.25]))
    print("Reward pair probability:",sigmoid(1.5),"loss:",pair_loss(2,.5))
    print("Returns:",returns([0,0,1]))
    print("KL:",kl([.7,.3],[.5,.5]))
    print("PPO objectives:",ppo_surrogate([1.4,.6],[2,-2]))
    print("DPO worked loss:",dpo_loss(-2,-4,-3,-4.5))
    print("DPO reference baseline:",dpo_loss(-3,-4.5,-3,-4.5))
    print("GRPO advantages:",group_advantages([1,0,.5,1.5]))
    losses,acc,w=train_reward_model()
    print("Reward model loss:",losses[0],"->",losses[-1],"holdout accuracy:",acc)
    dl,dp,theta=train_dpo_toy()
    print("Toy DPO loss:",dl[0],"->",dl[-1],"chosen probability:",dp[0],"->",dp[-1])
    obj,p,opt=train_kl_bandit()
    print("Bandit objective:",obj[0],"->",obj[-1],"learned p:",p,"analytic optimum:",opt)

if __name__=="__main__": run()
