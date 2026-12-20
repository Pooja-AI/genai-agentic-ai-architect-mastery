def gpt2_parameters(v,d,n,L,tied=True):
    f=4*d
    return v*d+L*d+n*(4*d*d+4*d+2*d*f+f+d+4*d)+2*d+(0 if tied else v*d)
print(f'{gpt2_parameters(50257,768,12,1024):,}')
assert gpt2_parameters(50257,768,12,1024)==124439808
saved=gpt2_parameters(50257,768,12,1024,False)-gpt2_parameters(50257,768,12,1024)
assert saved==50257*768
print('Saved parameters:',saved)
