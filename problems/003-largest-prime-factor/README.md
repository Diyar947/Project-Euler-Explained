# Problem 3 · Largest prime factor

[Problem on projecteuler.net](https://projecteuler.net/problem=3) ·
[▶ Watch the video on YouTube](https://youtu.be/NR-IzawLYt8)

## The problem, in my own words

Every whole number above 1 is a product of primes in exactly one way. For
example, $13195 = 5 \times 7 \times 13 \times 29$, so its largest prime factor
is **29**.

What is the largest prime factor of the twelve-digit number **600851475143**?

> Try it yourself first. The answer is in a spoiler at the bottom.

## Intuition

Multiplying primes is easy. Going backwards, from a number to its primes, is
hard. That one-way street is what a lot of internet encryption (RSA) is built
on. For a twelve-digit number, though, two simple ideas are enough.

## The obvious way

Try every $d$ from 2 up to $n$ and keep the largest one that divides $n$ and is
prime. It is correct, but for our number that is about $6 \times 10^{11}$ steps.
At roughly 30 ns per step in Python, that is about **5 hours**.

## Idea 1: divisors come in pairs

If $a \times b = n$, then both $a$ and $b$ divide $n$. Picture each pair as a
rectangle with area $n$. As one side grows, the other shrinks, and they meet at
the square:

```math
a \le \sqrt{n} \quad \text{or} \quad b \le \sqrt{n}.
```

So if nothing up to $\sqrt{n}$ divides $n$, nothing divides it at all and $n$
is prime. For our number $\sqrt{n} \approx 775{,}146$: under a million checks
instead of 600 billion, about 40 ms.

## Idea 2: divide and shrink

Every factor you find makes the problem smaller. Test $d = 2, 3, 4, \dots$ and
whenever $d$ divides $n$, divide it out:

```math
600851475143 \xrightarrow{\ \div 71\ } 8462696833 \xrightarrow{\ \div 839\ } 10086647 \xrightarrow{\ \div 1471\ } 6857
```

With every division the limit $\sqrt{n}$ shrinks too. When $d \cdot d$ passes
the number that is left, nothing smaller divides it, so what is left is prime,
and it is the largest prime factor. Only **1,470** values of $d$ are tested.

Why is there no primality test? By the time $d$ reaches 6, all the 2s and 3s
are already divided out, so 6 can never divide. Every $d$ that divides is prime.

## Code

[`brute.py`](brute.py), try everything:

```python
largest = 1
for d in range(2, n + 1):
    if n % d == 0 and is_prime(d):
        largest = d
```

[`fast.py`](fast.py), divide and shrink:

```python
d = 2
while d * d <= n:
    if n % d == 0:
        n //= d
    else:
        d += 1
print(n)
```

`d * d <= n` keeps everything in whole numbers (no square roots). `d` does not
move after a division, because the same prime can appear more than once, like
the three 2s in 8.

## Complexity

| | Time | Memory |
|---|:-:|:-:|
| Try every $d$ | $O(n)$ | $O(1)$ |
| Stop at $\sqrt{n}$ | $O(\sqrt{n})$ | $O(1)$ |
| Stop at $\sqrt{n}$ + divide and shrink | $O(\sqrt{n})$ worst case | $O(1)$ |

Dividing out cannot improve the worst case: if $n$ is prime there is nothing to
divide, and the loop still needs about $\sqrt{n}$ steps. That is why both ideas
are needed.

### Can this code break encryption?

No. An RSA-2048 key is a number with 617 digits and no small factors. Even at a
trillion checks per second, about $\sqrt{n} \approx 10^{308}$ steps would take a
number of years almost 300 digits long. Shor's algorithm on a large enough
quantum computer could factor it quickly, but nobody has built one that big yet.

## Run it

From the repository root:

```bash
python problems/003-largest-prime-factor/fast.py
python problems/003-largest-prime-factor/brute.py     # runs the small example 13195
pytest problems/003-largest-prime-factor
```

## The animation

[`scene.py`](scene.py) holds the ten Manim scenes of the video, in order:

| Scene | What it shows |
|---|---|
| `HookQuantum` | Easy to multiply, hard to factor: the lock on the internet |
| `ProblemCard` | Prime factorization and the problem statement |
| `BruteForce` | Trying every $d$: correct, but 5 hours |
| `DivisorPairs` | Divisor pairs as rectangles that meet at $\sqrt{n}$ |
| `FactorTree` | Dividing out 71, 839 and 1471 as the limit shrinks |
| `DivideShrink` | 6857 is left, and it is prime |
| `CodeWalk` | The fast code, line by line |
| `Complexity` | Big O: $O(n)$, $O(\sqrt{n})$, and why the worst case stays $O(\sqrt{n})$ |
| `RSAWall` | Why this method cannot break a 617-digit RSA key |
| `Outro` | The two ideas, and a teaser for problem 4 |

```bash
# from the repository root
manim -pql problems/003-largest-prime-factor/scene.py DivisorPairs   # one scene, preview
manim -qh -a problems/003-largest-prime-factor/scene.py              # all scenes, 1080p60
```

Without any settings, each scene uses a timing estimated from its script. To get
the exact timing of the published video, turn on voice mode (it reads
[`voice_times.json`](voice_times.json); the audio itself is not included):

```bash
# PowerShell
$env:EULER_VOICE = "1"
# macOS / Linux
export EULER_VOICE=1
```

## Answer

<details>
<summary>Show the answer</summary>

**6857**

</details>
