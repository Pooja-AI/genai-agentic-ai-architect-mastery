"""CPU-only educational production sizing labs, no cloud/GPU calls."""
from dataclasses import dataclass
from math import ceil, prod, sqrt, isfinite

def positive(*xs):
    if any(not isfinite(x) or x<=0 for x in xs): raise ValueError("positive finite values required")

def traffic(tasks_per_s, calls_per_task, input_per_call, output_per_call):
    positive(tasks_per_s,calls_per_task,input_per_call,output_per_call)
    calls=tasks_per_s*calls_per_task
    return dict(calls_per_s=calls,input_tokens_per_s=calls*input_per_call,
                output_tokens_per_s=calls*output_per_call)

def zone_capacity(target_goodput, goodput_per_replica, headroom=0.8, zones=3, lost_zones=1, gpus_per_replica=1):
    """Even distribution, homogeneous independent replicas; planning derate not GPU utilization."""
    positive(target_goodput,goodput_per_replica,headroom,zones,gpus_per_replica)
    if headroom>1 or not 0<=lost_zones<zones or any(int(z)!=z for z in (zones,lost_zones,gpus_per_replica)):
        raise ValueError("invalid policy")
    planned=goodput_per_replica*headroom
    needed=ceil(target_goodput/planned)
    per_zone=ceil(needed/(zones-lost_zones))
    total=per_zone*zones
    survivors=per_zone*(zones-lost_zones)
    return dict(planned_per_replica=planned,survivors_required=needed,replicas_per_zone=per_zone,
                total_replicas=total,surviving_replicas=survivors,total_gpus=total*gpus_per_replica,
                normal_capacity=total*planned,degraded_capacity=survivors*planned)

def littles_law(arrival_per_s, mean_residence_s):
    positive(arrival_per_s,mean_residence_s)
    return arrival_per_s*mean_residence_s

def mm1(arrival_per_s, service_per_s):
    """Ideal single server Poisson arrivals/exponential service. Not a GPU latency model."""
    positive(arrival_per_s,service_per_s)
    rho=arrival_per_s/service_per_s
    if rho>=1: return dict(stable=False,rho=rho,mean_w=None,mean_wq=None)
    return dict(stable=True,rho=rho,mean_w=1/(service_per_s-arrival_per_s),
                mean_wq=arrival_per_s/(service_per_s*(service_per_s-arrival_per_s)))

def queue_simulation(arrivals, capacities, queue_limit):
    """Integer requests, 1-second steps, unlimited current-step service before capping residual.
    No deadlines, variable token weights, auto-scaling or in-flight requests.
    """
    if len(arrivals)!=len(capacities) or queue_limit<0 or int(queue_limit)!=queue_limit:
        raise ValueError("invalid input")
    if any(x<0 or int(x)!=x for x in list(arrivals)+list(capacities)): raise ValueError("nonnegative integer steps")
    q=0; rows=[]
    for t,(a,c) in enumerate(zip(arrivals,capacities)):
        completed=min(q+a,c)
        leftover=q+a-completed
        rejected=max(0,leftover-queue_limit)
        q=leftover-rejected
        rows.append(dict(second=t+1,arrivals=a,capacity=c,completed=completed,rejected=rejected,queued=q))
    return rows

def budget(attempts,slo,recent_attempts,recent_bad):
    positive(attempts,recent_attempts)
    if not 0<slo<1 or not 0<=recent_bad<=recent_attempts: raise ValueError("invalid SLO inputs")
    allowed_rate=1-slo
    observed=recent_bad/recent_attempts
    return dict(allowed_bad=round(attempts*allowed_rate,9),
                observed_bad_rate=observed,burn_rate=observed/allowed_rate)

def series_availability(probabilities):
    if not probabilities or any(not 0<=p<=1 for p in probabilities): raise ValueError("invalid probabilities")
    return prod(probabilities)

def redundant_availability(probabilities):
    if not probabilities or any(not 0<=p<=1 for p in probabilities): raise ValueError("invalid probabilities")
    return 1-prod(1-p for p in probabilities)

