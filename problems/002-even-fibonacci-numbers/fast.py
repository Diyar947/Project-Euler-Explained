# Project Euler 2: Even Fibonacci numbers
# Even terms only: 2, 8, 34, 144, ... follow E(k) = 4*E(k-1) + E(k-2).


def solve(limit):
    a, b = 2, 8
    total = 0
    while a <= limit:
        total += a
        a, b = b, 4 * b + a
    return total


if __name__ == "__main__":
    print(solve(4_000_000))  # 4613732
