<p align="center">
  <img src="assets/banner.png" alt="Eppur Si Muove: Physics, Math, Code, Manim" width="100%">
</p>

<h1 align="center">Project Euler Explained</h1>

<p align="center">
  <em>Every problem solved twice: once by brute force, once by beauty, animated in Manim.</em>
</p>

<p align="center">
  <a href="https://www.youtube.com/@Physics947"><img src="https://img.shields.io/badge/YouTube-Eppur%20Si%20Muove-FF0000?logo=youtube&logoColor=white" alt="YouTube channel"></a>
  <a href="https://github.com/Diyar947/Project-Euler-Explained/actions/workflows/tests.yml"><img src="https://github.com/Diyar947/Project-Euler-Explained/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Manim-Community-2FD67B" alt="Manim Community">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-3D9BFF" alt="MIT license"></a>
</p>

---

This repository holds the code behind the **Project Euler** videos on the
[Eppur Si Muove](https://www.youtube.com/@Physics947) YouTube channel. For every
problem you get:

- a **brute-force** solution, the obvious loop,
- a **fast** solution, the idea that makes the loop unnecessary,
- **tests** that check both against each other,
- the **Manim scenes** used in the video, so you can render every animation yourself.

## Problems

| # | Problem | Key idea | Video | Code | Status |
|:-:|---|---|:-:|:-:|:-:|
| 1 | Multiples of 3 and 5 | Gauss sum + inclusion-exclusion: S(3) + S(5) − S(15) | [▶ Watch](https://youtu.be/ZGvEXSjNtZU) | [001](problems/001-multiples-of-3-and-5) | ✅ Solved |
| 2 | Even Fibonacci numbers | Every third term is even: E(k) = 4·E(k−1) + E(k−2) | [▶ Watch](https://youtu.be/b8xnjicnjy0) | [002](problems/002-even-fibonacci-numbers) | ✅ Solved |
| 3 | Largest prime factor | Stop at √n, divide out every factor you find | [▶ Watch](https://youtu.be/NR-IzawLYt8) | [003](problems/003-largest-prime-factor) | ✅ Solved |
| 4 | Largest palindrome product | Count down, break early, step by 11 (even-length palindromes are multiples of 11) | [▶ Watch](https://youtu.be/C-7y1tDDAH4) | [004](problems/004-largest-palindrome-product) | ✅ Solved |
| 5 | Smallest multiple | lcm(1, 2, …, 20) from prime powers | — | — | 🔜 Coming soon |
| 6 | Sum square difference | Closed forms for Σk and Σk² | — | — | 🔜 Coming soon |
| 7 | 10001st prime | Sieve of Eratosthenes | — | — | 🔜 Coming soon |
| 8 | Largest product in a series | Sliding window | — | — | 🔜 Coming soon |
| 9 | Special Pythagorean triplet | Euclid's formula for triples | — | — | 🔜 Coming soon |
| 10 | Summation of primes | Sieve up to two million | — | — | 🔜 Coming soon |

## How each folder is organized

```
problems/001-multiples-of-3-and-5/
├── README.md          the problem in my own words, the math, complexity, the answer
├── brute.py           the obvious loop
├── fast.py            the clever solution
├── test_solutions.py  pytest: brute and fast must agree
├── scene.py           Manim scenes of the video
└── voice_times.json   sentence timings of the published video (no audio)
```

The shared look of every video (colours, fonts, code panels, race bars, end card)
lives in [`euler_style/`](euler_style/__init__.py) at the repository root.

## How to run

You need **Python 3.10+**. For the animations you also need a **LaTeX** install
(MiKTeX on Windows, MacTeX on macOS, TeX Live on Linux); see the
[Manim installation guide](https://docs.manim.community/en/stable/installation.html).

```bash
git clone https://github.com/Diyar947/Project-Euler-Explained.git
cd Project-Euler-Explained
python -m venv .venv
# Windows:  .venv\Scripts\activate      macOS / Linux:  source .venv/bin/activate
pip install -r requirements.txt
```

Solve a problem:

```bash
python problems/001-multiples-of-3-and-5/fast.py      # 233168
python problems/001-multiples-of-3-and-5/brute.py     # same answer, the slow way
```

Run all tests:

```bash
pytest
```

Render the animations (from the repository root):

```bash
# one scene, low quality, opens when done
manim -pql problems/001-multiples-of-3-and-5/scene.py GaussPairs

# every scene of the video in 1080p60
manim -qh -a problems/001-multiples-of-3-and-5/scene.py
```

Videos land in `media/videos/`, which git ignores.

## Why only problems 1-100?

Project Euler asks people not to publish solutions to its problems, so that
everyone can enjoy solving them. The one exception is the first 100 problems,
which may be shared publicly. This repository stays inside that limit and will
never go past problem 100.

**Try it yourself first.** Every folder starts with the problem and the idea, and
the answer is hidden behind a spoiler tag. Open [projecteuler.net](https://projecteuler.net),
solve it your way, then come back and compare.

## Channel

- YouTube: [Eppur Si Muove](https://www.youtube.com/@Physics947) · `@Physics947`
- Instagram: [@physics.947](https://www.instagram.com/physics.947/)
- X: [@Physics947](https://x.com/Physics947)

If a video helped you, a star on this repo or a subscribe on the channel
helps a lot.

## License

[MIT](LICENSE) © 2026 Samed Yolcu. Problem statements belong to
[Project Euler](https://projecteuler.net) and are paraphrased here.
