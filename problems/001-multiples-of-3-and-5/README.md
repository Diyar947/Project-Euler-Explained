# Problem 1 · Multiples of 3 and 5

[Problem on projecteuler.net](https://projecteuler.net/problem=1) ·
[▶ Watch the video on YouTube](https://youtu.be/ZGvEXSjNtZU)

## The problem, in my own words

Take every natural number **below** 1000. Keep the ones that are divisible by 3
or by 5 (or both). What do they add up to?

For a warm-up, below 10 the numbers are 3, 5, 6 and 9, and they add up to **23**.

> Try it yourself first. The answer is in a spoiler at the bottom.

## Intuition

The obvious program walks through every number and checks it. That is fine for
1000 numbers. But the answer is really just three arithmetic series added
together, and an arithmetic series has a closed form. So we never need to look
at the numbers one by one.

## Step 1: Gauss's trick

The story goes that the young Carl Friedrich Gauss was asked to add the numbers
from 1 to 100. Write the list forward, then backward underneath:

```math
\begin{array}{ccccccc}
  1 & + & 2 & + & \cdots & + & 100 \\
100 & + & 99 & + & \cdots & + & 1 \\ \hline
101 & + & 101 & + & \cdots & + & 101
\end{array}
```

Every column adds up to 101 and there are 100 columns, but each number was used
twice, so

```math
1 + 2 + \cdots + 100 = \frac{100 \cdot 101}{2} = 5050 .
```

The same argument works for any $m$:

```math
T(m) = 1 + 2 + \cdots + m = \frac{m(m+1)}{2}.
```

## Step 2: the multiples of one number

The multiples of $k$ below $n$ are $k, 2k, 3k, \dots, mk$, where $m$ is the
largest whole number with $mk < n$:

```math
m = \left\lfloor \frac{n-1}{k} \right\rfloor .
```

Pull out the factor $k$ and what is left is a Gauss sum:

```math
S(k) = k + 2k + \cdots + mk = k\,(1 + 2 + \cdots + m) = k \cdot \frac{m(m+1)}{2}.
```

For $n = 1000$:

| $k$ | $m$ | $S(k)$ |
|:-:|:-:|:-:|
| 3 | 333 | $3 \cdot \frac{333 \cdot 334}{2} = 166{,}833$ |
| 5 | 199 | $5 \cdot \frac{199 \cdot 200}{2} = 99{,}500$ |
| 15 | 66 | $15 \cdot \frac{66 \cdot 67}{2} = 33{,}165$ |

## Step 3: inclusion-exclusion

Adding $S(3)$ and $S(5)$ counts 15, 30, 45, ... twice, because they are multiples
of both 3 and 5, that is, of $\operatorname{lcm}(3, 5) = 15$. Subtract them once:

```math
\text{answer} = S(3) + S(5) - S(15) = 166{,}833 + 99{,}500 - 33{,}165 .
```

This is the principle of inclusion and exclusion:
$|A \cup B| = |A| + |B| - |A \cap B|$, applied to sums instead of counts.

## Code

[`brute.py`](brute.py), one step per number:

```python
total = 0
for x in range(1, n):
    if x % 3 == 0 or x % 5 == 0:
        total += x
```

[`fast.py`](fast.py), constant time:

```python
def S(k, n):
    m = (n - 1) // k
    return k * m * (m + 1) // 2

answer = S(3, n) + S(5, n) - S(15, n)
```

## Complexity

| | Time | Memory |
|---|:-:|:-:|
| Brute force | $O(n)$ | $O(1)$ |
| Closed form | $O(1)$ | $O(1)$ |

(Strictly, the closed form does a fixed number of big-integer operations, so it is
$O(\log n)$ in bit operations. For any $n$ you can type, it is instant.)

### How slow is "slow"?

For $n = 1000$ both are instant. Now try $n = 10^{18}$ (one quintillion).

A plain Python loop like the one above runs at roughly **10 million iterations
per second** on a desktop PC, about 100 ns per iteration. That is the assumption
behind the numbers in the video. Then

```math
\frac{10^{18}\ \text{iterations}}{10^{7}\ \text{iterations/s}} = 10^{11}\ \text{s} \approx 3{,}000\ \text{years}.
```

The closed form answers in about a microsecond:

```bash
python fast.py 1000000000000000000
```

Measure your own machine (takes a few seconds):

```bash
python brute.py --measure
```

## Run it

From the repository root:

```bash
python problems/001-multiples-of-3-and-5/fast.py
python problems/001-multiples-of-3-and-5/brute.py
pytest problems/001-multiples-of-3-and-5
```

## The animation

[`scene.py`](scene.py) holds the eight Manim scenes of the video, in order:

| Scene | What it shows |
|---|---|
| `HookRace` | Loop vs formula race, and the loop that never finishes at $10^{18}$ |
| `ProblemCard` | The problem, and the warm-up below 10 |
| `BruteForce` | The loop, traced step by step |
| `GaussPairs` | Gauss's forward/backward pairing and the dot-staircase proof |
| `ScaleUp` | Turning the multiples of 3 and 5 into Gauss sums |
| `VennOverlap` | Inclusion-exclusion: why 15, 30, 45 are subtracted |
| `FastCode` | The one-line solution and the timing race |
| `Outro` | The lesson, and a teaser for problem 2 |

```bash
# from the repository root
manim -pql problems/001-multiples-of-3-and-5/scene.py GaussPairs   # one scene, preview
manim -qh -a problems/001-multiples-of-3-and-5/scene.py            # all scenes, 1080p60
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

**233168**

</details>
