# Module 04 — Day 08: BM25 and Sparse Retrieval
**GenAI & Agentic AI Architect Mastery | 8/20 days prepared | 3 hours**

Read learning-notes.md, mathematical-intuition.md, enterprise case. Run examples.py, tests, and notebook; inspect benchmark-results.json; attempt 100-mark assessment; update tracker.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python examples.py
python -m unittest -v test_examples
jupyter notebook
```

Actual offline positional inverted index and BM25 (positive Lucene-style IDF, textbook saturated TF factor with k1+1 numerator), TF-IDF cosine, exact artifact keyword lookup, phrase matching, AND/OR, authorized-snapshot statistics and static filters. Compare 11 synthetic queries on 12 authorized documents with Day04 tiny linear contrastive encoder (retrained/copied code; no neural transformer). This is not Lucene byte-for-byte score equivalence or a production search engine. The toy analyzer splits hyphens/version punctuation; exact artifact fields preserve identifiers. Real auth, distributed index, WAND, learned sparse and synonyms not implemented. Optional OpenSearch REST practice is not executed; no engine installed/credentials needed. Next: Day 09 Hybrid Search and RRF.
