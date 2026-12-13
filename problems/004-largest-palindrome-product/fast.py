# Project Euler 4: Largest palindrome product
# Count down, break early, and let one factor step by 11 (every even-length palindrome is a multiple of 11).


def solve(digits):
    lo, hi = 10 ** (digits - 1), 10 ** digits - 1
    best = 0
    for a in range(hi, lo - 1, -1):
        start, step = (a, -1) if a % 11 == 0 else (a - a % 11, -11)
        for b in range(start, lo - 1, step):
            p = a * b
            if p <= best:
                break
            if str(p) == str(p)[::-1]:
                best = p
    return best


if __name__ == "__main__":
    print(solve(3))  # 906609
