from examples import *
p=parameters()['total']; kv=2*32*16384*8*128*2; print('FP16 weights GiB',p*2/2**30,'INT4 ideal GiB',p/2/2**30,'KV per sequence GiB',kv/2**30); assert kv==2*2**30
