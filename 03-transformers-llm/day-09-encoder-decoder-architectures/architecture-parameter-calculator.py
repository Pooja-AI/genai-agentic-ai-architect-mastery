d,f=768,3072; mha=4*d*d; ffn=2*d*f
print(dict(attention=mha,ffn=ffn,encoder=mha+ffn,causal=mha+ffn,seq2seq_decoder=2*mha+ffn)); assert mha+ffn==7077888; assert 2*mha+ffn==9437184
