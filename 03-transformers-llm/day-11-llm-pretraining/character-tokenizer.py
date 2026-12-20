"""Day 11 focused runnable example."""
from examples import CharTokenizer, CORPUS
t=CharTokenizer(CORPUS); ids=t.encode('AI'); print(ids,t.decode(ids))
