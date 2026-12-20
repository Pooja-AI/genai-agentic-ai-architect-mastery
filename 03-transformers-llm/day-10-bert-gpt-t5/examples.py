import runpy
from pathlib import Path
for name in ['bert-input-embeddings.py', 'bert-parameter-calculator.py', 'bert-masked-language-modeling.py', 'gpt2-parameter-calculator.py', 'gpt2-weight-tying.py', 'gpt-next-token-prediction.py', 'modern-llm-parameter-calculator.py', 't5-span-corruption.py', 't5-parameter-calculator.py', 'model-memory-calculator.py']:
    print("\n",name); runpy.run_path(str(Path(__file__).parent/name))
