"""Hashcat-style mutation rules for password generation."""

DIGITS = "0123456789"
SYMBOLS = "!@#$%^&*"
LEET_MAP = {
    'a': '4', 'e': '3', 'i': '1', 'o': '0',
    's': '5', 't': '7', 'b': '8', 'g': '9',
}


def append_digit(word: str) -> list[str]:
    """Append each digit 0-9 to the word."""
    return [word + d for d in DIGITS]


def prepend_symbol(word: str) -> list[str]:
    """Prepend common symbols to the word."""
    return [s + word for s in SYMBOLS]


def leet_speak(word: str) -> list[str]:
    """Apply leet-speak substitutions."""
    result = word
    for char, replacement in LEET_MAP.items():
        result = result.replace(char, replacement).replace(char.upper(), replacement)
    return [result] if result != word else []


def capitalize(word: str) -> list[str]:
    """Capitalize the first letter."""
    return [word.capitalize()]


def reverse(word: str) -> list[str]:
    """Reverse the word."""
    return [word[::-1]]


def duplicate(word: str) -> list[str]:
    """Duplicate the word."""
    return [word + word]


def append_year(word: str) -> list[str]:
    """Append common years to the word."""
    years = [str(y) for y in range(1990, 2026)]
    return [word + y for y in years]


def toggle_case(word: str) -> list[str]:
    """Toggle the case of each character."""
    return [word.swapcase()]


ALL_RULES = [
    append_digit,
    prepend_symbol,
    leet_speak,
    capitalize,
    reverse,
    duplicate,
    append_year,
    toggle_case,
]
