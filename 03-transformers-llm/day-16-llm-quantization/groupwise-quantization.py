from examples import symmetric,grouped,mse
x=[-.31,.08,.21,-.12,9,-8,6,-4]; print(mse(x,symmetric(x)[2]),mse(x,grouped(x)[2]))
