from examples import storage_bytes
for n in [8_000_000_000,70_000_000_000]:print(n,[(b,storage_bytes(n,b)/1e9) for b in [32,16,8,4]])
