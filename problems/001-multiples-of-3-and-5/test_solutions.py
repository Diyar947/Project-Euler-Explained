"""Tests for Project Euler #1.  Run from the repository root:  pytest"""
import importlib.util
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent


def _load(name):
    # load by path, so every problem folder can have its own brute.py / fast.py
    spec = importlib.util.spec_from_file_location(f"pe001_{name}", HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


brute = _load("brute")
fast = _load("fast")


def test_example_below_10():
    assert brute.solve(10) == 23
    assert fast.solve(10) == 23


def test_answer_below_1000():
    assert brute.solve(1000) == 233168
    assert fast.solve(1000) == 233168


@pytest.mark.parametrize("n", range(0, 2001))
def test_brute_and_fast_agree(n):
    assert fast.solve(n) == brute.solve(n)


@pytest.mark.parametrize("k, n, expected", [
    (3, 1000, 166833),
    (5, 1000, 99500),
    (15, 1000, 33165),
    (3, 3, 0),      # "below n": n itself is not counted
    (3, 4, 3),
])
def test_gauss_sums(k, n, expected):
    assert fast.S(k, n) == expected


def test_huge_n_matches_independent_formula():
    n = 10**18
    # count of multiples of k below n, then k * m(m+1)/2, written out directly
    m3, m5, m15 = (n - 1) // 3, (n - 1) // 5, (n - 1) // 15
    expected = (3 * m3 * (m3 + 1) + 5 * m5 * (m5 + 1) - 15 * m15 * (m15 + 1)) // 2
    assert fast.solve(n) == expected
