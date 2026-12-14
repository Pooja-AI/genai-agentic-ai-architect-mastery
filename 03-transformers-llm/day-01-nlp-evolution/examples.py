import math

def cosine_similarity(a,b):
    if len(a)!=len(b): raise ValueError("Dimensions must match")
    denom=math.sqrt(sum(x*x for x in a)*sum(y*y for y in b))
    if not denom: raise ValueError("Zero vector")
    return sum(x*y for x,y in zip(a,b))/denom

if __name__ == "__main__":
    king=[.9,.8,.1]; queen=[.8,.9,.1]; car=[.1,.2,.9]
    print("Cosine:",cosine_similarity(king,queen),cosine_similarity(king,car))
    assert cosine_similarity(king,queen)>cosine_similarity(king,car)
    h=0
    for x in [1,2,3]:
        h=math.tanh(.5*x+.8*h)
        print("RNN state:",h)
    for n in [1,5,10,20,50]: print(n,.5**n,1.5**n)
    values=[[1,0],[0,1],[1,1]]; weights=[.7,.2,.1]
    out=[sum(w*v[i] for w,v in zip(weights,values)) for i in range(2)]
    print("Attention:",out)
    assert all(math.isclose(a,b) for a,b in zip(out,[.8,.3]))
