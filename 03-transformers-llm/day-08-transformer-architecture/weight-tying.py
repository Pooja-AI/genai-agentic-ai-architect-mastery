from model import *
m=MiniGPT(); assert m.head.weight is m.emb.weight; print("Weights shared")
