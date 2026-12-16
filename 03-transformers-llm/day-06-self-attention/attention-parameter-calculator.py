def attention_parameters(d,layers=1):
    return 4*d*d*layers
assert attention_parameters(4096,32)==2147483648
print(attention_parameters(4096),attention_parameters(4096,32))
