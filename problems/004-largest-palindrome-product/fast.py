# Project Euler 4: Largest palindrome product
# Idea 1 + the hidden 11: one factor steps by 11 (exactly as coded live in the video).
import time
t = time.perf_counter()

best = 0
for a in range(999, 99, -1):
    start, step = (a, -1) if a % 11 == 0 else (a - a % 11, -11)
    for b in range(start, 99, step):
        p = a * b
        if p <= best:
            break
        if str(p) == str(p)[::-1]:
            best = p
print(best, f"{(time.perf_counter() - t) * 1000:.2f} ms")
