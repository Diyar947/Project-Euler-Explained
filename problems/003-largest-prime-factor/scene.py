"""Project Euler #3 · Largest prime factor · the Manim scenes of the video.

Ten scenes, in video order:
  HookQuantum · ProblemCard · BruteForce · DivisorPairs · FactorTree
  DivideShrink · CodeWalk · Complexity · RSAWall · Outro
NARRATION lists are the script, sentence by sentence; animation cues are
derived from them (see euler_style.EulerScene). Audio is not included.

Render one scene (from the repository root):
  manim -pql problems/003-largest-prime-factor/scene.py DivisorPairs
Render all ten (480p preview / 1080p60):
  manim -ql -a problems/003-largest-prime-factor/scene.py
  manim -qh -a problems/003-largest-prime-factor/scene.py
Set EULER_VOICE=1 to use the exact timing of the published video
(voice_times.json).
"""
import contextlib
import io
import math
import os
import sys
from pathlib import Path

# make the shared euler_style package (repository root) importable
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from euler_style import *  # noqa: E402,F403

P = 3
N = 600_851_475_143
PRIME = GOOD            # prime factor / leaf = green
COMP = C3               # composite / data = blue


def factorize(n):
    out, d = [], 2
    while d * d <= n:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def shrink_run(n):
    """Exactly the FAST code below. Returns (answer, candidates tested, events).
    events = [(d, step at which d was tested, n after dividing)]."""
    d, events = 2, []
    while d * d <= n:
        if n % d == 0:
            n //= d
            events.append((d, d - 1, n))
        else:
            d += 1
    return n, d - 1, events


def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1 if d == 2 else 2
    return True


FACTORS = factorize(N)                       # [71, 839, 1471, 6857]
ANSWER = max(FACTORS)                        # 6857
ANS2, SHRINK_STEPS, EVENTS = shrink_run(N)   # 6857, 1470 steps
CHAIN = [N] + [e[2] for e in EVENTS]         # 600851475143 -> ... -> 6857
SQRT_N = math.isqrt(N)                       # 775,146
NAIVE_STEPS = N - 1                          # d = 2 .. n
SQRT_STEPS = SQRT_N - 1                      # d = 2 .. isqrt(n)
BIG_PRIME = next(m for m in range(N, N + 1000) if is_prime(m))   # a 12-digit prime near N

# Timings measured in CPython (Dec 2026): brute-force loop 28 ns/step
# (10**7 steps, extrapolated), stop-at-sqrt loop 40 ms, divide-and-shrink 0.07 ms.
LOOP_NS = 28
NAIVE_SEC = NAIVE_STEPS * LOOP_NS * 1e-9    # ≈ 5 h (extrapolated)
SQRT_SEC = 0.040                            # measured
SHRINK_SEC = 0.00007                        # measured

assert ANS2 == ANSWER == 6857 and math.prod(FACTORS) == N
assert [e[0] for e in EVENTS] == FACTORS[:-1] and EVENTS[0][1] == 70
HOURS = round(NAIVE_SEC / 3600)
assert SHRINK_STEPS == 1470 and HOURS == 5


class V(EulerScene):
    PROBLEM = P


# ── shared pieces ───────────────────────────────────────────────────────
def chip(label, value, color, size=26):
    l = Mono(label, size - 4, MUTED)
    v = Mono(value, size, color)
    g = VGroup(l, v).arrange(RIGHT, buff=0.18)
    box = RoundedRectangle(corner_radius=0.14, width=g.width + 0.45, height=g.height + 0.35,
                           fill_color=PANEL, fill_opacity=1, stroke_color=GRID, stroke_width=2)
    g.move_to(box)
    return VGroup(box, g)


def area_axes(n=36, length=6.2):
    ax = Axes(x_range=[0, n + 1, 6], y_range=[0, n + 1, 6], x_length=length, y_length=length,
              axis_config={"color": MUTED, "include_tip": False, "font_size": 20},
              x_axis_config={"numbers_to_include": list(range(6, n + 1, 6))},
              y_axis_config={"numbers_to_include": list(range(6, n + 1, 6))})
    curve = DashedVMobject(ax.plot(lambda a: n / a, x_range=[1, n], color=MUTED, stroke_width=2),
                           num_dashes=60)
    return ax, curve


def num_str(a):
    return str(int(round(a))) if abs(a - round(a)) < 1e-6 else f"{a:.1f}"


def pair_rect(ax, a, n, color=COMP, labels=True, size=26):
    b = n / a
    r = Polygon(ax.c2p(0, 0), ax.c2p(a, 0), ax.c2p(a, b), ax.c2p(0, b),
                stroke_color=color, stroke_width=3, fill_color=color, fill_opacity=0.25)
    if not labels:
        return VGroup(r)
    la = Mono(f"a={num_str(a)}", size, C3).next_to(r, UP, buff=0.1).align_to(r, RIGHT)
    lb = Mono(f"b={num_str(b)}", size, C5).next_to(ax.c2p(a, b), RIGHT, buff=0.12)
    if la.get_right()[0] - la.width < ax.c2p(0, 0)[0]:
        la.align_to(r, LEFT)
    return VGroup(r, la, lb)


def tree_node(value, prime, size=30):
    t = Mono(fmt(value), size, PRIME if prime else FG)
    box = RoundedRectangle(corner_radius=0.16, width=t.width + 0.45, height=t.height + 0.4,
                           fill_color=PANEL, fill_opacity=1,
                           stroke_color=PRIME if prime else COMP, stroke_width=3)
    t.move_to(box)
    return VGroup(box, t)


def edge(a, b, color=MUTED):
    return Line(a.get_bottom(), b.get_top(), stroke_color=color, stroke_width=3, buff=0.06)



# ── extra pieces for the RSA / quantum framing ──────────────────────────
def padlock(scale=1.0, color=GOLD):
    body = RoundedRectangle(corner_radius=0.18, width=1.6, height=1.25, stroke_color=color,
                            stroke_width=5, fill_color=PANEL, fill_opacity=1)
    shackle = Arc(radius=0.55, start_angle=0, angle=PI, stroke_color=color, stroke_width=8)
    shackle.next_to(body, UP, buff=0.2)
    legs = VGroup(Line(shackle.get_start(), shackle.get_start() + DOWN * 0.24, stroke_color=color, stroke_width=8),
                  Line(shackle.get_end(), shackle.get_end() + DOWN * 0.24, stroke_color=color, stroke_width=8))
    hole = VGroup(Circle(radius=0.12, stroke_width=0, fill_color=color, fill_opacity=1),
                  Rectangle(width=0.08, height=0.3, stroke_width=0, fill_color=color, fill_opacity=1).shift(DOWN * 0.15)
                  ).move_to(body).shift(DOWN * 0.05)
    return VGroup(shackle, legs, body, hole).scale(scale)


def headline(text, width=9.6, size=34, color=FG):
    """A news-style card in our own look (paraphrased, no outlet name)."""
    t = T(text, size, color, weight=BOLD)
    if t.width > width - 0.8:
        t.scale_to_fit_width(width - 0.8)
    bar = Rectangle(width=0.12, height=t.height + 0.55, stroke_width=0, fill_color=BAD, fill_opacity=1)
    box = RoundedRectangle(corner_radius=0.12, width=width, height=t.height + 0.55, stroke_color=GRID,
                           stroke_width=2, fill_color=PANEL, fill_opacity=1)
    bar.align_to(box, LEFT)
    t.move_to(box).align_to(box, LEFT).shift(RIGHT * 0.45)
    return VGroup(box, bar, t)


