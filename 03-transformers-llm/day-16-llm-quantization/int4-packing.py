import numpy as np
from examples import pack_int4,unpack_int4
p,n=pack_int4(np.array([-7,3,-2,0,7])); print(p,unpack_int4(p,n))
