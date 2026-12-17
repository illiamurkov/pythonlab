import re
import string
from typing import Any


def is_strong_password(password: str) -> bool:
    if len(password) < 8:
        return False
    has_upper = any(ch.isupper() for ch in password)
    has_lower = any(ch.islower() for ch in password)
    has_digit = any(ch.isdigit() for ch in password)
    specials = set("!@#$%^&*()-_=+[]{}|;:,.<>?/")
    has_special = any(ch in specials for ch in password)
    return has_upper and has_lower and has_digit and has_special


def flatten_list(nested: list[Any]) -> list[Any]:
    result: list[Any] = []
    for item in nested:
        if isinstance(item, list):
            result.extend(flatten_list(item))
        else:
            result.append(item)
    return result


def word_frequency(text: str) -> dict[str, int]:
    freqs: dict[str, int] = {}
    punctuation = string.punctuation + "«»—–…“”"
    for raw_token in text.split():
        cleaned = raw_token.strip(punctuation).lower()
        if cleaned:
            freqs[cleaned] = freqs.get(cleaned, 0) + 1
    return freqs


def divide_elements(numbers: list[float], divisor: float) -> list[float]:
    if divisor == 0:
        raise ValueError("Делитель не должен быть равен нулю.")
    return [x / divisor for x in numbers]

import pytest


@pytest.mark.parametrize(
    "password",
    [
        "Abcdef1!",
        "Str0ng@Pass2026",
        "My_P@ssw0rd#",
    ],
)
def test_is_strong_password_valid(password: str) -> None:
    assert is_strong_password(password) is True


@pytest.mark.parametrize(
    "password",
    [
        "Ab1!",          # слишком короткий (< 8)
        "abcdef1!",      # нет заглавных
        "ABCDEF1!",      # нет строчных
        "Abcdefgh!",     # нет цифр
        "Abcdefg1",      # нет спецсимволов
        "",              # пустой
    ],
)
def test_is_strong_password_invalid_conditions(password: str) -> None:
    assert is_strong_password(password) is False


def test_flatten_list_flat() -> None:
    assert flatten_list([1, 2, 3, 4]) == [1, 2, 3, 4]


def test_flatten_list_deeply_nested() -> None:
    assert flatten_list([1, [2, [3, 4], 5], 6]) == [1, 2, 3, 4, 5, 6]


def test_flatten_list_with_empty_sublists() -> None:
    assert flatten_list([[], [1, [], [2, []]], []]) == [1, 2]


def test_flatten_list_empty() -> None:
    assert flatten_list([]) == []


@pytest.fixture
def sample_texts() -> dict[str, str]:
    return {
        "case_and_punct": "Cat, cat! The cat sat on the mat. MAT?",
        "empty": "",
        "only_punct": "... --- !!!",
    }


def test_word_frequency_case_and_punctuation(sample_texts: dict[str, str]) -> None:
    assert word_frequency(sample_texts["case_and_punct"]) == {
        "cat": 3,
        "the": 2,
        "sat": 1,
        "on": 1,
        "mat": 2,
    }


def test_word_frequency_empty_and_punct_only(sample_texts: dict[str, str]) -> None:
    assert word_frequency(sample_texts["empty"]) == {}
    assert word_frequency(sample_texts["only_punct"]) == {}


def test_divide_elements_positive_negative_floats() -> None:
    assert divide_elements([10, -20, 5.5], 2) == pytest.approx([5.0, -10.0, 2.75])
    assert divide_elements([3.0, -6.0], -1.5) == pytest.approx([-2.0, 4.0])


def test_divide_elements_empty_list() -> None:
    assert divide_elements([], 5) == []


def test_divide_elements_zero_divisor() -> None:
    with pytest.raises(ValueError, match="нулю"):
        divide_elements([1, 2, 3], 0)