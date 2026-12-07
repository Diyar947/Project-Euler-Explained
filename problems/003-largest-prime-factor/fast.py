# Project Euler 3: Largest prime factor
# Divide and shrink: divide out every factor; what is left at the end is the answer.


def solve(n):
    d = 2
    while d * d <= n:
        if n % d == 0:
            n //= d
        else:
            d += 1
    return n


if __name__ == "__main__":
    print(solve(600851475143))  # 6857
