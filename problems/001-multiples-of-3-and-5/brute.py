"""Project Euler #1, brute force: check every number below n.

    python brute.py            -> 233168
    python brute.py 10         -> 23
    python brute.py --measure  -> time 10^7 iterations and extrapolate to 10^18

Time O(n), memory O(1).
"""
import sys
import time


def solve(n: int = 1000) -> int:
    """Sum of all natural numbers below n that are multiples of 3 or 5."""
    total = 0
    for x in range(1, n):
        if x % 3 == 0 or x % 5 == 0:
            total += x
    return total


def measure(iterations: int = 10_000_000) -> None:
    """How long would the loop take for n = 10^18 on this machine?"""
    start = time.perf_counter()
    solve(iterations)
    seconds = time.perf_counter() - start
    per_second = iterations / seconds
    years = 10**18 / per_second / 31_557_600
    print(f"{iterations:,} iterations in {seconds:.2f} s "
          f"({per_second / 1e6:.1f} million per second)")
    print(f"n = 10^18 would take about {years:,.0f} years")


if __name__ == "__main__":
    if "--measure" in sys.argv[1:]:
        measure()
    else:
        print(solve(int(sys.argv[1]) if len(sys.argv) > 1 else 1000))
