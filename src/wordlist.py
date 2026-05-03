"""WordlistEngine — applies mutation rules to base words to generate candidates."""

from .rules import ALL_RULES


class WordlistEngine:
    """Generates password candidates by applying mutation rules to base words."""

    def __init__(self, rules=None):
        self.rules = rules if rules is not None else ALL_RULES

    def generate(self, base_words: list[str]) -> list[str]:
        """Apply all rules to each base word and return unique candidates."""
        candidates = []
        seen = set()

        for word in base_words:
            # Include the original word
            if word not in seen:
                candidates.append(word)
                seen.add(word)

            for rule in self.rules:
                for variant in rule(word):
                    if variant not in seen:
                        candidates.append(variant)
                        seen.add(variant)

        return candidates

    def generate_from_file(self, path: str) -> list[str]:
        """Load base words from a file and generate candidates."""
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            base_words = [line.strip() for line in fh if line.strip()]
        return self.generate(base_words)
