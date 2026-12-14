from collections import Counter

def merge(seq,pair):
    out=[]; i=0
    while i<len(seq):
        if tuple(seq[i:i+2])==pair:
            out.append(''.join(pair)); i+=2
        else: out.append(seq[i]); i+=1
    return tuple(out)

def train(corpus,budget):
    words=Counter({tuple(w):n for w,n in corpus.items()}); rules=[]
    for _ in range(budget):
        counts=Counter()
        for seq,n in words.items():
            for pair in zip(seq,seq[1:]): counts[pair]+=n
        if not counts: break
        pair=min(counts,key=lambda x:(-counts[x],x)); rules.append(pair)
        updated=Counter()
        for seq,n in words.items(): updated[merge(seq,pair)]+=n
        words=updated
    return rules

def encode(word,rules):
    seq=tuple(word)
    for pair in rules: seq=merge(seq,pair)
    return seq

if __name__=='__main__':
    rules=train({'low':5,'lower':2,'new':3},5)
    print('Merge rules:',rules)
    print('lower:',encode('lower',rules))
    assert rules[:2]==[('l','o'),('lo','w')]
    assert ''.join(encode('lower',rules))=='lower'
    # Toy character BPE: no pre-tokenizer, boundary markers, byte fallback or special tokens.
