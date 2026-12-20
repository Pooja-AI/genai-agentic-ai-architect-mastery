from examples import symmetric,mse
x=[-1,-.31,0,.52,1]
for b in [4,8]:print(b,mse(x,symmetric(x,b)[2]))
