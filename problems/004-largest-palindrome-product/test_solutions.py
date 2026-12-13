"""Tests for Project Euler #4.  Run from the repository root:  pytest"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


def _load(name):
    # load by path, so every problem folder can have its own brute.py / fast.py
    spec = importlib.util.spec_from_file_location(f"pe004_{name}", HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


brute = _load("brute")
fast = _load("fast")


def is_palindrome(n):
    return str(n) == str(n)[::-1]


def test_example_two_digits():
    # 9009 = 91 * 99
    assert brute.solve(2) == 9009
    assert fast.solve(2) == 9009


def test_answer():
    assert fast.solve(3) == 906609
    assert 913 * 993 == 906609 and 913 == 11 * 83


def test_brute_and_fast_agree_three_digits():
    assert brute.solve(3) == fast.solve(3)


@pytest.mark.parametrize("digits, expected", [
    (4, 99000099),
    (5, 9966006699),
])
def test_larger_sizes(digits, expected):
    # same values as OEIS A308803
    assert fast.solve(digits) == expected


def test_even_length_palindromes_are_multiples_of_11():
    for n in range(1, 1_000_000):
        s = str(n)
        if len(s) % 2 == 0 and is_palindrome(n):
            assert n % 11 == 0, n


def test_odd_length_palindromes_need_not_be():
    assert 101 % 11 != 0 and 12321 % 11 != 0


def test_six_digit_answer_is_guaranteed():
    # 777 * 143 is already a six-digit palindrome, so the answer has six digits
    assert 777 * 143 == 111111 and is_palindrome(111111)
