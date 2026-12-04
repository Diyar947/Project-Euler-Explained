"""Project Euler #1, closed form: Gauss sums + inclusion-exclusion.

    python fast.py                        -> 233168
    python fast.py 1000000000000000000    -> instant, even for n = 10^18

Time O(1) arithmetic operations, memory O(1).
"""
import sys


def S(k: int, n: int) -> int:
    """Sum of the multiples of k below n: k * (1 + 2 + ... + m), m = (n-1)//k."""
    m = (n - 1) // k
    return k * m * (m + 1) // 2


def solve(n: int = 1000) -> int:
    """Sum of all natural numbers below n that are multiples of 3 or 5."""
    return S(3, n) + S(5, n) - S(15, n)


if __name__ == "__main__":
    print(solve(int(sys.argv[1]) if len(sys.argv) > 1 else 1000))
