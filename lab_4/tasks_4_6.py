import string
from itertools import groupby


def is_pangram(text: str, alphabet: str = string.ascii_lowercase) -> bool:
    required = set(alphabet.lower())
    present = {ch.lower() for ch in text if ch.isalpha() and ch.lower() in required}
    return required.issubset(present)


def group_by_length(words: list[str]) -> dict[int, list[str]]:
    grouped: dict[int, list[str]] = {}
    for word in words:
        grouped.setdefault(len(word), []).append(word)
    return grouped


def compress_string(text: str) -> str:
    if not text:
        return ""
    compressed_parts = [
        f"{char}{sum(1 for _ in group)}"
        for char, group in groupby(text)
    ]
    compressed = "".join(compressed_parts)
    return compressed if len(compressed) < len(text) else text
import pytest


@pytest.mark.parametrize(
    "phrase",
    [
        "The quick brown fox jumps over the lazy dog",
        "Pack my box with five dozen liquor jugs.",
        "Sphinx of black quartz, judge my vow!",
    ],
)
def test_is_pangram_valid(phrase: str) -> None:
    assert is_pangram(phrase) is True


@pytest.mark.parametrize(
    "phrase",
    [
        "",
        "   ",
        "!@#$%^&*()_+-=[]{};':\",./<>?",
        "The quick brown fox jumps over the lazy do",
        "The quick brown fox jumps over the lazi dg",
        "1234567890! Hello, world!",
    ],
)
def test_is_pangram_invalid(phrase: str) -> None:
    assert is_pangram(phrase) is False


def test_group_by_length_varied() -> None:
    assert group_by_length(["cat", "dog", "elephants", "bee", "ant", "lion"]) == {
        3: ["cat", "dog", "bee", "ant"],
        9: ["elephants"],
        4: ["lion"],
    }


def test_group_by_length_same_length() -> None:
    assert group_by_length(["one", "two", "six"]) == {
        3: ["one", "two", "six"],
    }


def test_group_by_length_empty_list() -> None:
    assert group_by_length([]) == {}


def test_group_by_length_with_empty_strings() -> None:
    assert group_by_length(["", "a", "", "ab", "b"]) == {
        0: ["", ""],
        1: ["a", "b"],
        2: ["ab"],
    }

import unittest


class TestCompressString(unittest.TestCase):
    def test_long_repeats(self):
        self.assertEqual(compress_string("aabcccccaaa"), "a2b1c5a3")

    def test_no_repeats(self):
        self.assertEqual(compress_string("abcdef"), "abcdef")

    def test_single_character(self):
        self.assertEqual(compress_string("x"), "x")

    def test_empty_string(self):
        self.assertEqual(compress_string(""), "")

    def test_not_shorter_returns_original(self):
        self.assertEqual(compress_string("aabbcc"), "aabbcc")


if __name__ == "__main__":
    unittest.main()