# Mathematical intuition
## BPE worked example
Corpus: `low` × 5, `lower` × 2, `new` × 3. Initial symbols are characters. Pair `(l,o)` occurs 7 times and `(o,w)` occurs 7 times. With lexicographic tie-breaking choose `(l,o)`, giving `lo w` and `lo w e r`. Next merge `(lo,w)` with frequency 7. This illustrates frequency-weighted pair counting, not a production tokenizer's exact rules.

## WordPiece association intuition
A commonly taught approximation is score(a,b) = count(a,b)/(count(a) × count(b)). A pair with count 10 and individual counts 20 and 25 scores 0.02; a pair with count 20 and individual counts 100 and 100 scores 0.002. The rarer but more associated pair wins under this heuristic.

## Unigram likelihood
For segmentation s=(t1,...,tk), P(s)=product P(ti). Maximize sum log P(ti), equivalently minimize negative log probability. If P(ab)=0.15, P(a)=0.4 and P(b)=0.3, the single piece has probability 0.15 versus 0.12 for two pieces. Viterbi finds the best segmentation; training can marginalize over alternatives.

## Embedding lookup and vocabulary cost
For vocabulary V and hidden width d, E has shape (V,d). Token ID i selects row E[i]; this equals one-hot(i) × E. For batch B and length L the output shape is (B,L,d). At V=50,000 and d=4096, E has 204,800,000 parameters, or 409.6 MB in FP16 (decimal units). Untied output weights can add another similarly sized matrix.

## Budget and cost
If context capacity is 8192 and output reserve is 1024, at most 7168 input tokens fit, including overhead. With illustrative rates $2/million input and $8/million output, 6000 input + 500 output costs $0.016. These are hypothetical rates, not a provider quote.
