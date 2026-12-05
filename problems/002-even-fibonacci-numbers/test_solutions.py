"""Tests for Project Euler #2.  Run from the repository root:  pytest"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


def _load(name):
    # load by path, so every problem folder can have its own brute.py / fast.py
    spec = importlib.util.spec_from_file_location(f"pe002_{name}", HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


brute = _load("brute")
fast = _load("fast")


def fib_from_1_2(limit):
    out, a, b = [], 1, 2
    while a <= limit:
        out.append(a)
        a, b = b, a + b
    return out


def even_terms(limit):
    # the even terms, built with the recurrence that fast.py uses
    out, a, b = [], 2, 8
    while a <= limit:
        out.append(a)
        a, b = b, 4 * b + a
    return out


def test_small_example():
    # 1, 2, 3, 5, 8, 13, 21, 34, 55, 89: even terms 2 + 8 + 34
    assert brute.solve(100) == 44
    assert fast.solve(100) == 44


def test_answer_four_million():
    assert brute.solve(4_000_000) == 4613732
    assert fast.solve(4_000_000) == 4613732


def test_every_third_term_is_even():
    terms = fib_from_1_2(10**30)
    # the sequence 1, 2, 3, 5, ... is odd, even, odd, odd, even, odd, ...
    for i, t in enumerate(terms):
        assert (t % 2 == 0) == (i % 3 == 1)


def test_even_recurrence_matches_the_sequence():
    limit = 10**50
    assert even_terms(limit) == [t for t in fib_from_1_2(limit) if t % 2 == 0]


def test_step_counts():
    assert len(fib_from_1_2(4_000_000)) == 32
    assert len(even_terms(4_000_000)) == 11


@pytest.mark.parametrize("limit", list(range(0, 300)) + [10**k for k in range(3, 40)])
def test_brute_and_fast_agree(limit):
    assert fast.solve(limit) == brute.solve(limit)