def post_card(handle, text, width=5.6):
    """A generic social-media post card (avatar, handle, text)."""
    av = Circle(radius=0.28, stroke_width=0, fill_color=GRID, fill_opacity=1)
    h = Mono(handle, 20, MUTED)
    top = VGroup(av, h).arrange(RIGHT, buff=0.2)
    body = Paragraph(*text.split("\n"), font=FONT, font_size=24, color=FG, line_spacing=0.7)
    g = VGroup(top, body).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
    box = RoundedRectangle(corner_radius=0.18, width=width, height=g.height + 0.5, stroke_color=GRID,
                           stroke_width=2, fill_color=PANEL, fill_opacity=1)
    g.move_to(box).align_to(box, LEFT).shift(RIGHT * 0.3)
    return VGroup(box, g)


def qubit_icon(r=0.8, color=C15):
    s = Circle(radius=r, stroke_color=color, stroke_width=3)
    eq = Ellipse(width=2 * r, height=0.55 * r, stroke_color=color, stroke_width=2).set_stroke(opacity=0.6)
    arr = Arrow(ORIGIN, (UP * 0.8 + RIGHT * 0.45) * r, buff=0, color=GOLD, stroke_width=5,
                max_tip_length_to_length_ratio=0.25)
    dot = Dot(radius=0.06, color=color)
    return VGroup(s, eq, arr, dot)


