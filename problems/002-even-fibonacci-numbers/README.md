# Problem 2 · Even Fibonacci numbers

[Problem on projecteuler.net](https://projecteuler.net/problem=2) ·
[▶ Watch the video on YouTube](https://youtu.be/b8xnjicnjy0)

## The problem, in my own words

Each new term of the Fibonacci sequence is the sum of the two before it.
Starting with 1 and 2, the terms are

```
1, 2, 3, 5, 8, 13, 21, 34, 55, 89, ...
```

Add up the **even** terms that do not exceed **four million**.

For a warm-up, up to 100 the even terms are 2, 8 and 34, and they add up to **44**.

> Try it yourself first. The answer is in a spoiler at the bottom.

## Intuition

The obvious program is already fast: the terms grow so quickly that only 32 of
them stay below four million. But two out of every three terms are odd, so the
loop builds most numbers just to throw them away. If the even terms follow a
pattern of their own, we can jump from one even term straight to the next.

## Step 1: odd, odd, even, forever

Forget the size of the numbers and keep only their parity:

| | odd | even |
|---|:-:|:-:|
| **odd** | even | odd |
| **even** | odd | even |

The sequence starts odd, even (1, 2). Then

- odd + even = **odd** (3)
- even + odd = **odd** (5)
- odd + odd = **even** (8)

and the last two terms are odd, even again, exactly where we started. So the
parity repeats with period 3. In the usual numbering $F_1 = F_2 = 1$,
the even terms are $F_3, F_6, F_9, \dots$: every third term.

## Step 2: a recurrence for the even terms only

Start from $F_n = F_{n-1} + F_{n-2}$ and keep expanding the largest term:

```math
\begin{aligned}
F_n &= F_{n-1} + F_{n-2} \\
    &= 2F_{n-2} + F_{n-3} \\
    &= 3F_{n-3} + 2F_{n-4} \\
    &= 3F_{n-3} + F_{n-4} + (F_{n-5} + F_{n-6}) \\
    &= 4F_{n-3} + F_{n-6}.
\end{aligned}
```

The last step uses $F_{n-4} + F_{n-5} = F_{n-3}$. Since the even terms are
three steps apart, writing $E_k$ for the $k$-th even term gives

```math
E_k = 4E_{k-1} + E_{k-2}, \qquad E_1 = 2,\; E_2 = 8.
```

Check: $4 \cdot 8 + 2 = 34$ and $4 \cdot 34 + 8 = 144$.

## Step 3: why four?

The ratio of consecutive Fibonacci numbers tends to the golden ratio
$\varphi = \frac{1+\sqrt5}{2} \approx 1.618$. Even terms are three steps apart,
so their ratio tends to

```math
\varphi^3 = 2 + \sqrt5 \approx 4.236 .
```

The recurrence's 4 is the whole part; the extra $E_{k-2}$ makes up the 0.236.

## Code

[`brute.py`](brute.py), every term:

```python
a, b = 1, 2
total = 0
while a <= limit:
    if a % 2 == 0:
        total += a
    a, b = b, a + b
```

[`fast.py`](fast.py), even terms only:

```python
a, b = 2, 8
total = 0
while a <= limit:
    total += a
    a, b = b, 4 * b + a
```

`a, b = b, 4 * b + a` is a simultaneous assignment: Python evaluates the whole
right side first, so the new `b` uses the old `a`. Writing it as two lines,
`a = b` then `b = 4 * b + a`, would use the new `a` and give a wrong sequence.

## Complexity

| | Time | Memory | Steps for 4,000,000 |
|---|:-:|:-:|:-:|
| Brute force | $O(\log n)$ | $O(1)$ | 32 |
| Even terms only | $O(\log n)$ | $O(1)$ | 11 |

Fibonacci numbers grow like $\varphi^k$, so the number of terms below $n$ is
about $\log_\varphi n$ ($\log_\varphi 4{,}000{,}000 \approx 31.6$). The even-only
loop does a third of the steps: a better constant, the same big O.

## Run it

From the repository root:

```bash
python problems/002-even-fibonacci-numbers/fast.py
python problems/002-even-fibonacci-numbers/brute.py
pytest problems/002-even-fibonacci-numbers
```

## The animation

[`scene.py`](scene.py) holds the ten Manim scenes of the video, in order:

| Scene | What it shows |
|---|---|
| `HookEven` | The Fibonacci strip with every third term lighting up |
| `ProblemCard` | The problem statement |
| `BruteForce` | The loop, traced term by term, and the wasted odd steps |
| `ParityCycle` | Odd/even rules and the loop of length 3 |
| `EvenRecurrence` | Deriving $F_n = 4F_{n-3} + F_{n-6}$ |
| `GoldenSpiral` | Fibonacci squares, the golden spiral, ratios tending to $\varphi$ and $\varphi^3$ |
| `FastCode` | The even-only loop and the step count, 32 vs 11 |
| `CodeWalk` | The fast code, line by line |
| `Complexity` | Big O: both $O(\log n)$ time, $O(1)$ memory, and why 11 steps still beat 32 |
| `Outro` | The lesson, and a teaser for problem 3 |

```bash
# from the repository root
manim -pql problems/002-even-fibonacci-numbers/scene.py ParityCycle   # one scene, preview
manim -qh -a problems/002-even-fibonacci-numbers/scene.py             # all scenes, 1080p60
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

**4613732**

</details>