def cost_per_success(tasks_per_s, task_success_rate, replicas, replica_hour_cost, overhead_per_hour=0):
    positive(tasks_per_s,task_success_rate,replicas,replica_hour_cost)
    if task_success_rate>1 or overhead_per_hour<0: raise ValueError("invalid inputs")
    attempts=tasks_per_s*3600
    success=attempts*task_success_rate
    hourly=replicas*replica_hour_cost+overhead_per_hour
    return dict(attempted_tasks_hour=attempts,successful_tasks_hour=success,
                hourly_cost=hourly,cost_per_success=hourly/success)

def managed_cost(input_tokens,output_tokens,calls_per_task,input_rate_million,output_rate_million,success_rate):
    positive(input_tokens,output_tokens,calls_per_task,success_rate)
    if not success_rate<=1 or min(input_rate_million,output_rate_million)<0: raise ValueError("invalid rate")
    cost=calls_per_task*(input_tokens*input_rate_million+output_tokens*output_rate_million)/1e6
    return dict(cost_per_attempt=cost,cost_per_success=cost/success_rate)

def canary_difference(base_success,base_total,new_success,new_total,z=1.96):
    """Unpaired normal approximation for proportions; not for tiny/paired samples."""
    positive(base_total,new_total,z)
    if not (0<=base_success<=base_total and 0<=new_success<=new_total):
        raise ValueError("invalid counts")
    if min(base_success,base_total-base_success,new_success,new_total-new_success)<10:
        raise ValueError("normal approximation inappropriate for small cell")
    b,n=base_success/base_total,new_success/new_total
    se=sqrt(b*(1-b)/base_total+n*(1-n)/new_total)
    diff=n-b
    return dict(base_rate=b,new_rate=n,difference=diff,se=se,lower=diff-z*se,upper=diff+z*se)

@dataclass(frozen=True)
class Route:
    name:str
    quality:float
    healthy:bool
    allowed_tenants:frozenset
    capability:frozenset
    estimated_cost:float

def choose_model(routes,tenant,required_capability,min_quality,max_cost):
    """Simple policy illustration: quality from offline eval, not confidence.
    Fail closed if no eligible choice. Not a production authorization system.
    """
    eligible=[r for r in routes if r.healthy and tenant in r.allowed_tenants and
              required_capability in r.capability and r.quality>=min_quality and r.estimated_cost<=max_cost]
    return min(eligible,key=lambda r:(r.estimated_cost,-r.quality,r.name)).name if eligible else None

def demo():
    print('Traffic:',traffic(3,4,1200,150))
    print('Three-zone capacity:',zone_capacity(12,2.5))
    print('Little law:',littles_law(12,2.5))
    print('Toy M/M/1:',mm1(1.8,2.5))
    arrivals=[24]*60+[12]*70; service=[18]*len(arrivals)
    for limit in (10000,60):
        rows=queue_simulation(arrivals,service,limit)
        print('queue limit:',limit,'peak:',max(r['queued'] for r in rows),
              'rejected:',sum(r['rejected'] for r in rows))
    print('Error budget:',budget(1_000_000,.999,50_000,500))
    print('Series availability:',series_availability([.9999,.999,.9995]))
    print('Redundant availability:',redundant_availability([.99,.99]))
    print('Self-hosted hypothetical:',cost_per_success(3,.95,9,2,4))
    print('Managed hypothetical:',managed_cost(1200,150,4,.5,2,.95))
    print('Canary:',canary_difference(960,1000,950,1000))
    routes=[Route('small',.94,True,frozenset({'A'}),frozenset({'qa'}),.001),
            Route('large',.98,True,frozenset({'A'}),frozenset({'qa','tool-json'}),.004)]
    print('Allowed tool route:',choose_model(routes,'A','tool-json',.96,.005))
    print('Forbidden tenant:',choose_model(routes,'B','qa',.90,.005))
if __name__=='__main__':
    demo()