def digit_block(n_digits=617, per_line=56, size=15, seed=947):
    import random
    rnd = random.Random(seed)
    digs = str(rnd.randint(1, 9)) + "".join(str(rnd.randint(0, 9)) for _ in range(n_digits - 1))
    lines = [digs[i:i + per_line] for i in range(0, len(digs), per_line)]
    return VGroup(*[Mono(l, size, FG) for l in lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.08)


def digits_bars(width=9.0):
    scale = width / 617
    bars = VGroup()
    for i, (dig, lab, col) in enumerate([(12, "Project Euler #3: 12 digits", GOOD),
                                         (270, "2026 record: 270 digits", GOLD),
                                         (617, "RSA-2048: 617 digits", BAD)]):
        r = Rectangle(width=max(0.06, dig * scale), height=0.36, stroke_width=0, fill_color=col, fill_opacity=0.9)
        r.move_to([-5.6, -i * 0.62, 0], aligned_edge=LEFT)
        t = Mono(lab, 22, col).next_to(r, RIGHT, buff=0.2)
        if t.get_right()[0] > 6.9:
            t.next_to(r, UP, buff=0.08).align_to(r, RIGHT)
        bars.add(VGroup(r, t))
    return bars


# ════════════════════════════════════════════════════════════════════════
class HookQuantum(V):
    START, END = 0, 50
    NARRATION = [
        'Can AI and quantum computers break encryption?',
        'This week, the NSA and the biggest tech companies warned about it.',
        'Here is the math underneath.',
        'Multiplying two primes is easy.',
        'One thousand nine times two thousand three: instant.',
        'Going backwards is hard.',
        'Which two primes made two million, twenty one thousand and twenty seven?',
        'A lot of internet encryption is built on that one way street, and it is exactly '
        'Project Euler problem three.',
        'The obvious code needs five hours.',
        'Ours needs less than a millisecond.',
    ]

    def construct(self):
        import random
        rnd = random.Random(947)
        # background: a dim wall of digits drifting up (an encrypted number)
        wall = VGroup(*[Mono("".join(rnd.choice("0123456789") for _ in range(70)), 20, C3)
                        for _ in range(26)]).arrange(DOWN, buff=0.14).set_opacity(0.13)
        wall.move_to(ORIGIN)
        wall.add_updater(lambda m, dt: m.shift(UP * 0.35 * dt))
        self.add(wall)

        l1 = T("CAN AI + QUANTUM COMPUTERS", 50, FG, weight=BOLD)
        l2 = T("BREAK ENCRYPTION?", 104, BAD, weight=BOLD)
        if l2.width > 12.6:
            l2.scale_to_fit_width(12.6)
        glow = l2.copy().set_fill(opacity=0).set_stroke(BAD, width=18, opacity=0.22)
        title = VGroup(l1, VGroup(glow, l2)).arrange(DOWN, buff=0.3).shift(UP * 1.55)
        lock = padlock(1.45, "#F5BE3C").shift(DOWN * 1.8)
        self.add(title, lock)                          # frame 0: the question, big
        # glitch flicker on the red line + the lock starts to crack
        for k in range(2):
            ghost_a = l2.copy().set_color(C3).set_opacity(0.7).shift(LEFT * 0.12)
            ghost_b = l2.copy().set_color("#F5BE3C").set_opacity(0.6).shift(RIGHT * 0.12)
            self.add(ghost_a, ghost_b)
            self.wait(0.1)
            self.remove(ghost_a, ghost_b)
            self.wait(0.25 if k == 0 else 0.1)
        body = lock[2]
        c0 = body.get_top() + LEFT * 0.25
        crack = VMobject(stroke_color=BAD, stroke_width=6).set_points_as_corners(
            [c0, c0 + DOWN * 0.3 + RIGHT * 0.25, c0 + DOWN * 0.55 + LEFT * 0.05,
             c0 + DOWN * 0.85 + RIGHT * 0.35, c0 + DOWN * 1.2 + RIGHT * 0.1])
        self.play(Wiggle(lock, scale_value=1.08, rotation_angle=0.05 * TAU), Create(crack), run_time=0.8)
        self.play(Indicate(l2, color="#FF6B6B", scale_factor=1.06), run_time=0.5)

        # sentence 1: this week's news, as breaking cards in our own design
        self.cue(1)
        self.play(title.animate.scale(0.5).to_edge(UP, buff=0.35),
                  FadeOut(VGroup(lock, crack), scale=0.6), run_time=0.5)

        def news(tag, tag_col, text, src):
            pill = Text(tag, font=FONT, font_size=22, color=BG, weight=BOLD)
            pbox = RoundedRectangle(corner_radius=0.1, width=pill.width + 0.4, height=pill.height + 0.24,
                                    stroke_width=0, fill_color=tag_col, fill_opacity=1)
            pill = VGroup(pbox, pill.move_to(pbox))
            body_t = T(text, 40, FG, weight=BOLD)
            if body_t.width > 11.0:
                body_t.scale_to_fit_width(11.0)
            src_t = T(src, 20, MUTED)
            inner = VGroup(pill, body_t, src_t).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
            box = RoundedRectangle(corner_radius=0.16, width=12.2, height=inner.height + 0.6, stroke_color=tag_col,
                                   stroke_width=3, fill_color=PANEL, fill_opacity=0.96)
            inner.move_to(box).align_to(box, LEFT).shift(RIGHT * 0.45)
            return VGroup(box, inner)

        n1 = news("BREAKING", BAD, "NSA: AI + quantum = “significant threat” to encryption",
                  "via AP · Dec 3, 2026")
        n2 = news("THIS WEEK", "#F5BE3C", "Apple, Google, Microsoft + more back post-quantum encryption",
                  "joint statement · Dec 2, 2026")
        VGroup(n1, n2).arrange(DOWN, buff=0.35).shift(DOWN * 0.35)
        n1.shift(LEFT * 15)
        n2.shift(RIGHT * 15)
        self.add(n1, n2)
        self.play(n1.animate.shift(RIGHT * 15), run_time=0.45, rate_func=rate_functions.ease_out_back)
        self.play(Flash(n1[1][0].get_center(), color=BAD, flash_radius=0.5), run_time=0.35)
        self.play(n2.animate.shift(LEFT * 15), run_time=0.45, rate_func=rate_functions.ease_out_back)
        # red ticker along the bottom
        tick_txt = "   ENCRYPTION · QUANTUM · NSA · RSA · AI · POST-QUANTUM ·" * 3
        tick = Text(tick_txt, font=FONT, font_size=24, color=BG, weight=BOLD)
        band = Rectangle(width=16, height=tick.height + 0.3, stroke_width=0, fill_color=BAD, fill_opacity=1)
        band.to_edge(DOWN, buff=0)
        tick.move_to(band).align_to(band, LEFT)
        tick.add_updater(lambda m, dt: m.shift(LEFT * 1.6 * dt))
        self.play(FadeIn(band, shift=UP * 0.3), FadeIn(tick, shift=UP * 0.3), run_time=0.35)
        para = VGroup(n1, n2, band, tick, title)

        self.cue(2)
        tick.clear_updaters()
        wall.clear_updaters()
        self.play(FadeOut(para, shift=UP * 0.4), FadeOut(wall), run_time=0.5)
        a, b = 1009, 2003
        fwd = VGroup(Mono(fmt(a), 60, C3), Mono("×", 54, MUTED), Mono(fmt(b), 60, C3),
                     Mono("=", 54, MUTED), Mono(fmt(a * b), 60, GOLD, weight=BOLD)).arrange(RIGHT, buff=0.3)
        fwd.move_to(UP * 1.5)
        math_t = T("the math behind all of them", 30, MUTED).next_to(fwd, UP, buff=0.5)
        self.play(FadeIn(math_t), run_time=0.4)

        self.cue(3)
        self.play(FadeIn(fwd[:3], shift=UP * 0.2), run_time=0.5)
        self.cue(4)
        self.play(FadeIn(fwd[3:], shift=LEFT * 0.3), run_time=0.35)
        easy = T("instant", 32, GOOD, weight=BOLD).next_to(fwd[4], UP, buff=0.35)
        self.play(FadeOut(math_t), FadeIn(easy), run_time=0.3)

        self.cue(5)
        back = VGroup(Mono(fmt(a * b), 60, GOLD, weight=BOLD), Mono("=", 54, MUTED), Mono("?", 60, BAD),
                      Mono("×", 54, MUTED), Mono("?", 60, BAD)).arrange(RIGHT, buff=0.3)
        back.shift(fwd[4].get_center() - back[0].get_center() + DOWN * 2.1)
        if back.get_right()[0] > 6.8:
            back.shift(LEFT * (back.get_right()[0] - 6.8))
        arr = Arrow(fwd[4].get_bottom(), back[0].get_top(), buff=0.15, color=BAD, stroke_width=5)
        self.play(GrowArrow(arr), FadeIn(back[0]), run_time=0.5)
        self.cue(6)
        self.play(FadeIn(back[1:], shift=LEFT * 0.2), run_time=0.4)
        hard = T("hard", 32, BAD, weight=BOLD).next_to(back, DOWN, buff=0.35)
        self.play(FadeIn(hard), run_time=0.3)

        self.cue(7)
        self.play(FadeOut(VGroup(fwd, easy, arr, back, hard)), run_time=0.4)
        lock = padlock(1.3).shift(UP * 0.5)
        rsa = T("internet encryption", 36, GOLD, weight=BOLD).next_to(lock, DOWN, buff=0.35)
        self.play(FadeIn(lock, scale=0.8), FadeIn(rsa), run_time=0.5)
        self.wait(1.2)
        self.play(FadeOut(VGroup(lock, rsa)), run_time=0.4)
        lab = VGroup(T("PROJECT EULER", 26, MUTED, weight=BOLD), Mono("Problem 3", 44, GOLD, weight=BOLD)).arrange(DOWN, buff=0.1)
        num = Mono(fmt(N), 64, GOLD, weight=BOLD)
        q = T("largest prime factor = ?", 34, FG)
        top = VGroup(lab, num, q).arrange(DOWN, buff=0.3).shift(UP * 1.2)
        self.play(FadeIn(lab), FadeIn(num, scale=1.1), FadeIn(q), run_time=0.7)

        self.cue(8)
        slow = VGroup(T("obvious code", 28, MUTED), Mono("5 hours", 50, BAD, weight=BOLD)).arrange(DOWN, buff=0.2)
        fast = VGroup(T("ours", 28, MUTED), Mono("< 1 ms", 50, GOOD, weight=BOLD)).arrange(DOWN, buff=0.2)
        VGroup(slow, fast).arrange(RIGHT, buff=3.0).move_to(DOWN * 1.6)
        self.play(FadeIn(slow, shift=UP * 0.2), run_time=0.5)
        self.cue(9)
        self.play(FadeIn(fast, scale=1.3), run_time=0.5)
        self.play(Flash(fast[1], color=GOOD, flash_radius=1.1), run_time=0.7)
        self.finish()


class ProblemCard(V):
    START, END = 50, 99
    NARRATION = [
        'Project Euler, problem three.',
        'Every whole number is a product of primes in exactly one way.',
        'Thirteen thousand one hundred ninety five is five times seven times thirteen times '
        'twenty nine, so its largest prime factor is twenty nine.',
        'Finding these primes is called prime factorization, the hard direction from the start.',
        'Find the largest prime factor of this twelve digit number.',
        'Before we start, make a guess.',
        'How many divisions does the fastest version need?',
        'A thousand?',
        'A million?',
        'A billion?',
        'Hold on to that number.',
    ]

    def construct(self):
        self.remove(self.badge)
        play_intro(self, P, "Largest prime factor", hold=0.2)
        self.add_foreground_mobject(self.badge)
        card = problem_card(P, "Largest prime factor", [
            "The prime factors of 13195 are 5, 7, 13 and 29.",
            "What is the largest prime factor of the number 600851475143?",
        ])
        banner = VGroup(T("PROJECT EULER", 30, MUTED, weight=BOLD), Mono("Problem 3", 60, GOLD, weight=BOLD)
                        ).arrange(DOWN, buff=0.12).to_edge(UP, buff=0.45)
        card.scale(0.8).next_to(banner, DOWN, buff=0.3)
        self.play(FadeIn(banner, shift=DOWN * 0.2), FadeIn(card, shift=DOWN * 0.3), run_time=0.5)

        self.cue(1)
        gen = M(r"n = p_1 \times p_2 \times \cdots \times p_k", size=54).shift(DOWN * 1.5)
        note = T("one way only (up to order)", 26, MUTED).next_to(gen, DOWN, buff=0.35)
        self.play(Write(gen), run_time=1.2)
        self.play(FadeIn(note), run_time=0.4)

        self.cue(2)
        ex_f = factorize(13195)
        tex = ["13195", "="]
        for i, f in enumerate(ex_f):
            tex += ([r"\times"] if i else []) + [str(f)]
        ex = M(*tex, size=60).shift(DOWN * 1.9)
        for part in ex[2::2]:
            part.set_color(PRIME)
        self.play(FadeOut(VGroup(gen, note)), run_time=0.3)
        self.play(Write(ex[:2]), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in ex[2:]], lag_ratio=0.3), run_time=1.3)
        big = ex[-1]
        ring = SurroundingRectangle(big, buff=0.12, corner_radius=0.1, stroke_color=GOLD, stroke_width=4)
        tag = T("largest", 28, GOLD, weight=BOLD).next_to(ring, DOWN, buff=0.2)
        self.play(big.animate.set_color(GOLD), Create(ring), FadeIn(tag), run_time=0.7)

        self.cue(3)
        pf = T("prime factorization", 34, C15, weight=BOLD).next_to(ex, UP, buff=0.45)
        rsa = T("(the hard direction)", 26, MUTED).next_to(pf, RIGHT, buff=0.3)
        grp = VGroup(pf, rsa)
        grp.shift(RIGHT * (0 - grp.get_center()[0]))
        self.play(FadeIn(pf), run_time=0.5)
        self.play(FadeIn(rsa), run_time=0.4)

        self.cue(4)
        self.play(FadeOut(VGroup(ex, ring, tag, grp)), run_time=0.4)
        num = Mono(fmt(N), 60, GOLD, weight=BOLD).shift(DOWN * 1.2)
        ask = M(r"= \; ? \times ? \times \cdots \times \boxed{?}", size=54).next_to(num, DOWN, buff=0.45)
        self.play(FadeIn(num, scale=1.2), run_time=0.6)
        self.play(Write(ask), run_time=1.0)

        # the guess (open loop, answered in DivideShrink)
        self.cue(5)
        self.play(FadeOut(VGroup(card, banner, num, ask)), run_time=0.5)
        g = T("Make a guess", 46, GOLD, weight=BOLD).to_edge(UP, buff=1.0)
        self.play(FadeIn(g, shift=DOWN * 0.2), run_time=0.5)
        self.cue(6)
        q = T("How many divisions does the fastest version need?", 32, FG).next_to(g, DOWN, buff=0.45)
        self.play(FadeIn(q), run_time=0.5)
        opts = VGroup()
        for lab in ["1,000", "1,000,000", "1,000,000,000"]:
            box = RoundedRectangle(corner_radius=0.16, width=3.6, height=1.3, stroke_color=GRID,
                                   stroke_width=3, fill_color=PANEL, fill_opacity=1)
            opts.add(VGroup(box, Mono(lab, 34, FG).move_to(box)))
        opts.arrange(RIGHT, buff=0.4).shift(DOWN * 0.6)
        for k in range(3):
            self.cue(7 + k)
            self.play(FadeIn(opts[k], shift=UP * 0.3), opts[k][0].animate.set_stroke(C3), run_time=0.35)
        self.cue(10)
        hold = T("hold on to your answer", 28, MUTED).next_to(opts, DOWN, buff=0.6)
        self.play(FadeIn(hold), *[o[0].animate.set_stroke(GRID) for o in opts], run_time=0.5)
        self.finish()


