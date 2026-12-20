from examples import beam_search,counterexample
import math
for w in [1,2]:
 print(w,[(seq,math.exp(s)) for seq,s in beam_search(counterexample,w)])
