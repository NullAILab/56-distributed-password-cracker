"""Tests for distributed password cracker — rules, wordlist, cracker, markov."""
from __future__ import annotations
import hashlib
import unittest

from src.rules import (
    append_digit, prepend_symbol, leet_speak, capitalize,
    reverse, duplicate, append_year, toggle_case, ALL_RULES,
)
from src.wordlist import WordlistEngine
from src.cracker import PasswordCracker, _hash
from src.markov import MarkovChainGenerator


# ── Mutation rules ────────────────────────────────────────────────────────────

class TestRules(unittest.TestCase):

    def test_append_digit_produces_10(self):
        results = append_digit("pass")
        self.assertEqual(len(results), 10)
        self.assertIn("pass0", results)
        self.assertIn("pass9", results)

    def test_prepend_symbol_produces_variants(self):
        results = prepend_symbol("word")
        self.assertGreater(len(results), 0)
        self.assertTrue(all(r.endswith("word") for r in results))

    def test_leet_speak_substitution(self):
        results = leet_speak("password")
        self.assertTrue(len(results) > 0)
        result = results[0]
        self.assertIn("4", result)  # a → 4
        self.assertIn("0", result)  # o → 0

    def test_leet_speak_no_change_returns_empty(self):
        # word with no leet-mappable chars
        results = leet_speak("xyz")
        self.assertEqual(results, [])

    def test_capitalize(self):
        self.assertEqual(capitalize("hello"), ["Hello"])

    def test_reverse(self):
        self.assertEqual(reverse("abc"), ["cba"])

    def test_duplicate(self):
        self.assertEqual(duplicate("cat"), ["catcat"])

    def test_append_year_includes_years(self):
        results = append_year("pass")
        years = [r[4:] for r in results]
        self.assertIn("2024", years)
        self.assertIn("1999", years)

    def test_toggle_case(self):
        self.assertEqual(toggle_case("Hello"), ["hELLO"])

    def test_all_rules_list_nonempty(self):
        self.assertGreater(len(ALL_RULES), 5)


# ── WordlistEngine ────────────────────────────────────────────────────────────

class TestWordlistEngine(unittest.TestCase):

    def test_generate_includes_base_words(self):
        engine = WordlistEngine()
        candidates = engine.generate(["hello"])
        self.assertIn("hello", candidates)

    def test_generate_applies_rules(self):
        engine = WordlistEngine()
        candidates = engine.generate(["pass"])
        # append_digit should add pass0..pass9
        self.assertIn("pass0", candidates)

    def test_generate_deduplicates(self):
        engine = WordlistEngine()
        candidates = engine.generate(["abc", "abc"])
        self.assertEqual(len(candidates), len(set(candidates)))

    def test_custom_rules(self):
        engine = WordlistEngine(rules=[append_digit])
        candidates = engine.generate(["x"])
        self.assertIn("x5", candidates)
        # Should not have prepend_symbol results
        self.assertFalse(any(c.endswith("x") and c[0] in "!@#" for c in candidates))

    def test_generate_multiple_bases(self):
        engine = WordlistEngine(rules=[capitalize])
        candidates = engine.generate(["alice", "bob"])
        self.assertIn("Alice", candidates)
        self.assertIn("Bob", candidates)


# ── PasswordCracker ───────────────────────────────────────────────────────────

class TestPasswordCracker(unittest.TestCase):

    def _make_hash(self, plaintext: str, algo: str) -> str:
        return hashlib.new(algo, plaintext.encode()).hexdigest()

    def test_crack_sha256_simple(self):
        cracker = PasswordCracker(algorithm="sha256", rules=[])
        target = self._make_hash("hello", "sha256")
        result = cracker.crack(target, ["hello", "world"])
        self.assertEqual(result, "hello")

    def test_crack_md5_simple(self):
        cracker = PasswordCracker(algorithm="md5", rules=[])
        target = self._make_hash("secret", "md5")
        result = cracker.crack(target, ["secret"])
        self.assertEqual(result, "secret")

    def test_crack_with_rule_capitalization(self):
        cracker = PasswordCracker(algorithm="sha256", rules=[capitalize])
        target = self._make_hash("Hello", "sha256")
        result = cracker.crack(target, ["hello"])
        self.assertEqual(result, "Hello")

    def test_crack_returns_none_on_miss(self):
        cracker = PasswordCracker(algorithm="sha256", rules=[])
        target = self._make_hash("notinlist", "sha256")
        result = cracker.crack(target, ["alpha", "beta"])
        self.assertIsNone(result)

    def test_crack_batch(self):
        cracker = PasswordCracker(algorithm="sha256", rules=[])
        hashes = {
            "user1": self._make_hash("pass1", "sha256"),
            "user2": self._make_hash("pass2", "sha256"),
        }
        results = cracker.crack_batch(hashes, ["pass1", "pass2", "pass3"])
        self.assertEqual(results["user1"], "pass1")
        self.assertEqual(results["user2"], "pass2")

    def test_crack_batch_partial_miss(self):
        cracker = PasswordCracker(algorithm="sha256", rules=[])
        hashes = {"u1": self._make_hash("found", "sha256"), "u2": self._make_hash("missing", "sha256")}
        results = cracker.crack_batch(hashes, ["found"])
        self.assertEqual(results["u1"], "found")
        self.assertIsNone(results["u2"])

    def test_hash_function(self):
        self.assertEqual(_hash("abc", "sha256"), hashlib.sha256(b"abc").hexdigest())
        self.assertEqual(_hash("abc", "md5"),    hashlib.md5(b"abc").hexdigest())

    def test_unsupported_algo_raises(self):
        with self.assertRaises(ValueError):
            _hash("x", "sha999")


# ── MarkovChainGenerator ──────────────────────────────────────────────────────

class TestMarkovChain(unittest.TestCase):

    TRAINING = ["password", "passphrase", "secret", "hello", "admin",
                "letmein", "qwerty", "welcome", "monkey", "dragon"]

    def test_train_and_generate(self):
        gen = MarkovChainGenerator(order=2, seed=42)
        gen.train(self.TRAINING)
        results = gen.generate(5)
        self.assertEqual(len(results), 5)

    def test_generated_are_strings(self):
        gen = MarkovChainGenerator(order=2, seed=1)
        gen.train(self.TRAINING)
        results = gen.generate(3)
        for r in results:
            self.assertIsInstance(r, str)

    def test_length_constraint(self):
        gen = MarkovChainGenerator(order=2, seed=0)
        gen.train(self.TRAINING)
        results = gen.generate(10, min_len=4, max_len=8)
        for r in results:
            self.assertGreaterEqual(len(r), 4)
            self.assertLessEqual(len(r), 8)

    def test_untrained_raises(self):
        gen = MarkovChainGenerator(order=2)
        with self.assertRaises(RuntimeError):
            gen.generate(1)

    def test_order_1_works(self):
        gen = MarkovChainGenerator(order=1, seed=7)
        gen.train(self.TRAINING)
        results = gen.generate(3)
        self.assertGreater(len(results), 0)

    def test_invalid_order_raises(self):
        with self.assertRaises(ValueError):
            MarkovChainGenerator(order=0)


if __name__ == "__main__":
    unittest.main()