BRUTE = '''
n = 600851475143
largest = 1
for d in range(2, n + 1):
    if n % d == 0 and is_prime(d):
        largest = d
print(largest)
'''


class BruteForce(V):
    START, END = 99, 135
    NARRATION = [
        'The obvious way: try every d from two up to n, and keep the largest prime divisor.',
        'It is correct, but that is six hundred billion steps.',
        'At about thirty nanoseconds per step in Python, that is five hours.',
        'And the answer is hiding in the first few thousand.',
        'We need to know when to stop.',
    ]

    def construct(self):
        panel = CodePanel(BRUTE, font_size=24).to_edge(LEFT, buff=0.5).shift(UP * 0.4)
        title = T("Try every d", 34, FG, weight=BOLD).next_to(panel, UP, buff=0.35).align_to(panel, LEFT)
        self.play(FadeIn(title), run_time=0.4)
        panel.type_in(self, max_time=max(1.0, self.until(1) - 1.6))
        panel.highlight(self, 3, run_time=0.3)
        panel.highlight(self, 4, 5, color=GOOD, run_time=0.3)

        self.cue(1)
        ok = T("✓ correct", 30, GOOD, weight=BOLD).next_to(panel, DOWN, buff=0.4).align_to(panel, LEFT)
        self.play(FadeIn(ok, shift=UP * 0.2), run_time=0.4)
        panel.highlight(self, 3, color=BAD, run_time=0.3)
        d = ValueTracker(2)
        box = output_box("loop", width=4.4, height=2.4).to_edge(RIGHT, buff=0.5).align_to(panel, UP)

        def state():
            dv = int(d.get_value())
            rows = VGroup(
                VGroup(Mono("d     =", 22, MUTED), Mono(fmt(dv), 26, FG)).arrange(RIGHT, buff=0.2),
                VGroup(Mono("steps =", 22, MUTED), Mono(fmt(dv - 1), 26, BAD)).arrange(RIGHT, buff=0.2),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
            return rows.move_to(box[0]).shift(DOWN * 0.15)

        st = always_redraw(state)
        self.play(FadeIn(box), FadeIn(st), run_time=0.5)
        tot = VGroup(T("total steps", 24, MUTED), Mono(fmt(NAIVE_STEPS), 32, BAD)).arrange(DOWN, buff=0.15)
        tot.next_to(box, DOWN, buff=0.4)
        self.play(d.animate.set_value(3_000_000), FadeIn(tot), run_time=max(0.8, self.until(2) - 0.2),
                  rate_func=rush_into)

        self.cue(2)
        per = VGroup(T("one step", 24, MUTED), Mono(f"≈ {LOOP_NS} ns", 32, FG)).arrange(DOWN, buff=0.15)
        per.next_to(tot, DOWN, buff=0.35)
        self.play(FadeIn(per, shift=UP * 0.2), run_time=0.5)
        hrs = VGroup(T("total", 24, MUTED), T(f"≈ {HOURS} hours", 40, BAD, weight=BOLD)).arrange(RIGHT, buff=0.25)
        hrs.next_to(ok, DOWN, buff=0.35).align_to(panel, LEFT)
        self.play(FadeIn(hrs, scale=1.2), run_time=0.6)

        self.cue(3)
        self.remove(st)
        clear = VGroup(panel, title, ok, box, tot, per, hrs)
        if panel.hl is not None:
            clear.add(panel.hl)
        self.play(FadeOut(clear), run_time=0.5)
        bar = RoundedRectangle(corner_radius=0.1, width=12, height=0.6, fill_color=PANEL, fill_opacity=1,
                               stroke_color=GRID, stroke_width=2).shift(DOWN * 0.2)
        head = T("the loop: d = 2 … n", 30, FG).next_to(bar, UP, buff=0.5).align_to(bar, LEFT)
        l2 = Mono("2", 22, MUTED).next_to(bar, DOWN, buff=0.15).align_to(bar, LEFT)
        ln = Mono(fmt(N), 22, MUTED).next_to(bar, DOWN, buff=0.15).align_to(bar, RIGHT)
        self.play(FadeIn(bar), FadeIn(head), FadeIn(l2), FadeIn(ln), run_time=0.5)
        x_ans = bar.get_left()[0] + 12 * ANSWER / N
        mark = Line([x_ans, bar.get_top()[1] + 0.05, 0], [x_ans, bar.get_bottom()[1] - 0.05, 0],
                    stroke_color=GOOD, stroke_width=6)
        ans_t = T("answer found here", 26, GOOD, weight=BOLD).next_to(bar, DOWN, buff=0.7).align_to(bar, LEFT)
        arr = Arrow(ans_t.get_top() + RIGHT * 0.1, [x_ans, bar.get_bottom()[1] - 0.05, 0], buff=0.05,
                    color=GOOD, stroke_width=3, max_tip_length_to_length_ratio=0.25)
        self.play(Create(mark), FadeIn(ans_t), GrowArrow(arr), run_time=0.7)
        waste = Rectangle(width=12 - 0.08, height=0.6, fill_color=BAD, fill_opacity=0.75, stroke_width=0)
        waste.move_to(bar).align_to(bar, RIGHT)
        wt = T("everything after it: wasted", 28, BAD, weight=BOLD).next_to(bar, UP, buff=0.5).align_to(bar, RIGHT)
        self.play(GrowFromEdge(waste, LEFT), FadeIn(wt), run_time=1.4)

        self.cue(4)
        q = T("When can we stop?", 52, GOLD, weight=BOLD).to_edge(DOWN, buff=0.9)
        self.play(FadeIn(q, shift=UP * 0.2), run_time=0.6)
        self.finish()


class DivisorPairs(V):
    START, END = 135, 212
    NARRATION = [
        'Here is the first idea.',
        'Divisors come in pairs.',
        'If a times b equals n, both a and b divide n.',
        'Draw each pair as a rectangle with area n.',
        'For thirty six: one by thirty six, two by eighteen, three by twelve, four by nine, '
        'six by six.',
        'As one side grows, the other shrinks, and they meet at the square, where both sides '
        'are the square root of n.',
        'So every pair has a side no bigger than the square root.',
        'If nothing up to the square root divides n, nothing divides it at all.',
        'For our number, the square root is about seven hundred seventy five thousand.',
        'That cuts six hundred billion checks down to under a million: from five hours to '
        'forty milliseconds.',
    ]

    def construct(self):
        n = 36
        title = T("Idea 1: divisors come in pairs", 44, GOOD, weight=BOLD)
        self.play(FadeIn(title, shift=UP * 0.2), run_time=0.6)
        self.cue(1)
        self.play(title.animate.scale(0.6).to_edge(UP, buff=0.4), run_time=0.5)
        head = M("a", r"\times", "b", "=", "n", size=64)
        head[0].set_color(C3)
        head[2].set_color(C5)
        self.play(Write(head), run_time=0.8)
        self.cue(2)
        both = T("a and b both divide n", 30, MUTED).next_to(head, DOWN, buff=0.4)
        self.play(FadeIn(both), run_time=0.5)

        self.cue(3)
        ax, curve = area_axes(n, 6.2)
        ax.move_to([-2.9, -0.45, 0])
        self.play(FadeOut(both), FadeOut(title), head.animate.scale(0.7).move_to([3.6, 3.0, 0]), run_time=0.6)
        self.play(Create(ax), run_time=0.8)
        a = ValueTracker(4)
        rect = always_redraw(lambda: pair_rect(ax, a.get_value(), n))
        area = T("area = n", 26, FG).move_to(ax.c2p(14, 5))
        self.play(FadeIn(rect), FadeIn(area), run_time=0.6)

        self.cue(4)
        h36 = M("a", r"\times", "b", "=", "36", size=45).move_to(head)
        h36[0].set_color(C3)
        h36[2].set_color(C5)
        self.play(Transform(head, h36), Create(curve), FadeOut(area), run_time=0.8)
        pairs = VGroup()
        divs = [k for k in range(1, n + 1) if n % k == 0]
        for k in divs:
            row = VGroup(Mono(str(k), 30, C3), Mono("×", 30, MUTED), Mono(str(n // k), 30, C5)).arrange(RIGHT, buff=0.2)
            pairs.add(row)
        pairs.arrange(DOWN, buff=0.2)
        for r in pairs:
            r.shift(RIGHT * (r[1].get_x() - pairs[0][1].get_x()) * -1)
        pairs.move_to([3.6, -0.45, 0])
        small = [k for k in divs if k * k <= n]       # 1, 2, 3, 4, 6
        step = max(0.35, (self.until(5) - 0.3) / len(small))
        for k in small:
            self.play(a.animate.set_value(k), FadeIn(pairs[divs.index(k)], shift=LEFT * 0.2),
                      run_time=step)

        self.cue(5)
        self.play(a.animate.set_value(1), run_time=1.4, rate_func=smooth)
        self.play(a.animate.set_value(6), run_time=1.8, rate_func=smooth)
        root = math.isqrt(n)
        sq = Square(side_length=ax.c2p(root, 0)[0] - ax.c2p(0, 0)[0], stroke_color=GOLD, stroke_width=5,
                    fill_color=GOLD, fill_opacity=0.3).move_to(ax.c2p(root / 2, root / 2))
        diag = DashedLine(ax.c2p(0, 0), ax.c2p(36, 36), color=GOLD, stroke_width=2)
        sqrt_t = M(r"\sqrt{36} = 6", size=38, color=GOLD).move_to(ax.c2p(27, 13))
        self.play(FadeIn(sq), Create(diag), Write(sqrt_t), run_time=1.0)
        row6 = pairs[divs.index(root)]
        self.play(row6.animate.set_color(GOLD), run_time=0.4)

        self.cue(6)
        big = [k for k in divs if k * k > n]          # 9, 12, 18, 36 = the same pairs, swapped
        for k in big:
            pairs[divs.index(k)].set_opacity(0.35)
        self.play(FadeOut(sq), LaggedStart(*[FadeIn(pairs[divs.index(k)]) for k in big], lag_ratio=0.2),
                  run_time=0.8)
        cut = DashedLine(row6.get_left() + LEFT * 0.5 + DOWN * 0.24, row6.get_right() + RIGHT * 0.5 + DOWN * 0.24,
                         color=GOLD, stroke_width=3)
        br = Brace(VGroup(*pairs[:divs.index(root) + 1]), LEFT, color=GOOD, buff=0.15)
        br_t = M(r"a \le \sqrt{n}", size=32, color=GOOD).next_to(br, LEFT, buff=0.1)
        self.play(Create(cut), GrowFromCenter(br), Write(br_t), run_time=0.9)

        self.cue(7)
        rule = VGroup(M(r"\text{nothing} \le \sqrt{n} \text{ divides}", size=34),
                      M(r"\Rightarrow n \text{ is prime}", size=34, color=GOOD)).arrange(DOWN, buff=0.15)
        rule.to_corner(DR, buff=0.3)
        bg = BackgroundRectangle(rule, color=BG, fill_opacity=0.9, buff=0.12)
        self.play(FadeIn(bg), Write(rule), run_time=1.2)

        self.cue(8)
        rect.clear_updaters()
        self.play(FadeOut(VGroup(*[m for m in self.mobjects if m is not self.badge and isinstance(m, VMobject)])), run_time=0.6)
        s1 = M(r"\sqrt{600{,}851{,}475{,}143} \approx", size=56)
        s2 = Mono(fmt(SQRT_N), 60, GOOD, weight=BOLD)
        sline = VGroup(s1, s2).arrange(RIGHT, buff=0.3).shift(UP * 1.4)
        self.play(Write(s1), run_time=1.0)
        self.play(FadeIn(s2, scale=1.3), run_time=0.6)

        self.cue(9)
        rows = [("up to n", NAIVE_STEPS, f"≈ {HOURS} hours", BAD), ("up to √n", SQRT_STEPS, f"≈ {int(SQRT_SEC * 1e3)} ms", GOOD)]
        tab = VGroup()
        for lab, steps, tm, col in rows:
            r = VGroup(T(lab, 28, MUTED), Mono(f"{fmt(steps)} checks", 32, col), Mono(tm, 34, col, weight=BOLD))
            tab.add(r)
        for i, r in enumerate(tab):
            for k, x in enumerate([-4.6, -0.4, 4.2]):
                r[k].move_to([x, -0.3 - i * 1.0, 0])
        self.play(FadeIn(tab[0]), run_time=0.5)
        self.play(FadeIn(tab[1]), run_time=0.5)
        self.play(Indicate(tab[1][2], color=GOOD, scale_factor=1.2), run_time=0.8)
        self.finish()


class FactorTree(V):
    START, END = 212, 266
    NARRATION = [
        'The second idea: every factor you find makes the problem smaller.',
        'Test d equals two, three, four, and so on.',
        'At seventy one, it divides.',
        'So divide it out.',
        'Now we only need the prime factors of this smaller number, and its square root is '
        'only about ninety two thousand.',
        'At eight hundred thirty nine, it divides again.',
        'The number drops to about ten million, and the limit to about three thousand.',
        'At one thousand four hundred seventy one, once more.',
    ]

    def construct(self):
        title = T("Idea 2: divide it out", 44, GOLD, weight=BOLD)
        demo = M(r"n \;\longrightarrow\; n \div p", size=56).next_to(title, DOWN, buff=0.6)
        self.play(FadeIn(title, shift=UP * 0.2), run_time=0.6)
        self.play(Write(demo), run_time=1.0)

        self.cue(1)
        self.play(FadeOut(VGroup(title, demo)), run_time=0.4)
        pos = [(-2.6, 2.55), (-4.4, 1.15), (-0.9, 1.15), (-2.6, -0.25), (0.9, -0.25), (-0.8, -1.65), (2.7, -1.65)]
        vals = [CHAIN[0], FACTORS[0], CHAIN[1], FACTORS[1], CHAIN[2], FACTORS[2], CHAIN[3]]
        primes = [False, True, False, True, False, True, True]
        nodes = [tree_node(v, p).move_to([x, y, 0]) for v, p, (x, y) in zip(vals, primes, pos)]
        nodes[-1][0].set_stroke(COMP)          # 6857: shown as "unknown" until DivideShrink
        nodes[-1][1].set_color(FG)
        lims = VGroup(*[Mono(f"√ ≈ {fmt(math.isqrt(v))}", 24, GOLD).move_to([5.3, y, 0])
                        for v, y in zip(CHAIN, [2.55, 1.15, -0.25, -1.65])])
        d = ValueTracker(2)
        dchip = always_redraw(lambda: chip("d =", fmt(int(d.get_value())), GOOD).to_corner(DL, buff=0.45))
        self.play(FadeIn(nodes[0], scale=1.1), FadeIn(lims[0]), FadeIn(dchip), run_time=0.6)
        self.play(d.animate.set_value(70), run_time=max(0.5, self.until(2) - 0.2), rate_func=linear)

        def leaf(i, dv):
            parent = nodes[0] if i == 1 else nodes[i - 1]
            self.play(d.animate.set_value(dv), run_time=0.3)
            e1 = edge(parent, nodes[i])
            self.play(Create(e1), FadeIn(nodes[i], scale=1.3), run_time=0.5)
            self.play(Flash(nodes[i], color=PRIME, flash_radius=0.7), run_time=0.5)

        def rest(i, k):
            parent = nodes[0] if i == 1 else nodes[i - 1]
            e2 = edge(parent, nodes[i + 1])
            self.play(Create(e2), FadeIn(nodes[i + 1], shift=DOWN * 0.2), run_time=0.6)
            self.play(parent.animate.set_opacity(0.3), lims[k - 1].animate.set_opacity(0.3), FadeIn(lims[k]),
                      run_time=0.5)

        self.cue(2)
        leaf(1, 71)
        self.cue(3)
        rest(1, 1)
        self.cue(4)
        self.play(Indicate(lims[1], color=GOLD, scale_factor=1.2), Indicate(nodes[2], color=COMP, scale_factor=1.08),
                  run_time=0.9)
        self.cue(5)
        self.play(d.animate.set_value(838), run_time=1.0, rate_func=linear)
        leaf(3, 839)
        self.cue(6)
        rest(3, 2)
        self.cue(7)
        self.play(d.animate.set_value(1470), run_time=0.8, rate_func=linear)
        leaf(5, 1471)
        rest(5, 3)
        self.finish()


class DivideShrink(V):
    START, END = 266, 304
    NARRATION = [
        'What is left is six thousand eight hundred fifty seven, and d is already past its '
        'square root.',
        'So nothing smaller divides it.',
        'It is prime, and it is our answer.',
        'Remember your guess?',
        'The fast version needs one thousand four hundred seventy divisions.',
        'At the end, we will see why this code still cannot break encryption.',
    ]

    def construct(self):
        n_ = Mono(fmt(ANSWER), 72, COMP, weight=BOLD).shift(UP * 1.9)
        sq = VGroup(M(r"\sqrt{6857} \approx 82.8", size=44, color=GOLD),
                    T("but d is already", 28, MUTED), Mono(fmt(EVENTS[-1][0]), 40, GOOD, weight=BOLD)
                    ).arrange(RIGHT, buff=0.35).next_to(n_, DOWN, buff=0.5)
        self.play(FadeIn(n_, scale=1.1), run_time=0.5)
        self.play(FadeIn(sq), run_time=0.6)

        self.cue(1)
        stop = T("d > √n  →  nothing smaller divides it", 32, BAD, weight=BOLD).next_to(sq, DOWN, buff=0.5)
        self.play(FadeIn(stop, shift=UP * 0.2), run_time=0.5)

        self.cue(2)
        prime = T("prime ✓  the answer", 36, GOLD, weight=BOLD).next_to(n_, RIGHT, buff=0.5)
        self.play(n_.animate.set_color(GOLD), FadeIn(prime, scale=1.2), run_time=0.7)
        self.play(Flash(n_, color=GOLD, flash_radius=1.6), run_time=0.7)

        self.cue(3)
        self.play(FadeOut(VGroup(sq, stop, prime)), n_.animate.scale(0.6).to_edge(UP, buff=0.6), run_time=0.5)
        g = T("Your guess?", 40, FG, weight=BOLD).next_to(n_, DOWN, buff=0.4)
        opts = VGroup()
        for lab in ["1,000", "1,000,000", "1,000,000,000"]:
            box = RoundedRectangle(corner_radius=0.16, width=3.6, height=1.3, stroke_color=GRID,
                                   stroke_width=3, fill_color=PANEL, fill_opacity=1)
            opts.add(VGroup(box, Mono(lab, 34, FG).move_to(box)))
        opts.arrange(RIGHT, buff=0.4).shift(DOWN * 0.4)
        self.play(FadeIn(g), FadeIn(opts), run_time=0.6)

        self.cue(4)
        real = Mono(f"{fmt(SHRINK_STEPS)} divisions", 54, GOOD, weight=BOLD).next_to(opts, DOWN, buff=0.6)
        self.play(opts[0][0].animate.set_stroke(GOOD, width=5), opts[1].animate.set_opacity(0.3),
                  opts[2].animate.set_opacity(0.3), FadeIn(real, scale=1.3), run_time=0.8)
        vs = T(f"instead of {fmt(NAIVE_STEPS)}", 28, MUTED).next_to(real, DOWN, buff=0.25)
        self.play(FadeIn(vs), run_time=0.4)

        self.cue(5)
        self.play(FadeOut(VGroup(n_, g, opts, real, vs)), run_time=0.5)
        lock = padlock(1.1).move_to(UP * 0.5)
        l1 = T("can this code break encryption?", 30, FG).next_to(lock, DOWN, buff=0.4)
        end = T("at the end of this video", 26, MUTED).to_edge(DOWN, buff=0.8)
        self.play(FadeIn(lock, scale=0.8), FadeIn(l1), run_time=0.6)
        self.play(FadeIn(end), run_time=0.4)
        self.finish()


FAST = '''
n = 600851475143
d = 2
while d * d <= n:
    if n % d == 0:
        n //= d
    else:
        d += 1
print(n)
'''

_buf = io.StringIO()
with contextlib.redirect_stdout(_buf):
    exec(FAST, {})
FAST_OUT = int(_buf.getvalue())
assert FAST_OUT == ANSWER


class CodeWalk(V):
    START, END = 304, 384
    NARRATION = [
        'Here is the whole program.',
        'Eight lines.',
        'n is our number, and d starts at two.',
        'The loop runs while d times d is at most n.',
        'Using d times d instead of a square root keeps everything in whole numbers, and '
        'since n shrinks, the limit shrinks with it.',
        'If d divides n, we divide it out with a double slash, which is integer division.',
        'Notice that d does not move after a division, because the same prime can appear more'
        ' than once, like the three twos in eight.',
        'Only when d stops dividing do we try the next one.',
        'And we never test whether d is prime.',
        'By the time d reaches six, the twos and threes are already gone, so six can never '
        'divide.',
        'When the loop ends, n itself is the answer: six thousand eight hundred fifty seven.',
    ]

    def construct(self):
        panel = CodePanel(FAST, font_size=24).move_to(UP * 0.55)
        title = T("The whole program", 32, GOOD, weight=BOLD).next_to(panel, UP, buff=0.2)
        self.play(FadeIn(title), run_time=0.4)
        panel.type_in(self, max_time=max(1.0, self.until(1) - 0.6))
        note_pos = DOWN * 2.55

        def show(new, old=None, rt=0.45):
            new.move_to(note_pos)
            if old is None:
                self.play(FadeIn(new, shift=UP * 0.2), run_time=rt)
            else:
                self.play(FadeOut(old, shift=UP * 0.2), FadeIn(new, shift=UP * 0.2), run_time=rt)
            return new

        self.cue(1)
        cur = show(T("8 lines", 34, GOLD, weight=BOLD))
        self.cue(2)
        panel.highlight(self, 1, 2, color=C3)
        cur = show(VGroup(chip("n", fmt(N), COMP), chip("d", "2", GOLD)).arrange(RIGHT, buff=0.5), cur)
        self.cue(3)
        panel.highlight(self, 3, color=GOLD)
        cmp_ = VGroup(VGroup(Mono("d * d <= n", 30, GOOD), T("✓", 30, GOOD)).arrange(RIGHT, buff=0.3),
                      VGroup(Mono("d <= math.sqrt(n)", 30, MUTED), T("✗", 30, BAD)).arrange(RIGHT, buff=0.3)
                      ).arrange(RIGHT, buff=1.0)
        cur = show(cmp_, cur)
        self.cue(4)
        why = VGroup(T("whole numbers only: no rounding", 28, GOOD),
                     T("n shrinks  →  the limit shrinks with it", 28, GOLD)).arrange(DOWN, buff=0.22)
        cur = show(why, cur)
        self.cue(5)
        panel.highlight(self, 4, 5, color=PRIME)
        div = VGroup(Mono("600851475143 // 71", 30, FG), Mono("=", 30, MUTED), Mono(fmt(CHAIN[1]), 30, PRIME)
                     ).arrange(RIGHT, buff=0.3)
        sub = T("// = integer division", 24, MUTED)
        cur = show(VGroup(div, sub).arrange(DOWN, buff=0.22), cur)
        self.cue(6)
        stay = T("d stays the same after a division", 28, GOLD, weight=BOLD)
        eight = VGroup(Mono("8", 32, FG), Mono("÷2 →", 24, PRIME), Mono("4", 32, FG), Mono("÷2 →", 24, PRIME),
                       Mono("2", 32, FG), T("   8 = 2 × 2 × 2", 28, MUTED)).arrange(RIGHT, buff=0.25)
        cur = show(VGroup(stay, eight).arrange(DOWN, buff=0.2), cur)
        self.cue(7)
        panel.highlight(self, 6, 7, color=C3)
        cur = show(Mono("d = 2, 3, 4, 5, 6, …", 32, C3), cur)
        self.cue(8)
        noprime = VGroup(T("no", 30, MUTED), Mono("is_prime(d)", 30, BAD), T("check anywhere", 30, MUTED)
                         ).arrange(RIGHT, buff=0.25)
        cur = show(noprime, cur)
        self.cue(9)
        six = VGroup(Mono("6 = 2 × 3", 32, FG), T("2s and 3s already divided out", 28, PRIME),
                     T("→ 6 never divides", 28, GOLD)).arrange(RIGHT, buff=0.4)
        if six.width > 12.5:
            six.scale_to_fit_width(12.5)
        cur = show(six, cur)
        self.cue(10)
        panel.highlight(self, 8, color=GOOD)
        res = VGroup(T("output", 26, MUTED), Mono(fmt(ANSWER), 44, GOOD, weight=BOLD)).arrange(RIGHT, buff=0.4)
        cur = show(res, cur)
        self.play(Indicate(res[1], color=GOOD, scale_factor=1.15), run_time=0.7)
        self.finish()


class Complexity(V):
    START, END = 384, 422
    NARRATION = [
        'How does it scale?',
        'Trying everything is O of n.',
        'Stopping at the square root is O of square root of n.',
        'Dividing out cannot improve the worst case: if n is prime, there is nothing to '
        'divide out, and we still need about square root of n steps.',
        'That is why we need both ideas.',
        'Memory is O of one, just two variables.',
    ]

    def construct(self):
        title = T("Complexity", 40, FG, weight=BOLD).to_edge(UP, buff=0.9)
        self.play(FadeIn(title, shift=DOWN * 0.2), run_time=0.5)
        rows = [("", "time", "memory"),
                ("every d up to n", "O(n)", "O(1)"),
                ("stop at √n", "O(√n)", "O(1)"),
                ("divide + shrink", "O(√n)", "O(1)")]
        cols = [-3.4, 1.6, 4.6]
        cells = VGroup()
        for r, row in enumerate(rows):
            for c, txt in enumerate(row):
                if r == 0:
                    m = T(txt, 28, MUTED)
                elif c == 0:
                    m = T(txt, 30, [BAD, C3, GOOD][r - 1], weight=BOLD)
                else:
                    m = Mono(txt, 36, [BAD, C3, GOOD][r - 1] if c == 1 else GOOD, weight=BOLD)
                m.move_to([cols[c], 1.7 - r * 1.0, 0])
                cells.add(m)
        g = lambda r, c: cells[r * 3 + c]
        line = Line([-6.0, 1.2, 0], [6.0, 1.2, 0], stroke_color=GRID, stroke_width=2)
        self.play(FadeIn(VGroup(g(0, 1), g(0, 2))), Create(line), run_time=0.5)
        self.cue(1)
        self.play(FadeIn(g(1, 0)), FadeIn(g(1, 1), scale=1.3), run_time=0.6)
        self.cue(2)
        self.play(FadeIn(g(2, 0)), FadeIn(g(2, 1), scale=1.3), run_time=0.6)
        self.cue(3)
        self.play(FadeIn(g(3, 0)), FadeIn(g(3, 1), scale=1.3), run_time=0.6)
        worst = T("worst case: n is prime → nothing to divide out", 26, GOLD).move_to(DOWN * 2.3)
        self.play(FadeIn(worst, shift=UP * 0.2), run_time=0.5)
        self.cue(4)
        both = T("you need both ideas", 34, GOLD, weight=BOLD).move_to(DOWN * 2.3)
        self.play(FadeOut(worst, shift=UP * 0.2), FadeIn(both, shift=UP * 0.2), run_time=0.5)
        self.cue(5)
        mem = VGroup(g(1, 2), g(2, 2), g(3, 2))
        self.play(LaggedStart(*[FadeIn(m, scale=1.3) for m in mem], lag_ratio=0.2), run_time=0.7)
        box = SurroundingRectangle(VGroup(g(0, 2), mem), buff=0.22, corner_radius=0.12,
                                   stroke_color=GOOD, stroke_width=3)
        vars_ = Mono("just n and d", 26, GOOD).next_to(box, DOWN, buff=0.15)
        self.play(Create(box), FadeIn(vars_), run_time=0.5)
        self.finish()


class RSAWall(V):
    START, END = 422, 470
    NARRATION = [
        'So can this code break encryption?',
        'An RSA key is a number with six hundred seventeen digits, with nothing small to '
        'divide out.',
        'Even at a trillion checks per second, our method would need a number of years almost'
        ' three hundred digits long.',
        "Only a quantum computer running Shor's algorithm could do it fast, and nobody has "
        'built one big enough yet.',
        'That story deserves its own video, and it is on the way.',
    ]

    def construct(self):
        lock = padlock(1.2).move_to(LEFT * 3.2 + UP * 0.3)
        mini = CodePanel(FAST, font_size=16).move_to(RIGHT * 3.0 + UP * 0.3)
        mini.show_all()
        vs = T("?", 60, GOLD, weight=BOLD)
        self.play(FadeIn(lock, scale=0.8), FadeIn(mini), FadeIn(vs), run_time=0.7)

        self.cue(1)
        self.play(FadeOut(VGroup(lock, mini, vs)), run_time=0.4)
        blk = digit_block().move_to(DOWN * 0.15)
        lab = T("an RSA key: 617 digits = prime × prime", 28, BAD, weight=BOLD).to_edge(UP, buff=0.55)
        self.play(FadeIn(lab), LaggedStart(*[FadeIn(l) for l in blk], lag_ratio=0.08), run_time=1.6)
        no = T("nothing small to divide out", 28, MUTED).next_to(blk, DOWN, buff=0.3)
        self.play(FadeIn(no), run_time=0.4)

        self.cue(2)
        self.play(FadeOut(VGroup(blk, no, lab)), run_time=0.4)
        speed = VGroup(T("10¹² checks per second", 34, FG), T("→", 34, MUTED),
                       M(r"\approx 10^{288} \text{ years}", size=50, color=BAD)).arrange(RIGHT, buff=0.35).shift(UP * 0.6)
        uni = T("the universe is about 1.4 × 10¹⁰ years old", 26, MUTED).next_to(speed, DOWN, buff=0.5)
        self.play(FadeIn(speed[0]), run_time=0.4)
        self.play(FadeIn(speed[1:]), run_time=0.6)
        self.play(FadeIn(uni), run_time=0.4)

        self.cue(3)
        self.play(FadeOut(VGroup(speed, uni)), run_time=0.4)
        qb = qubit_icon(1.0).move_to(LEFT * 3.8 + UP * 0.5)
        shor = VGroup(T("Shor's algorithm", 44, C15, weight=BOLD),
                      T("needs ~1,000,000 qubits (estimate)", 28, FG),
                      T("today's quantum computers: nowhere near", 28, BAD, weight=BOLD)).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        shor.next_to(qb, RIGHT, buff=0.7)
        self.play(FadeIn(qb, scale=0.8), FadeIn(shor[0], shift=LEFT * 0.3), run_time=0.6)
        self.play(FadeIn(shor[1]), run_time=0.4)
        self.play(FadeIn(shor[2]), run_time=0.4)

        self.cue(4)
        self.play(FadeOut(VGroup(qb, shor)), run_time=0.4)
        soon = VGroup(T("coming soon", 28, GOLD, weight=BOLD), T("How Shor's algorithm works", 44, C15, weight=BOLD)
                      ).arrange(DOWN, buff=0.3)
        frame = SurroundingRectangle(soon, buff=0.5, corner_radius=0.2, stroke_color=C15, stroke_width=3)
        qb2 = qubit_icon(0.6).next_to(frame, LEFT, buff=0.5)
        self.play(FadeIn(soon, scale=1.1), Create(frame), FadeIn(qb2), run_time=0.8)
        self.finish()


class Outro(V):
    START, END = 470, 516
    NARRATION = [
        'Two ideas: divisors pair up around the square root, and every factor you find makes '
        'the problem smaller.',
        'This series started with three problems in its first week.',
        'From now on, there is a new one every Sunday.',
        'Subscribe, so you do not miss that one, or the quantum video.',
    ]

    def construct(self):
        ax, curve = area_axes(36, 2.6)
        rect = pair_rect(ax, 6, 36, color=GOLD, labels=False)
        left = VGroup(ax, curve, rect)
        cap1 = T("pairs meet at √n", 28, GOOD).next_to(left, DOWN, buff=0.3)
        chain = VGroup(*[Mono(fmt(v), 24, COMP if i < 3 else GOLD) for i, v in enumerate(CHAIN)]).arrange(DOWN, buff=0.3)
        arrows = VGroup(*[Mono(f"÷ {f}", 20, PRIME).next_to(VGroup(a, b), RIGHT, buff=0.3)
                          for a, b, f in zip(chain[:-1], chain[1:], FACTORS)])
        right = VGroup(chain, arrows)
        cap2 = T("n keeps shrinking", 28, GOLD).next_to(right, DOWN, buff=0.3)
        L = VGroup(left, cap1)
        R = VGroup(right, cap2)
        VGroup(L, R).arrange(RIGHT, buff=2.0).shift(DOWN * 0.2)
        self.play(FadeIn(L), run_time=0.8)
        self.play(FadeIn(R), run_time=0.8)

        # the promise: 3 in week one, then every Sunday
        self.cue(1)
        self.play(FadeOut(VGroup(L, R)), run_time=0.5)
        wk = T("week 1", 28, MUTED)
        chips_ = VGroup(*[chip("#", str(k), GOOD, size=30) for k in (1, 2, 3)]).arrange(RIGHT, buff=0.3)
        row1 = VGroup(wk, chips_).arrange(RIGHT, buff=0.5).shift(UP * 0.8)
        self.play(FadeIn(wk), LaggedStart(*[FadeIn(c, scale=1.2) for c in chips_], lag_ratio=0.3), run_time=0.9)
        self.cue(2)
        sun = T("then: a new problem every Sunday", 40, GOLD, weight=BOLD).next_to(row1, DOWN, buff=0.7)
        self.play(FadeIn(sun, shift=UP * 0.2), run_time=0.6)

        # teaser: only the next question (no hint, no answer)
        self.cue(3)
        self.play(FadeOut(VGroup(row1, sun)), run_time=0.5)
        nxt = T("Next Sunday · Problem 4", 30, MUTED)
        ask = VGroup(Mono("abccba = ? × ?", 64, GOLD, weight=BOLD),
                     T("the largest palindrome = 3-digit × 3-digit", 34, FG)).arrange(DOWN, buff=0.4)
        top = VGroup(nxt, ask).arrange(DOWN, buff=0.5).move_to(UP * 0.2)
        self.play(FadeIn(nxt), FadeIn(ask, scale=1.1), run_time=0.9)

        self.wait(2.4)
        self.play(FadeOut(top), run_time=0.5)
        card = yt_end_screen("#4", "Largest palindrome product")
        play_end_screen(self, card)          # slots match YouTube's end-screen elements
        self.finish()
        if os.environ.get("EULER_VOICE") == "1":
            hold_end_screen(self, card)       # >= 20 s on screen for the YouTube elements
