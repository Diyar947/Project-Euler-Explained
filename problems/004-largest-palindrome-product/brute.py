# Project Euler 4: Largest palindrome product
# Brute force: try every pair of 3-digit numbers (exactly as coded live in the video).
import time
t = time.perf_counter()

best = 0

for a in range(100, 1000):
    for b in range(100, 1000):
        p = a * b
        if str(p) == str(p)[::-1] and p > best:
            best = p
print(best, f"{time.perf_counter() - t:.2f}s")
