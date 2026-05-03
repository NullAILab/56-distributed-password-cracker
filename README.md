# Distributed Password Cracker

![Python](https://img.shields.io/badge/python-3.11-blue?logo=python)
![Tests](https://img.shields.io/badge/tests-29%20passed-brightgreen)
![License](https://img.shields.io/badge/license-MIT-green)

Pure-Python rule-based password cracking engine with Hashcat-style mutations, wordlist generation, multi-hash batch cracking, and Markov chain candidate generation — zero external dependencies.

## Modules

| Module | Description |
|--------|-------------|
| `rules.py` | 8 mutation rules: append_digit, prepend_symbol, leet_speak, capitalize, reverse, duplicate, append_year, toggle_case |
| `wordlist.py` | WordlistEngine — applies rules to base words, deduplicates candidates |
| `cracker.py` | PasswordCracker — crack SHA256/MD5/SHA1 hashes, batch mode |
| `markov.py` | MarkovChainGenerator — bigram/trigram chain for probabilistic candidates |

## Usage

```python
from src import PasswordCracker, MarkovChainGenerator
import hashlib

# Crack a single hash
cracker = PasswordCracker(algorithm="sha256")
target = hashlib.sha256(b"Password1").hexdigest()
result = cracker.crack(target, base_words=["password", "admin", "letmein"])
print(result)  # Password1  (found via capitalize + append_digit rules)

# Generate Markov candidates
gen = MarkovChainGenerator(order=2, seed=42)
gen.train(["password", "letmein", "qwerty", "monkey"])
candidates = gen.generate(20)
```

## Running Tests

```bash
python -m pytest tests/ -q
```

## License

MIT
