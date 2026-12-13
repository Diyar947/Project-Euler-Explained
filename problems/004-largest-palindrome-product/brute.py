# Project Euler 4: Largest palindrome product
# Brute force: try every pair of d-digit numbers and keep the largest palindrome.


def solve(digits):
    lo, hi = 10 ** (digits - 1), 10 ** digits
    best = 0
    for a in range(lo, hi):
        for b in range(lo, hi):
            p = a * b
            if str(p) == str(p)[::-1] and p > best:
                best = p
    return best


if __name__ == "__main__":
    print(solve(3))  # 906609
