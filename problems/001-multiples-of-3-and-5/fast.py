# Project Euler 1: Multiples of 3 and 5
# Closed form: S(k) = k * m(m+1)/2 sums the multiples of k below n.


def S(k, n):
    m = (n - 1) // k
    return k * m * (m + 1) // 2


def solve(n):
    return S(3, n) + S(5, n) - S(15, n)


if __name__ == "__main__":
    print(solve(1000))  # 233168
