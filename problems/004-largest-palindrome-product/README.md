# Problem 4 · Largest palindrome product

[Problem on projecteuler.net](https://projecteuler.net/problem=4) ·
[▶ Watch the video on YouTube](https://youtu.be/C-7y1tDDAH4)

## The problem, in my own words

A palindrome reads the same forwards and backwards, like **9009**. The largest
palindrome you can make by multiplying two 2-digit numbers is
$9009 = 91 \times 99$.

What is the largest palindrome you can make from the product of two **3-digit**
numbers?

> Try it yourself first. The answer is in a spoiler at the bottom.

## Intuition

There are only 900 three-digit numbers, so a computer can simply try every
pair. The interesting part is how little of that work is really needed: one
early `break` and one hidden factor of 11 cut it down by a factor of 500.

## The obvious way

Picture a 900 × 900 grid: one row for every first number, one column for every
second number. Brute force fills in all **810,000** products and keeps the
largest palindrome. For 3 digits that takes about 0.2 s. For 4 digits the grid
has 81 million cells (about 25 s), and for 5 digits about 8 billion (roughly
40 minutes, estimated).

## Idea 1: cut the grid

- $a \times b = b \times a$, so half the grid is a mirror copy. Only look at
  $b \le a$.
- Count **down** from 999. Along a row the products only get smaller, so as
  soon as one is not bigger than the best palindrome so far, the rest of that
  row is useless: `break`.

That leaves **7,020** checks instead of 810,000.

## Idea 2: the hidden 11

Write a 6-digit palindrome as $xyzzyx$:

```math
\overline{xyzzyx} = 100001\,x + 10010\,y + 1100\,z = 11\,(9091\,x + 910\,y + 100\,z)
```

So every 6-digit palindrome is a multiple of 11. The same is true for every
palindrome with an **even** number of digits. The reason: $10 = 11 - 1$, so as
far as 11 is concerned, multiplying by 10 is like multiplying by $-1$. The
digit weights alternate $+1, -1, +1, \dots$, and in an even-length palindrome
every digit meets its twin with the opposite sign, so everything cancels to 0.
With an odd number of digits the middle digit has no twin: $101$ is not a
multiple of 11.

The answer must have six digits, because $777 \times 143 = 111111$ is already a
6-digit palindrome. 11 is prime, so it cannot be split between the two factors:
one of them must be a multiple of 11. If the outer number $a$ is not, the inner
number $b$ is, and the inner loop can jump in steps of 11.

That throws away another 77% of the checks: **1,593** instead of 7,020.

## Code

The three files are exactly the code typed live in the video.

[`brute.py`](brute.py), try every pair:

```python
for a in range(100, 1000):
    for b in range(100, 1000):
        p = a * b
        if str(p) == str(p)[::-1] and p > best:
            best = p
```

[`idea1.py`](idea1.py), count down, only $b \le a$, break early:

```python
for a in range(999, 99, -1):
    for b in range(a, 99, -1):
        p = a * b
        if p <= best:
            break
        if str(p) == str(p)[::-1]:
            best = p
```

[`fast.py`](fast.py), the same, but one factor steps by 11:

```python
for a in range(999, 99, -1):
    start, step = (a, -1) if a % 11 == 0 else (a - a % 11, -11)
    for b in range(start, 99, step):
        p = a * b
        if p <= best:
            break
        if str(p) == str(p)[::-1]:
            best = p
```

`a - a % 11` is the largest multiple of 11 that is not bigger than `a`, so the
inner loop still only looks at $b \le a$. For 4 or 5 digits, change `999, 99`
to `9999, 999` or `99999, 9999` (that is what the video runs next).

## Complexity

With $n$ = the number of $d$-digit numbers (900 for $d = 3$):

| | Checks (3 digits) | Checks (4 digits) | Worst case |
|---|:-:|:-:|:-:|
| Brute force | 810,000 | 81,000,000 | $O(n^2)$ |
| Idea 1 (half grid + break) | 7,020 | 11,500 | $O(n^2)$ |
| Idea 1 + step by 11 | 1,593 | 9,474 | $O(n^2)$ |

The worst case does not change: the speed-up comes from the `break`, which
fires very early because large palindromes exist near the top of the grid.
Measured on my machine: 4 digits went from 24.88 s to 3.62 ms, and 5 digits ran
in 73.81 ms (218,930 checks).

### A pattern that breaks

For an even number of digits the answers look like a law:
9009, 99000099, 999000000999, 9999000000009999. The formula
$(10^n - 1)(10^n - 10^{n/2} + 1)$ produces exactly these for $n = 2, 4, 6, 8$.
But it only promises *a* palindrome, never the largest one. At $n = 10$ a
different pair, closer together, wins:

```math
9999986701 \times 9999996699 = 99999834000043899999
```

which is bigger than the formula's $99999000000000099999$. (Checked by
exhaustive search; matches [OEIS A308803](https://oeis.org/A308803).)

## Run it

From the repository root:

```bash
python problems/004-largest-palindrome-product/brute.py
python problems/004-largest-palindrome-product/idea1.py
python problems/004-largest-palindrome-product/fast.py
pytest problems/004-largest-palindrome-product
```

## The animation

The Manim scenes of this video: coming soon.

## Answer

<details>
<summary>Show the answer</summary>

**906609** = 913 × 993 (and 913 = 11 × 83)

</details>
