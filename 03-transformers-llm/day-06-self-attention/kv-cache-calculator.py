def kv_bytes(batch,layers,length,heads,dim,bytes_per=2):
    return 2*batch*layers*length*heads*dim*bytes_per
for h in (32,8):
    print(h,kv_bytes(1,32,4096,h,128)/2**30,'GiB')
