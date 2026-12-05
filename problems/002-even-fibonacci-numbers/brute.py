# Project Euler 2: Even Fibonacci numbers
# Brute force: walk every Fibonacci number, add the even ones.


def solve(limit):
    a, b = 1, 2
    total = 0
    while a <= limit:
        if a % 2 == 0:
            total += a
        a, b = b, a + b
    return total


if __name__ == "__main__":
    print(solve(4_000_000))  # 4613732
