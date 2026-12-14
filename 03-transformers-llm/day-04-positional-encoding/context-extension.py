original,target=4096,32768
scale=target/original
for p in [0,8,80,800,8000,32000]: print(p,'->',p/scale)
for length in [1024,4096,8192,32768,128000]: print(length,length**2)
assert (target/original)**2==64
