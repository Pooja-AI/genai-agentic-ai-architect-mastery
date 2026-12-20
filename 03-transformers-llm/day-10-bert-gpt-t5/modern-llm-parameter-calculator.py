def modern(v,d,n,h,kv,f,tied=False):
    assert d%h==0 and h%kv==0
    a=2*d*d+2*d*kv*(d//h); ff=3*d*f
    total=n*(a+ff+2*d)+v*d*(1 if tied else 2)+d
    return total, n*ff/total
count,share=modern(128000,4096,32,32,8,14336)
print(f'{count:,}; FFN share {share:.2%}')
assert count==8028164096
