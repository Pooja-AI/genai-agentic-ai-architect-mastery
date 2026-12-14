import re
import argparse

def pad(ids, length, pad_id=0):
    ids = ids[:length]
    return ids + [pad_id]*(length-len(ids)), [1]*len(ids)+[0]*(length-len(ids))

def chunks(ids, size, overlap):
    if not 0 <= overlap < size: raise ValueError('invalid overlap')
    result=[]
    for i in range(0,len(ids),size-overlap):
        result.append(ids[i:i+size])
        if i+size >= len(ids): break
    return result

def cost(i,o,ir=2,orr=8): return (i*ir+o*orr)/1_000_000

def main():
    text='AI learns! AI helps.'
    print('Characters:',list(text))
    words=re.findall(r"\w+|[^\w\s]",text)
    vocab={w:i+1 for i,w in enumerate(sorted(set(words)))}
    ids=[vocab[w] for w in words]
    print('Toy word tokens:',words,'IDs:',ids)
    print('UTF-8 bytes:',list('café'.encode('utf-8')))
    print('Padding:',pad(ids,10)); print('Chunks:',chunks(ids,3,1))
    print('Illustrative cost:',cost(6000,500))
    assert pad([1,2],4)==([1,2,0,0],[1,1,0,0])
    assert chunks([1,2,3,4],3,1)==[[1,2,3],[3,4]]
    assert abs(cost(6000,500)-.016)<1e-12

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--hf',action='store_true'); args=parser.parse_args()
    main()
    if args.hf:
        from transformers import AutoTokenizer
        for name in ['bert-base-uncased','gpt2']:
            tok=AutoTokenizer.from_pretrained(name)
            for text in ['unhappiness','café','123456789','def foo():','తెలుగు']:
                ids=tok.encode(text,add_special_tokens=False)
                print(name,text,tok.convert_ids_to_tokens(ids),len(ids))
            ids=tok.encode('Token-aware chunking for enterprise documents.',add_special_tokens=False)
            print('Real tokenizer chunks:',[tok.decode(c) for c in chunks(ids,5,1)])
