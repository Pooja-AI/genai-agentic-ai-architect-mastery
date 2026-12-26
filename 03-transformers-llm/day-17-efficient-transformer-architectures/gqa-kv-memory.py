from examples import kv_bytes
for h in [32,8,1]: print(h,kv_bytes(32,h,128,4096)/2**30,'GiB')
