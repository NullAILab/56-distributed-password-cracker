"""MarkovChainGenerator — bigram/trigram Markov chain for password generation."""

import random
from collections import defaultdict


class MarkovChainGenerator:
    """Builds n-gram Markov chains from training words and generates candidates."""

    def __init__(self, order: int = 2, seed: int | None = None):
        """
        Parameters
        ----------
        order : int
            1 = unigram, 2 = bigram, 3 = trigram.
        seed : int | None
            Random seed for reproducibility.
        """
        if order < 1:
            raise ValueError("order must be >= 1")
        self.order = order
        self.rng = random.Random(seed)
        self._chain: dict[str, list[str]] = defaultdict(list)
        self._starts: list[str] = []

    def train(self, words: list[str]) -> None:
        """Build the Markov chain from a list of training words."""
        self._chain.clear()
        self._starts.clear()

        for word in words:
            word = word.strip()
            if len(word) < self.order + 1:
                continue
            # Record valid starting n-grams
            self._starts.append(word[: self.order])
            # Build transitions
            for i in range(len(word) - self.order):
                key = word[i: i + self.order]
                next_char = word[i + self.order]
                self._chain[key].append(next_char)

    def generate(self, n: int, min_len: int = 4, max_len: int = 12) -> list[str]:
        """
        Generate n candidate strings using the trained chain.

        Parameters
        ----------
        n : int
            Number of candidates to generate.
        min_len : int
            Minimum length of generated candidates.
        max_len : int
            Maximum length of generated candidates.
        """
        if not self._starts:
            raise RuntimeError("Model not trained. Call train() first.")

        results = []
        attempts = 0
        max_attempts = n * 50

        while len(results) < n and attempts < max_attempts:
            attempts += 1
            current = self.rng.choice(self._starts)
            candidate = current

            for _ in range(max_len - self.order):
                key = candidate[-self.order:]
                if key not in self._chain or not self._chain[key]:
                    break
                next_char = self.rng.choice(self._chain[key])
                candidate += next_char

            if min_len <= len(candidate) <= max_len:
                results.append(candidate)

        return results
