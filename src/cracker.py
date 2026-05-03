"""PasswordCracker — cracks hashes against a wordlist with mutation rules."""

import hashlib
from .wordlist import WordlistEngine


def _hash(plaintext: str, algorithm: str) -> str:
    """Compute the hash of a plaintext string."""
    algorithm = algorithm.lower()
    if algorithm == "sha256":
        return hashlib.sha256(plaintext.encode()).hexdigest()
    elif algorithm == "md5":
        return hashlib.md5(plaintext.encode()).hexdigest()
    elif algorithm == "sha1":
        return hashlib.sha1(plaintext.encode()).hexdigest()
    else:
        raise ValueError(f"Unsupported algorithm: {algorithm}")


class PasswordCracker:
    """Cracks a password hash using a wordlist and mutation rules."""

    def __init__(self, algorithm: str = "sha256", rules=None):
        self.algorithm = algorithm.lower()
        self.engine = WordlistEngine(rules=rules)

    def crack(self, target_hash: str, base_words: list[str]) -> str | None:
        """
        Attempt to crack a single hash.

        Returns the plaintext if found, otherwise None.
        """
        target_hash = target_hash.lower()
        candidates = self.engine.generate(base_words)
        for candidate in candidates:
            if _hash(candidate, self.algorithm) == target_hash:
                return candidate
        return None

    def crack_batch(self, hashes: dict[str, str], base_words: list[str]) -> dict[str, str | None]:
        """
        Crack multiple hashes at once.

        Parameters
        ----------
        hashes : dict[str, str]
            Mapping of identifier → hash value.
        base_words : list[str]
            Words to mutate and try.

        Returns
        -------
        dict[str, str | None]
            Mapping of identifier → plaintext (or None if not cracked).
        """
        # Build candidate → hash lookup once
        candidates = self.engine.generate(base_words)
        candidate_hashes = {c: _hash(c, self.algorithm) for c in candidates}

        results: dict[str, str | None] = {}
        for identifier, target_hash in hashes.items():
            target_hash_lower = target_hash.lower()
            found = None
            for candidate, h in candidate_hashes.items():
                if h == target_hash_lower:
                    found = candidate
                    break
            results[identifier] = found
        return results
