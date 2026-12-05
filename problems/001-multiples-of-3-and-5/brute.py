# Project Euler 1: Multiples of 3 and 5
# Brute force: check every number below n.


def solve(n):
    total = 0
    for x in range(1, n):
        if x % 3 == 0 or x % 5 == 0:
            total += x
    return total


if __name__ == "__main__":
    print(solve(1000))  # 233168
