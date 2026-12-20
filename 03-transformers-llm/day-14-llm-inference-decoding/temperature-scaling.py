from examples import softmax,LOGITS,entropy
for t in [.5,1,2]:
 p=softmax(LOGITS,t); print(t,p,entropy(p))
