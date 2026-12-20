import numpy as np
bos,eos=1,2; target=np.array([10,20,30,eos]); decoder_input=np.r_[bos,target[:-1]]; print(decoder_input,target); assert len(decoder_input)==len(target)
