import numpy as np
ids=np.array([[10,20,30,40,50],[60,70,80,90,100]])
x,y=ids[:,:-1],ids[:,1:]; print(x,y); assert np.array_equal(x[:,1:],y[:,:-1])
