# Project Euler 3: Largest prime factor
# Brute force: try every d up to n and keep the largest prime divisor.


def is_prime(d):
    k = 2
    while k * k <= d:
        if d % k == 0:
            return False
        k += 1
    return True


def solve(n):
    largest = 1
    for d in range(2, n + 1):
        if n % d == 0 and is_prime(d):
            largest = d
    return largest


if __name__ == "__main__":
    print(solve(13195))  # 29 (for 600851475143 this loop would run for hours)
