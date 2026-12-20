def bert_parameters(v,d,f,n,L=512,s=2):
    return v*d+L*d+s*d+2*d+n*(4*d*d+4*d+2*d*f+f+d+4*d)+d*d+d
for d,f,n in [(768,3072,12),(1024,4096,24)]:
    print(f'{bert_parameters(30522,d,f,n):,}')
assert bert_parameters(30522,768,3072,12)==109482240
assert bert_parameters(30522,1024,4096,24)==335141888
