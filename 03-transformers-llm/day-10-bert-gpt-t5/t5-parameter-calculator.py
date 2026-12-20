def t5_parameters(v,d,f,h,dh,enc,dec,buckets=32,tied=True):
    a=4*d*h*dh; ff=2*d*f
    return v*d+enc*(a+ff+2*d)+dec*(2*a+ff+3*d)+2*buckets*h+2*d+(0 if tied else v*d)
print(f'{t5_parameters(32128,512,2048,8,64,6,6):,}')
assert t5_parameters(32128,512,2048,8,64,6,6)==60506624
