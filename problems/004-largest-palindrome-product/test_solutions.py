"""Tests for Project Euler #4.  Run from the repository root:  pytest"""
import contextlib
import importlib.util
import io
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


def _run(name):
    # run the script by path (each problem folder has its own brute.py / fast.py) and keep its variables
    spec = importlib.util.spec_from_file_location(f"pe004_{name}", HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(module)
    return module


def is_palindrome(n):
    return str(n) == str(n)[::-1]


def search(lo, hi, use11):
    # the same loops as fast.py / idea1.py, for any number of digits (test helper)
    best = 0
    for a in range(hi, lo - 1, -1):
        start, step = ((a, -1) if a % 11 == 0 else (a - a % 11, -11)) if use11 else (a, -1)
        for b in range(start, lo - 1, step):
            p = a * b
            if p <= best:
                break
            if is_palindrome(p):
                best = p
    return best


@pytest.mark.parametrize("name", ["brute", "idea1", "fast"])
def test_answer(name):
    assert _run(name).best == 906609


def test_answer_factors():
    assert 913 * 993 == 906609 and 913 == 11 * 83


def test_example_two_digits():
    # 9009 = 91 * 99
    assert search(10, 99, use11=False) == 9009
    assert search(10, 99, use11=True) == 9009


@pytest.mark.parametrize("lo, hi, expected", [
    (1000, 9999, 99000099),
    (10000, 99999, 9966006699),
])
def test_larger_sizes(lo, hi, expected):
    # same values as OEIS A308803
    assert search(lo, hi, use11=True) == expected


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
