# Project Euler 4: Largest palindrome product
# Idea 1: count down, only b <= a, and break early (exactly as coded live in the video).
import time
t = time.perf_counter()

best = 0
for a in range(999, 99, -1):
    for b in range(a, 99, -1):
        p = a * b
        if p <= best:
            break
        if str(p) == str(p)[::-1]:
            best = p
print(best, f"{(time.perf_counter() - t) * 1000:.2f} ms")
