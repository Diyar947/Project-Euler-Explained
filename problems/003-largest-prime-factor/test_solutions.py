"""Tests for Project Euler #3.  Run from the repository root:  pytest"""
import importlib.util
import math
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


def _load(name):
    # load by path, so every problem folder can have its own brute.py / fast.py
    spec = importlib.util.spec_from_file_location(f"pe003_{name}", HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


brute = _load("brute")
fast = _load("fast")


def prime_factors(n):
    out, d = [], 2
    while d * d <= n:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def test_example_13195():
    # 13195 = 5 * 7 * 13 * 29
    assert brute.solve(13195) == 29
    assert fast.solve(13195) == 29


def test_answer():
    assert fast.solve(600851475143) == 6857


def test_factorization_of_the_number():
    factors = prime_factors(600851475143)
    assert factors == [71, 839, 1471, 6857]
    assert math.prod(factors) == 600851475143


@pytest.mark.parametrize("n", range(2, 3001))
def test_brute_and_fast_agree(n):
    assert fast.solve(n) == brute.solve(n)


@pytest.mark.parametrize("n, expected", [
    (8, 2),            # 2 * 2 * 2: d must not move after a division
    (97, 97),          # a prime is its own largest prime factor
    (2**40, 2),
    (999_999_000_001, 999_999_000_001),   # a 12-digit prime
    (600_851_475_143 * 2, 6857),
])
def test_special_cases(n, expected):
    assert fast.solve(n) == expected
