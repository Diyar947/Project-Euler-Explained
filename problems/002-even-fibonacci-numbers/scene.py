"""Project Euler #2 · Even Fibonacci numbers · the Manim scenes of the video.

Ten scenes, in video order:
  HookEven · ProblemCard · BruteForce · ParityCycle · EvenRecurrence
  GoldenSpiral · FastCode · CodeWalk · Complexity · Outro
NARRATION lists are the script, sentence by sentence; animation cues are
derived from them (see euler_style.EulerScene). Audio is not included.

Render one scene (from the repository root):
  manim -pql problems/002-even-fibonacci-numbers/scene.py ParityCycle
Render all ten (480p preview / 1080p60):
  manim -ql -a problems/002-even-fibonacci-numbers/scene.py
  manim -qh -a problems/002-even-fibonacci-numbers/scene.py
Set EULER_VOICE=1 to use the exact timing of the published video
(voice_times.json).
"""
import os
import sys
from pathlib import Path

# make the shared euler_style package (repository root) importable
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from euler_style import *  # noqa: E402,F403

P = 2
LIMIT = 4_000_000
ODD, EVEN = C3, C5          # odd = blue, even = green


def pe_fib(limit=LIMIT):
    """Project Euler's sequence: 1, 2, 3, 5, ... up to limit."""
    a, b, out = 1, 2, []
    while a <= limit:
        out.append(a)
        a, b = b, a + b
    return out


TERMS = pe_fib()                                  # 32 terms
EVENS = [t for t in TERMS if t % 2 == 0]          # 11 terms
ANSWER = sum(EVENS)                               # 4,613,732
STD = [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144]  # textbook start
PHI = (1 + 5 ** 0.5) / 2
END_SCREEN_HOLD = 16   # s of end card after the last word (YouTube end screen: 5-20 s)


class V(EulerScene):
    PROBLEM = P


def par(n):
    return "E" if n % 2 == 0 else "O"


def par_col(n):
    return EVEN if n % 2 == 0 else ODD


def parity_node(letter, r=0.55):
    col = EVEN if letter == "E" else ODD
    c = Circle(radius=r, stroke_color=col, stroke_width=4, fill_color=col, fill_opacity=0.15)
    t = T(letter, 40, col, weight=BOLD).move_to(c)
    return VGroup(c, t)


def parity_cycle(radius=1.5):
    """O -> O -> E -> back. Returns (group, nodes, arrows)."""
    nodes = VGroup(*[parity_node(l) for l in "OOE"])
    for node, ang in zip(nodes, [90, -30, 210]):
        node.move_to(radius * np.array([np.cos(np.radians(ang)), np.sin(np.radians(ang)), 0]))
    arrows = VGroup()
    for i in range(3):
        a, b = nodes[i], nodes[(i + 1) % 3]
        arrows.add(CurvedArrow(a.get_center(), b.get_center(), angle=-PI / 3,
                               color=MUTED, stroke_width=3, tip_length=0.2))
    for arr, i in zip(arrows, range(3)):
        # trim so arrows start/stop at circle edges
        arr.scale(0.62, about_point=arr.get_center())
    return VGroup(arrows, nodes), nodes, arrows


def fib_squares(sizes=(1, 1, 2, 3, 5, 8, 13), height=5.0):
    """Fibonacci square tiling + golden spiral arcs, scaled to `height`."""
    squares, arcs, labels = VGroup(), VGroup(), VGroup()
    x0, x1, y0, y1 = 0, 1, 0, 1
    boxes = [(0, 1, 0, 1, 3)]                    # (x0, x1, y0, y1, dir)
    for i, s in enumerate(sizes[1:]):
        d = i % 4
        if d == 0:
            b = (x1, x1 + s, y0, y0 + s)
        elif d == 1:
            b = (x1 - s, x1, y1, y1 + s)
        elif d == 2:
            b = (x0 - s, x0, y1 - s, y1)
        else:
            b = (x0, x0 + s, y0 - s, y0)
        boxes.append((*b, d))
        x0, x1, y0, y1 = min(x0, b[0]), max(x1, b[1]), min(y0, b[2]), max(y1, b[3])
    for (a0, a1, b0, b1, d), s in zip(boxes, sizes):
        sq = Rectangle(width=a1 - a0, height=b1 - b0, stroke_color=GRID, stroke_width=2,
                       fill_color=EVEN if s % 2 == 0 else ODD, fill_opacity=0.18)
        sq.move_to([(a0 + a1) / 2, (b0 + b1) / 2, 0])
        squares.add(sq)
        center, start = {0: ((a0, b1), -PI / 2), 1: ((a0, b0), 0),
                         2: ((a1, b0), PI / 2), 3: ((a1, b1), PI)}[d]
        arcs.add(Arc(radius=s, start_angle=start, angle=PI / 2,
                     arc_center=[center[0], center[1], 0], color=GOLD, stroke_width=4))
        labels.add(Mono(str(s), 28, FG).move_to(sq))
    g = VGroup(squares, arcs, labels)
    k = height / squares.height
    squares.scale(k, about_point=ORIGIN)
    arcs.scale(k, about_point=ORIGIN)
    for lab, sq in zip(labels, squares):
        lab.move_to(sq)
        if lab.height > sq.height * 0.45:
            lab.scale_to_fit_height(sq.height * 0.45)
    g.move_to(ORIGIN)
    return g


def ratio_plot(n=11):
    ax = Axes(x_range=[0, n + 1, 2], y_range=[1, 2.2, 0.2], x_length=5.6, y_length=3.6,
              axis_config={"color": MUTED, "include_tip": False, "font_size": 22},
              x_axis_config={"numbers_to_include": list(range(2, n + 1, 2))},
              y_axis_config={"numbers_to_include": [1.2, 1.6, 2.0],
                             "decimal_number_config": {"num_decimal_places": 1}})
    phi_line = DashedLine(ax.c2p(0, PHI), ax.c2p(n + 1, PHI), color=GOLD, stroke_width=2)
    phi_lab = M(r"\varphi \approx 1.618", size=30, color=GOLD).next_to(phi_line, UP, buff=0.08).align_to(phi_line, RIGHT)
    dots = VGroup(*[Dot(ax.c2p(i + 1, TERMS[i + 1] / TERMS[i]), radius=0.07, color=EVEN)
                    for i in range(n)])
    return VGroup(ax, phi_line, phi_lab, dots), ax, dots


# ════════════════════════════════════════════════════════════════════════
class HookEven(V):
    START, END = 0, 33
    NARRATION = [
        'Look at the Fibonacci numbers.',
        'One, two, three, five, eight, thirteen, twenty one, thirty four.',
        'Now colour the even ones.',
        'Two.',
        'Eight.',
        'Thirty four.',
        'One hundred forty four.',
        'Every third number, without a single exception.',
        'That is not a coincidence.',
        'By the end of this video, you will see exactly why, and you will use it to skip two '
        'thirds of the work.',
    ]

    def construct(self):
        strip = NumberStrip(STD, size=0.9, font_size=30, buff=0.12).shift(UP * 0.3)
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in strip], lag_ratio=0.06),
                  run_time=1.4)
        self.cue(1)
        self.play(LaggedStart(*[Indicate(c, color=FG, scale_factor=1.12) for c in strip[1:8]],
                              lag_ratio=0.5), run_time=self.until(2, 2) - 0.2)
        self.cue(2)
        self.play(*[c[0].animate.set_stroke(ODD) for c in strip if c.n % 2], run_time=0.6)
        evens = [c for c in strip if c.n % 2 == 0]
        for i, c in zip(range(3, 7), evens):
            self.cue(i)
            self.play(strip.paint(c, EVEN), Flash(c, color=EVEN, flash_radius=0.6), run_time=0.6)

        self.cue(7)
        marks = VGroup()
        for k in range(0, 12, 3):
            grp = VGroup(*strip[k:k + 3])
            b = Brace(grp, DOWN, color=MUTED, buff=0.15)
            marks.add(VGroup(b, T("3", 24, MUTED).next_to(b, DOWN, buff=0.08)))
        self.play(LaggedStart(*[GrowFromCenter(m) for m in marks], lag_ratio=0.2), run_time=1.4)
        tag = T("every third term", 40, EVEN, weight=BOLD).next_to(strip, UP, buff=0.8)
        self.play(Write(tag), run_time=1.0)

        self.cue(8)
        nc = T("not a coincidence", 34, GOLD).next_to(marks, DOWN, buff=0.6)
        self.play(FadeIn(nc, shift=UP * 0.2), run_time=0.8)
        self.cue(9)
        why = T("Why?", 88, GOLD, weight=BOLD)
        fast = T("…and 3× faster code", 34, FG).next_to(why, DOWN, buff=0.4)
        self.play(FadeOut(VGroup(strip, marks, tag, nc), shift=UP * 0.4), run_time=0.7)
        self.play(FadeIn(why, scale=1.4), run_time=0.7)
        self.play(FadeIn(fast, shift=UP * 0.2), run_time=0.6)
        self.finish()


class ProblemCard(V):
    START, END = 33, 65
    NARRATION = [
        'This is Project Euler, problem two.',
        'Each new term of the Fibonacci sequence is the sum of the two before it.',
        'Starting with one and two, the first terms are one, two, three, five, eight, '
        'thirteen, and so on.',
        'Find the sum of the even valued terms that do not exceed four million.',
    ]

    def construct(self):
        self.remove(self.badge)
        play_intro_classic(self, P, "Even Fibonacci numbers", hold=0.8)
        self.add_foreground_mobject(self.badge)
        card = problem_card(P, "Even Fibonacci numbers", [
            "Each new term is the sum of the previous two.",
            "Find the sum of the even-valued terms not exceeding four million.",
        ])
        card.scale(0.88).to_edge(UP, buff=0.75)
        self.play(FadeIn(card, shift=DOWN * 0.3), run_time=0.8)

        self.cue(1)
        demo = NumberStrip([1, 2, 3], size=1.0, font_size=34, buff=0.9).shift(DOWN * 0.6)
        plus = M("+", size=48).move_to((demo[0].get_center() + demo[1].get_center()) / 2)
        eq = M("=", size=48).move_to((demo[1].get_center() + demo[2].get_center()) / 2)
        self.play(FadeIn(demo[:2]), FadeIn(plus), run_time=0.6)
        self.play(TransformFromCopy(VGroup(demo[0], demo[1]), demo[2]), FadeIn(eq), run_time=1.0)

        self.cue(2)
        strip = NumberStrip(TERMS[:10], size=0.85, font_size=26, buff=0.1).shift(DOWN * 0.6)
        self.play(FadeOut(VGroup(plus, eq)), ReplacementTransform(demo, strip[:3]), run_time=0.8)
        for c in strip[3:]:
            self.play(FadeIn(c, shift=LEFT * 0.2), run_time=0.35)
        dots = T("…", 36, MUTED).next_to(strip, RIGHT, buff=0.2)
        self.play(FadeIn(dots), run_time=0.3)

        self.cue(3)
        self.play(*[strip.paint(c, EVEN) for c in strip if c.n % 2 == 0], run_time=0.8)
        lim = VGroup(T("stop at", 28, MUTED), Mono("4,000,000", 34, GOLD)).arrange(RIGHT, buff=0.25)
        ask = M(r"2 + 8 + 34 + \dots = \;?", size=56, color=EVEN)
        VGroup(lim, ask).arrange(DOWN, buff=0.45).next_to(strip, DOWN, buff=0.6)
        self.play(FadeIn(lim), run_time=0.6)
        self.play(Write(ask), run_time=1.2)
        self.finish()


BRUTE = '''
a, b = 1, 2
total = 0
while a <= 4_000_000:
    if a % 2 == 0:
        total += a
    a, b = b, a + b
print(total)
'''


class BruteForce(V):
    START, END = 65, 131
    NARRATION = [
        'The direct approach is easy.',
        'Keep two variables, a and b.',
        'At every step, check if a is even, and if so, add it to the total.',
        'Then slide forward: a becomes b, and b becomes a plus b.',
        'Stop when a passes four million.',
        'That gives four million, six hundred thirteen thousand, seven hundred thirty two.',
        'And it is fast, because the Fibonacci numbers grow so quickly that we only need '
        'thirty two terms.',
        'So why go further?',
        'Because two thirds of those steps are wasted.',
        'We generate a number just to throw it away.',
        'If the even terms follow a pattern, we can jump straight from one even term to the '
        'next.',
    ]

    def construct(self):
        panel = CodePanel(BRUTE, font_size=24).to_edge(LEFT, buff=0.6).shift(DOWN * 0.1)
        title = T("Direct approach", 34, FG, weight=BOLD).next_to(panel, UP, buff=0.35).align_to(panel, LEFT)
        self.play(FadeIn(title), run_time=0.5)
        panel.type_in(self, max_time=self.until(2) - 1.0)

        idx = ValueTracker(0)
        total = ValueTracker(0)
        box = output_box("state", width=4.6, height=3.4).to_edge(RIGHT, buff=0.6).shift(DOWN * 0.1)

        def state():
            i = min(int(idx.get_value()), len(TERMS) - 1)
            a = TERMS[i]
            b = TERMS[i + 1] if i + 1 < len(TERMS) else TERMS[i] + TERMS[i - 1]
            rows = VGroup(
                VGroup(Mono("a     =", 24, MUTED), Mono(fmt(a), 28, par_col(a))).arrange(RIGHT, buff=0.2),
                VGroup(Mono("b     =", 24, MUTED), Mono(fmt(b), 28, par_col(b))).arrange(RIGHT, buff=0.2),
                VGroup(Mono("even? =", 24, MUTED), Mono(str(a % 2 == 0), 28, EVEN if a % 2 == 0 else BAD)).arrange(RIGHT, buff=0.2),
                VGroup(Mono("total =", 24, MUTED), Mono(fmt(int(total.get_value())), 28, GOLD)).arrange(RIGHT, buff=0.2),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
            return rows.move_to(box[0]).shift(DOWN * 0.1)

        self.cue(1)
        panel.highlight(self, 1)
        st = always_redraw(state)
        self.play(FadeIn(box), FadeIn(st), run_time=0.6)

        def go(i, rt):
            tot = sum(t for t in TERMS[:i + 1] if t % 2 == 0)
            self.play(idx.animate.set_value(i), total.animate.set_value(tot), run_time=rt, rate_func=linear)

        self.cue(2)
        panel.highlight(self, 4, 5, color=EVEN)
        for i in range(0, 3):
            go(i, 0.6)
            self.wait(0.3)
        self.cue(3)
        panel.highlight(self, 6, color=ODD)
        for i in range(3, 6):
            go(i, 0.6)
        self.cue(4)
        panel.highlight(self, 3, color=GOLD)
        go(len(TERMS) - 1, max(1.0, self.until(5) - 0.4))

        self.cue(5)
        panel.highlight(self, 7, color=GOOD)
        out = output_box("output", width=4.6, height=1.1).next_to(box, DOWN, buff=0.35)
        val = Mono(fmt(ANSWER), 38, GOOD).move_to(out[0])
        self.play(FadeIn(out), Write(val), run_time=0.8)

        self.cue(6)
        steps = T(f"{len(TERMS)} terms → instant", 30, FG).next_to(panel, DOWN, buff=0.45).align_to(panel, LEFT)
        self.play(FadeIn(steps, shift=UP * 0.2), run_time=0.6)

        self.cue(7)
        self.remove(st)
        clear = VGroup(panel, title, box, out, val, steps)
        if panel.hl is not None:
            clear.add(panel.hl)
        self.play(FadeOut(clear), run_time=0.6)
        q = T("So why go further?", 44, GOLD, weight=BOLD).to_edge(UP, buff=1.0)
        self.play(FadeIn(q), run_time=0.6)

        self.cue(8)
        grid = VGroup()
        for t in TERMS:
            sq = RoundedRectangle(corner_radius=0.06, width=1.35, height=0.62, stroke_color=GRID,
                                  stroke_width=2, fill_color=PANEL, fill_opacity=1)
            lab = Mono(fmt(t), 18, FG)
            if lab.width > 1.2:
                lab.scale_to_fit_width(1.2)
            grid.add(VGroup(sq, lab.move_to(sq)))
        grid.arrange_in_grid(rows=4, cols=8, buff=0.12).next_to(q, DOWN, buff=0.6)
        self.play(LaggedStart(*[FadeIn(c) for c in grid], lag_ratio=0.03), run_time=1.4)
        anims = []
        for c, t in zip(grid, TERMS):
            if t % 2 == 0:
                anims.append(c[0].animate.set_fill(EVEN, 0.85).set_stroke(EVEN))
                anims.append(c[1].animate.set_color(BG))
            else:
                anims.append(c.animate.set_opacity(0.25))
        self.play(*anims, run_time=1.2)
        tally = VGroup(T(f"{len(EVENS)} kept", 30, EVEN, weight=BOLD),
                       T(f"{len(TERMS) - len(EVENS)} thrown away", 30, BAD, weight=BOLD)
                       ).arrange(RIGHT, buff=1.0).next_to(grid, DOWN, buff=0.5)
        self.play(FadeIn(tally), run_time=0.6)

        self.cue(9)
        self.play(Indicate(tally[1], color=BAD), run_time=1.0)
        self.cue(10)
        jump = VGroup(*[CurvedArrow(a.get_top(), b.get_top(), angle=-PI / 2.5, color=GOLD,
                                    stroke_width=3, tip_length=0.15)
                        for a, b in zip([c for c, t in zip(grid, TERMS) if t % 2 == 0][:-1],
                                        [c for c, t in zip(grid, TERMS) if t % 2 == 0][1:])])
        self.play(LaggedStart(*[Create(j) for j in jump], lag_ratio=0.2), run_time=2.0)
        self.finish()


class ParityCycle(V):
    START, END = 131, 215
    NARRATION = [
        'Let us ignore the size of the numbers and only keep track of odd and even.',
        'There are only three rules that matter.',
        'Odd plus odd is even.',
        'Odd plus even is odd.',
        'Even plus odd is odd.',
        'The sequence starts with one and two: odd, then even.',
        'One plus two is three: odd plus even, so odd.',
        'Two plus three is five: even plus odd, so odd.',
        'Three plus five is eight: odd plus odd, so even.',
        'Now the last two terms are odd, even again, exactly where we started.',
        'The pattern is a loop of length three: odd, odd, even, odd, odd, even, forever.',
        'And since the Fibonacci sequence that most people know starts with one, one, the '
        'even terms sit at positions three, six, nine, and so on.',
        'Every third term.',
    ]

    def construct(self):
        strip = NumberStrip(TERMS[:8], size=0.95, font_size=28, buff=0.15).shift(UP * 1.6)
        self.play(FadeIn(strip), run_time=0.6)
        letters = VGroup(*[T(par(c.n), 34, par_col(c.n), weight=BOLD).move_to(c) for c in strip])
        self.play(*[c[0].animate.set_stroke(par_col(c.n)) for c in strip],
                  *[Transform(c[1], l) for c, l in zip(strip, letters)], run_time=1.2)
        legend = VGroup(T("O = odd", 26, ODD), T("E = even", 26, EVEN)).arrange(RIGHT, buff=0.8)
        legend.next_to(strip, UP, buff=0.4)
        self.play(FadeIn(legend), run_time=0.5)

        self.cue(1)
        rules_t = T("The only rules", 30, MUTED)
        r1 = M(r"\text{O} + \text{O} = \text{E}", size=52)
        r2 = M(r"\text{O} + \text{E} = \text{O}", size=52)
        r3 = M(r"\text{E} + \text{O} = \text{O}", size=52)
        for r in (r1, r2, r3):
            for k, ch in enumerate(r[0]):
                pass
        rules = VGroup(rules_t, r1, r2, r3).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        rules.to_edge(LEFT, buff=1.0).shift(DOWN * 1.4)
        panel = SurroundingRectangle(rules, buff=0.35, corner_radius=0.2, stroke_color=GRID,
                                     fill_color=PANEL, fill_opacity=1)
        self.play(FadeIn(panel), FadeIn(rules_t), run_time=0.6)

        def colorize(r, a, b, c):
            # glyphs: a + b = c  -> indices 0, 2, 4
            r[0][0].set_color(ODD if a == "O" else EVEN)
            r[0][2].set_color(ODD if b == "O" else EVEN)
            r[0][4].set_color(ODD if c == "O" else EVEN)

        colorize(r1, "O", "O", "E")
        colorize(r2, "O", "E", "O")
        colorize(r3, "E", "O", "O")
        for i, r in zip(range(2, 5), (r1, r2, r3)):
            self.cue(i)
            self.play(Write(r), run_time=1.0)

        # walk the sequence two at a time
        self.cue(5)
        win = SurroundingRectangle(VGroup(strip[0], strip[1]), buff=0.1, corner_radius=0.12,
                                   stroke_color=GOLD, stroke_width=4)
        self.play(Create(win), run_time=0.6)
        nums = VGroup(*[Mono(str(c.n), 22, MUTED).next_to(c, DOWN, buff=0.15) for c in strip])
        self.play(FadeIn(nums), run_time=0.5)
        rule_for = {("O", "E"): r2, ("E", "O"): r3, ("O", "O"): r1}
        for step, i in enumerate(range(6, 9)):
            self.cue(i)
            k = step  # pair (k, k+1) -> k+2
            pair = VGroup(strip[k], strip[k + 1])
            self.play(win.animate.surround(pair, buff=0.1), run_time=0.5)
            rr = rule_for[(par(strip[k].n), par(strip[k + 1].n))]
            self.play(Indicate(rr, color=GOLD, scale_factor=1.1),
                      Indicate(strip[k + 2], color=par_col(strip[k + 2].n)), run_time=1.0)

        self.cue(9)
        first = SurroundingRectangle(VGroup(strip[0], strip[1]), buff=0.1, corner_radius=0.12,
                                     stroke_color=GOOD, stroke_width=4)
        self.play(win.animate.surround(VGroup(strip[3], strip[4]), buff=0.1), Create(first), run_time=0.8)
        same = T("same state → same future", 28, GOLD).next_to(strip, DOWN, buff=0.75)
        self.play(FadeIn(same), run_time=0.6)

        self.cue(10)
        self.play(FadeOut(VGroup(win, first, same, nums)), run_time=0.5)
        cyc, nodes, arrows = parity_cycle(1.5)
        cyc.to_edge(RIGHT, buff=1.4).shift(DOWN * 1.3)
        self.play(LaggedStart(*[GrowFromCenter(n) for n in nodes], lag_ratio=0.3), run_time=1.0)
        self.play(LaggedStart(*[Create(a) for a in arrows], lag_ratio=0.3), run_time=1.0)
        runner = Dot(color=GOLD, radius=0.12).move_to(nodes[0])
        self.add(runner)
        for lap in range(2):
            for i in range(3):
                self.play(runner.animate.move_to(nodes[(i + 1) % 3]), path_arc=-PI / 3, run_time=0.5)
        self.remove(runner)

        self.cue(11)
        self.play(FadeOut(VGroup(strip, legend)), run_time=0.5)
        std = NumberStrip(STD[:9], size=0.95, font_size=28, buff=0.15).shift(UP * 1.8)
        idx = VGroup(*[Mono(str(i + 1), 20, MUTED).next_to(c, UP, buff=0.12) for i, c in enumerate(std)])
        self.play(FadeIn(std), FadeIn(idx), run_time=0.8)
        self.play(*[std.paint(c, EVEN) for c in std if c.n % 2 == 0],
                  *[idx[i].animate.set_color(EVEN).scale(1.3) for i in (2, 5, 8)], run_time=1.0)

        self.cue(12)
        tag = T("positions 3, 6, 9, …", 32, EVEN, weight=BOLD).next_to(std, DOWN, buff=0.4)
        self.play(Write(tag), run_time=0.8)
        self.finish()


class EvenRecurrence(V):
    START, END = 215, 317
    NARRATION = [
        'So the even terms are F three, F six, F nine.',
        'Can we build each one directly from the earlier even terms?',
        'Start from the definition.',
        'F of n equals F of n minus one plus F of n minus two.',
        'Expand the first term, and we get two F of n minus two, plus F of n minus three.',
        'Expand again: three F of n minus three, plus two F of n minus four.',
        'Split one of those F of n minus four into F of n minus five plus F of n minus six.',
        'Now F of n minus four plus F of n minus five is just F of n minus three.',
        'So F of n equals four F of n minus three, plus F of n minus six.',
        'In words: each even term is four times the previous even term, plus the one before '
        'that.',
        'Check it.',
        'Four times eight plus two is thirty four.',
        'Four times thirty four plus eight is one hundred forty four.',
    ]

    def construct(self):
        chips = VGroup(*[VGroup(M(f"F_{{{i}}}", size=34, color=MUTED), Mono(str(v), 30, EVEN)).arrange(DOWN, buff=0.12)
                         for i, v in [(3, 2), (6, 8), (9, 34), (12, 144)]]).arrange(RIGHT, buff=0.9)
        chips.to_edge(UP, buff=0.8)
        self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.2) for c in chips], lag_ratio=0.25), run_time=1.4)

        self.cue(1)
        arcs = VGroup(*[CurvedArrow(a.get_bottom() + DOWN * 0.1, b.get_bottom() + DOWN * 0.1, angle=PI / 2.5,
                                    color=GOLD, stroke_width=3, tip_length=0.15) for a, b in zip(chips[:-1], chips[1:])])
        qs = VGroup(*[T("?", 30, GOLD).next_to(a, DOWN, buff=0.05) for a in arcs])
        self.play(Create(arcs), FadeIn(qs), run_time=1.2)

        sz = 46
        L = [
            M("F_n", "=", "F_{n-1}", "+", "F_{n-2}", size=sz),
            M(r"phantom{F_n}", "=", "2F_{n-2}", "+", "F_{n-3}", size=sz),
            M(r"phantom{F_n}", "=", "3F_{n-3}", "+", "2F_{n-4}", size=sz),
            M(r"phantom{F_n}", "=", "3F_{n-3}", "+", "F_{n-4}+F_{n-5}", "+", "F_{n-6}", size=sz),
            M(r"phantom{F_n}", "=", "4F_{n-3}", "+", "F_{n-6}", size=sz),
        ]
        col = VGroup(*L).arrange(DOWN, buff=0.32, aligned_edge=LEFT)
        for l in L[1:]:
            l.shift(RIGHT * (L[0][1].get_x() - l[1].get_x()))
        col.next_to(chips, DOWN, buff=1.0).set_x(-0.8)

        self.cue(2)
        self.play(FadeOut(VGroup(arcs, qs)), run_time=0.4)
        defn = T("definition", 24, MUTED).next_to(L[0], LEFT, buff=0.5)
        self.cue(3)
        self.play(Write(L[0]), FadeIn(defn), run_time=1.4)
        self.cue(4)
        self.play(TransformFromCopy(L[0][2:], L[1][2:]), FadeIn(L[1][1]), run_time=1.4)
        self.cue(5)
        self.play(TransformFromCopy(L[1][2:], L[2][2:]), FadeIn(L[2][1]), run_time=1.4)
        self.cue(6)
        self.play(TransformFromCopy(L[2][1:], L[3][1:]), run_time=1.4)
        self.cue(7)
        br = Brace(L[3][4], DOWN, color=GOLD, buff=0.08)
        br_t = M("= F_{n-3}", size=36, color=GOLD).next_to(br, DOWN, buff=0.08)
        self.play(GrowFromCenter(br), Write(br_t), L[3][4].animate.set_color(GOLD), run_time=1.2)
        self.cue(8)
        self.play(FadeOut(VGroup(br, br_t)), run_time=0.3)
        self.play(TransformFromCopy(L[3][1:], L[4][1:]), run_time=1.2)
        L[4][2].set_color(EVEN)
        frame = SurroundingRectangle(VGroup(*L), buff=0.2, corner_radius=0.12,
                                     stroke_color=EVEN, stroke_width=3)
        res = M(r"F_n = 4F_{n-3} + F_{n-6}", size=52, color=FG)
        self.play(Create(frame), run_time=0.6)

        self.cue(9)
        self.play(FadeOut(VGroup(*L, defn, frame)), run_time=0.6)
        rec = M("E_k", "=", "4", "E_{k-1}", "+", "E_{k-2}", size=72)
        rec[0].set_color(EVEN)
        rec[2].set_color(GOLD)
        rec.move_to(UP * 0.4)
        words = T("each even term = 4 × previous even + the one before", 28, MUTED).next_to(rec, DOWN, buff=0.4)
        self.play(Write(rec), run_time=1.4)
        self.play(FadeIn(words), run_time=0.6)

        self.cue(10)
        self.play(FadeOut(words), rec.animate.scale(0.7).shift(UP * 0.3), run_time=0.6)
        c1 = M(r"4 \cdot 8 + 2 = 34", size=56).next_to(rec, DOWN, buff=0.7)
        c2 = M(r"4 \cdot 34 + 8 = 144", size=56).next_to(c1, DOWN, buff=0.4)
        self.cue(11)
        self.play(Write(c1), Indicate(chips[2], color=EVEN), run_time=1.4)
        tick1 = T("✓", 40, GOOD).next_to(c1, RIGHT, buff=0.3)
        self.play(FadeIn(tick1), run_time=0.3)
        self.cue(12)
        self.play(Write(c2), Indicate(chips[3], color=EVEN), run_time=1.4)
        tick2 = T("✓", 40, GOOD).next_to(c2, RIGHT, buff=0.3)
        self.play(FadeIn(tick2), run_time=0.3)
        self.finish()


class GoldenSpiral(V):
    START, END = 317, 398
    NARRATION = [
        'Why four?',
        'The answer is the golden ratio.',
        'Put squares side by side with sides one, one, two, three, five, eight, thirteen.',
        'Together they fill a rectangle, and a quarter circle in each square draws the famous'
        ' spiral.',
        'Now divide each Fibonacci number by the one before it.',
        'Two, one and a half, one point six six, one point six, one point six two five.',
        'The ratios settle on phi, one point six one eight.',
        'Even terms are three steps apart, so their ratio approaches phi cubed, which is two '
        'plus the square root of five, about four point two three six.',
        'That is where the four comes from, and the small leftover is the extra term in the '
        'recurrence.',
    ]

    def construct(self):
        q = T("Why 4?", 64, GOLD, weight=BOLD)
        self.play(FadeIn(q, scale=1.3), run_time=0.7)
        self.cue(1)
        phi = M(r"\varphi = \frac{1+\sqrt5}{2}", size=60, color=GOLD)
        self.play(q.animate.to_edge(UP, buff=0.8).scale(0.6), Write(phi), run_time=1.2)

        self.cue(2)
        self.play(FadeOut(phi), FadeOut(q), run_time=0.5)
        g = fib_squares(height=5.6)
        squares, arcs, labels = g
        g.move_to(DOWN * 0.2)
        for sq, lab in zip(squares, labels):
            self.play(DrawBorderThenFill(sq), FadeIn(lab), run_time=0.45)
        self.cue(3)
        self.play(Create(arcs, lag_ratio=1), run_time=max(1.5, self.until(4) - 1.0))
        self.cue(4)
        self.play(g.animate.scale(0.62).to_edge(LEFT, buff=0.5).shift(DOWN * 0.3), run_time=0.8)
        plot, ax, dots = ratio_plot(11)
        plot.to_edge(RIGHT, buff=0.6).shift(DOWN * 0.3)
        lab_y = M(r"F_{n+1} / F_n", size=30, color=MUTED).next_to(ax, UP, buff=0.15).align_to(ax, LEFT)
        self.play(Create(ax), FadeIn(lab_y), run_time=0.8)

        self.cue(5)
        vals = VGroup()
        for i, d in enumerate(dots[:5]):
            r = TERMS[i + 1] / TERMS[i]
            v = Mono(f"{r:.3g}", 22, EVEN).next_to(d, UR, buff=0.05)
            vals.add(v)
            self.play(GrowFromCenter(d), FadeIn(v), run_time=0.5)
        self.cue(6)
        self.play(FadeOut(vals), LaggedStart(*[GrowFromCenter(d) for d in dots[5:]], lag_ratio=0.2),
                  run_time=1.2)
        self.play(Create(plot[1]), Write(plot[2]), run_time=1.0)

        self.cue(7)
        self.play(FadeOut(VGroup(g, plot, lab_y)), run_time=0.6)
        steps = M(r"\frac{E_k}{E_{k-1}} = \frac{F_{n}}{F_{n-3}} \;\to\; \varphi^3", size=56)
        cube = M(r"\varphi^3 = 2+\sqrt5 \approx 4.236", size=60, color=GOLD)
        VGroup(steps, cube).arrange(DOWN, buff=0.6).shift(UP * 0.8)
        self.play(Write(steps), run_time=1.6)
        self.play(Write(cube), run_time=1.4)
        ratios = VGroup(*[Mono(f"{b}/{a} = {b / a:.3f}", 28, EVEN)
                          for a, b in [(2, 8), (8, 34), (34, 144), (144, 610)]]).arrange(RIGHT, buff=0.5)
        ratios.next_to(cube, DOWN, buff=0.6)
        if ratios.width > 13:
            ratios.scale_to_fit_width(13)
        self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in ratios], lag_ratio=0.3), run_time=1.6)

        self.cue(8)
        rec = M("E_k", "=", "4", "E_{k-1}", "+", "E_{k-2}", size=60).next_to(ratios, DOWN, buff=0.7)
        rec[2].set_color(GOLD)
        rec[5].set_color(EVEN)
        b1 = Brace(rec[2], DOWN, color=GOLD)
        b1t = T("≈ φ³", 24, GOLD).next_to(b1, DOWN, buff=0.05)
        b2 = Brace(rec[5], DOWN, color=EVEN)
        b2t = T("leftover", 24, EVEN).next_to(b2, DOWN, buff=0.05)
        self.play(Write(rec), run_time=1.0)
        self.play(GrowFromCenter(b1), FadeIn(b1t), GrowFromCenter(b2), FadeIn(b2t), run_time=1.0)
        self.finish()


FAST = '''
# only even terms: E(k) = 4*E(k-1) + E(k-2)
a, b = 2, 8
total = 0
while a <= 4_000_000:
    total += a
    a, b = b, 4 * b + a
print(total)
'''


class FastCode(V):
    START, END = 398, 450
    NARRATION = [
        'Here is the faster version.',
        'Start with the first two even terms, two and eight.',
        'At each step, add the current one to the total, and compute the next as four times b'
        ' plus a.',
        'The answer is the same, four million, six hundred thirteen thousand, seven hundred '
        'thirty two.',
        'But the loop now runs only eleven times instead of thirty two.',
        'For four million, both are instant.',
        'The lesson is about structure: we skipped every number we never needed.',
    ]

    def construct(self):
        panel = CodePanel(FAST, font_size=26).move_to(UP * 0.6)
        title = T("Even terms only", 34, EVEN, weight=BOLD).next_to(panel, UP, buff=0.35).align_to(panel, LEFT)
        self.play(FadeIn(title), run_time=0.5)
        panel.type_in(self, max_time=self.until(1) - 0.8)
        self.cue(1)
        panel.highlight(self, 2, color=EVEN)
        self.cue(2)
        panel.highlight(self, 5, color=GOLD)
        self.wait(1.0)
        panel.highlight(self, 6, color=GOLD)
        self.cue(3)
        panel.highlight(self, 7, color=GOOD)
        out = output_box("output", width=4.2).next_to(panel, DOWN, buff=0.4)
        val = Mono(fmt(ANSWER), 36, GOOD).move_to(out[0])
        self.play(FadeIn(out), Write(val), run_time=0.8)

        self.cue(4)
        clear = VGroup(panel, title, out, val)
        if panel.hl is not None:
            clear.add(panel.hl)
        self.play(FadeOut(clear), run_time=0.6)
        head = T("Loop iterations", 38, FG, weight=BOLD).to_edge(UP, buff=1.0)
        unit = 0.3
        rows = VGroup()
        for name, n, col in [("all terms", len(TERMS), BAD), ("even terms only", len(EVENS), EVEN)]:
            lab = T(name, 28, FG)
            bar = Rectangle(width=n * unit, height=0.6, fill_color=col, fill_opacity=0.9, stroke_width=0)
            num = Mono(str(n), 32, col)
            rows.add(VGroup(lab, bar, num))
        for r in rows:
            r[0].move_to(LEFT * 3.2, aligned_edge=RIGHT)
            r[1].next_to(r[0], RIGHT, buff=0.3)
            r[2].next_to(r[1], RIGHT, buff=0.2)
        rows[1].shift(DOWN * 1.2)
        rows.move_to(DOWN * 0.2).shift(LEFT * 0.3)
        self.play(FadeIn(head), run_time=0.5)
        for r in rows:
            self.play(FadeIn(r[0]), GrowFromEdge(r[1], LEFT), FadeIn(r[2]), run_time=1.0)
        x3 = T("≈ 3× fewer steps", 34, GOLD, weight=BOLD).next_to(rows, DOWN, buff=0.8)
        self.play(FadeIn(x3, shift=UP * 0.2), run_time=0.6)

        self.cue(5)
        inst = T("both instant at 4,000,000", 26, MUTED).next_to(x3, DOWN, buff=0.3)
        self.play(FadeIn(inst), run_time=0.5)
        self.cue(6)
        lesson = T("Skip what you never need.", 44, EVEN, weight=BOLD)
        self.play(FadeOut(VGroup(head, rows, x3, inst)), run_time=0.5)
        self.play(Write(lesson), run_time=1.2)
        self.finish()


# ════════════════════════════════════════════════════════════════════════
class CodeWalk(V):
    START, END = 450, 514
    NARRATION = [
        'Let us read the fast version line by line.',
        'The comment on top is the rule we just proved: each even term is four times the '
        'previous even term, plus the one before that.',
        'The variables a and b hold two even terms in a row, starting with two and eight.',
        'The loop runs while a is at most four million, because the problem says not exceeding.',
        'Inside the loop, we add a to the total.',
        'Then both variables move one step at the same time.',
        'Python computes the whole right side first, so the new b uses the old values of a '
        'and b.',
        'When the loop ends, we print the total.',
    ]

    def construct(self):
        panel = CodePanel(FAST, font_size=27).move_to(UP * 0.7)
        title = T("Line by line", 34, EVEN, weight=BOLD).next_to(panel, UP, buff=0.25)
        self.play(FadeIn(title), FadeIn(panel.code, shift=UP * 0.2), run_time=0.7)
        note_pos = DOWN * 2.6

        def show(new, old=None, rt=0.5):
            new.move_to(note_pos)
            if old is None:
                self.play(FadeIn(new, shift=UP * 0.2), run_time=rt)
            else:
                self.play(FadeOut(old, shift=UP * 0.2), FadeIn(new, shift=UP * 0.2), run_time=rt)
            return new

        # the comment = the rule from EvenRecurrence
        self.cue(1)
        panel.highlight(self, 1, color=MUTED)
        rule = M(r"E_k", "=", r"4\,E_{k-1}", "+", r"E_{k-2}", size=52)
        rule[0].set_color(EVEN)
        rule[2].set_color(GOLD)
        chk = Mono("34 = 4·8 + 2", 28, MUTED)
        cur = show(VGroup(rule, chk).arrange(DOWN, buff=0.25))

        # a, b = 2, 8
        self.cue(2)
        panel.highlight(self, 2, color=EVEN)
        strip = NumberStrip(EVENS[:4], size=0.85, font_size=26, buff=0.15)
        for c in strip[:2]:
            c[0].set_fill(EVEN, 0.85).set_stroke(EVEN)
            c[1].set_color(BG)
        tags = VGroup(Mono("a", 28, EVEN).next_to(strip[0], DOWN, buff=0.15),
                      Mono("b", 28, EVEN).next_to(strip[1], DOWN, buff=0.15))
        cur = show(VGroup(strip, tags), cur)

        # while a <= 4_000_000
        self.cue(3)
        panel.highlight(self, 4, color=C3)
        n3 = VGroup(T("“not exceeding”  →  <=", 30),
                    Mono("4,000,000 itself would count", 26, MUTED)).arrange(DOWN, buff=0.25)
        cur = show(n3, cur)

        # total += a
        self.cue(4)
        panel.highlight(self, 5, color=GOOD)
        n4 = Mono("total = 2 + 8 + 34 + 144 + …", 30, GOOD)
        cur = show(n4, cur)

        # a, b = b, 4*b + a
        self.cue(5)
        panel.highlight(self, 6, color=GOLD)
        steps = VGroup(Mono("(a, b)", 28, MUTED), Mono("(2, 8)", 30, FG), Mono("→", 30, MUTED),
                       Mono("(8, 34)", 30, FG), Mono("→", 30, MUTED), Mono("(34, 144)", 30, FG)
                       ).arrange(RIGHT, buff=0.3)
        cur = show(steps, cur)

        # simultaneous assignment
        self.cue(6)
        good = VGroup(Mono("a, b = b, 4*b + a", 28, GOOD), T("✓ uses old a", 26, GOOD)).arrange(RIGHT, buff=0.4)
        bad = VGroup(Mono("a = b; b = 4*b + a", 28, BAD), T("✗ uses new a", 26, BAD)).arrange(RIGHT, buff=0.4)
        both = VGroup(good, bad).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        cur = show(both, cur)

        # print(total)
        self.cue(7)
        panel.highlight(self, 7, color=GOOD)
        res = Mono(fmt(ANSWER), 40, GOOD, weight=BOLD)
        cur = show(res, cur)
        self.play(Indicate(res, color=GOOD, scale_factor=1.15), run_time=0.8)
        self.finish()


# ════════════════════════════════════════════════════════════════════════
class Complexity(V):
    START, END = 514, 552
    NARRATION = [
        'How does this scale?',
        'The Fibonacci numbers grow by about one point six times at every step, so the number'
        ' of terms below n is only about the logarithm of n.',
        'That means both loops take O of log n time.',
        'The even version does a third of the steps, but it has the same big O.',
        'And both need only O of one memory.',
        'So if the big O is the same, why write the even version at all?',
        'Big O tells you how the work grows, not how much work there is.',
        'Here we take a third of the steps, and we never check a single number for evenness.',
        'And the idea behind it, jumping straight to the terms you need, is exactly what '
        'harder problems will ask of you.',
    ]

    def construct(self):
        title = T("Complexity", 40, FG, weight=BOLD).to_edge(UP, buff=0.9)
        self.play(FadeIn(title, shift=DOWN * 0.2), run_time=0.6)

        # growth -> number of terms ~ log n
        self.cue(1)
        grow = M(r"F_k \approx \varphi^{k}", r"\;\Rightarrow\;", r"k \approx \log_{\varphi} n",
                 size=50)
        grow[0].set_color(GOLD)
        grow[2].set_color(EVEN)
        steps = int(np.log(LIMIT) / np.log(PHI) + 0.5)
        ex = Mono(f"n = 4,000,000  →  {len(TERMS)} terms   (log_φ n ≈ {steps})", 26, MUTED)
        top = VGroup(grow, ex).arrange(DOWN, buff=0.35).move_to(UP * 0.3)
        self.play(Write(grow), run_time=1.4)
        self.play(FadeIn(ex), run_time=0.5)

        # table
        self.cue(2)
        self.play(FadeOut(top), run_time=0.4)
        rows = [("", "time", "memory"), ("all terms", "O(log n)", "O(1)"),
                ("even only", "O(log n)", "O(1)")]
        cells = VGroup()
        for r, row in enumerate(rows):
            for c, txt in enumerate(row):
                if r == 0:
                    m = T(txt, 30, MUTED)
                elif c == 0:
                    m = T(txt, 34, ODD if r == 1 else EVEN, weight=BOLD)
                else:
                    m = Mono(txt, 40, GOOD, weight=BOLD)
                m.move_to([-3.6 + c * 3.6, 1.2 - r * 1.35, 0])
                if r == 0 and c == 2:
                    # same baseline as "time": drop by the descender of "y"
                    m.align_to(cells[1], DOWN).shift(DOWN * (T("y", 30).height - T("x", 30).height))
                cells.add(m)
        lines = VGroup(Line([-5.4, 0.55, 0], [5.4, 0.55, 0], stroke_color=GRID, stroke_width=2),
                       Line([-5.4, -0.8, 0], [5.4, -0.8, 0], stroke_color=GRID, stroke_width=2))
        self.play(FadeIn(VGroup(*cells[:3])), Create(lines), run_time=0.6)
        self.play(LaggedStart(FadeIn(cells[3]), FadeIn(cells[4], scale=1.3),
                              FadeIn(cells[6]), FadeIn(cells[7], scale=1.3), lag_ratio=0.3),
                  run_time=1.2)

        # a third of the steps, same big O
        self.cue(3)
        foot = T(f"{len(TERMS)} steps  vs  {len(EVENS)} steps:  same O(log n)", 28, GOLD
                 ).next_to(lines, DOWN, buff=1.5)
        self.play(FadeIn(foot, shift=UP * 0.2), run_time=0.6)

        # memory
        self.cue(4)
        self.play(FadeIn(cells[5], scale=1.3), FadeIn(cells[8], scale=1.3), run_time=0.6)
        box = SurroundingRectangle(VGroup(cells[2], cells[5], cells[8]), buff=0.25,
                                   corner_radius=0.12, stroke_color=GOOD, stroke_width=3)
        self.play(Create(box), run_time=0.6)

        # same big O, so why bother?
        self.cue(5)
        self.play(FadeOut(VGroup(cells, lines, foot, box)), run_time=0.5)
        q = T("Same big O. So why bother?", 40, GOLD, weight=BOLD).move_to(UP * 1.6)
        self.play(FadeIn(q, shift=DOWN * 0.2), run_time=0.6)
        self.cue(6)
        grows = T("big O = how the work grows", 32, FG).next_to(q, DOWN, buff=0.8)
        howmuch = T("not how much work there is", 32, MUTED).next_to(grows, DOWN, buff=0.3)
        self.play(FadeIn(grows), run_time=0.5)
        self.play(FadeIn(howmuch), run_time=0.5)
        self.cue(7)
        self.play(FadeOut(VGroup(grows, howmuch)), run_time=0.4)
        unit = 0.28
        b1 = Rectangle(width=len(TERMS) * unit, height=0.5, fill_color=ODD, fill_opacity=0.8, stroke_width=0)
        b2 = Rectangle(width=len(EVENS) * unit, height=0.5, fill_color=EVEN, fill_opacity=0.8, stroke_width=0)
        l1 = Mono(f"{len(TERMS)} steps", 28, ODD)
        l2 = Mono(f"{len(EVENS)} steps, no % 2 checks", 28, EVEN)
        bars = VGroup(b1, b2).arrange(DOWN, buff=0.6, aligned_edge=LEFT).move_to(LEFT * 1.6 + DOWN * 0.2)
        l1.next_to(b1, RIGHT, buff=0.3); l2.next_to(b2, RIGHT, buff=0.3)
        self.play(GrowFromEdge(b1, LEFT), FadeIn(l1), run_time=0.8)
        self.play(GrowFromEdge(b2, LEFT), FadeIn(l2), run_time=0.8)
        self.cue(8)
        idea = T("the idea: jump straight to the terms you need", 30, EVEN, weight=BOLD
                 ).to_edge(DOWN, buff=1.0)
        self.play(FadeIn(idea, shift=UP * 0.2), run_time=0.6)
        self.finish()


class Outro(V):
    START, END = 552, 592
    NARRATION = [
        'Every third Fibonacci number is even, because odd and even follow a loop of length '
        'three.',
        'Next time, problem three: the largest prime factor of a twelve digit number.',
        'Your computer can find it in milliseconds, if you know where to stop looking.',
        'Subscribe, and I will see you in problem three.',
    ]

    def construct(self):
        cyc, nodes, arrows = parity_cycle(1.3)
        cyc.shift(LEFT * 3.5)
        line = T("odd, odd, even — a loop of length 3", 32, FG).next_to(cyc, RIGHT, buff=0.8)
        self.play(FadeIn(cyc), Write(line), run_time=1.4)

        self.cue(1)
        self.play(FadeOut(VGroup(cyc, line)), run_time=0.5)
        num = Mono("600,851,475,143", 64, GOLD, weight=BOLD)
        ask = M(r"= \;? \times \;? \times \cdots", size=56).next_to(num, DOWN, buff=0.4)
        nxt = T("Problem 3: largest prime factor", 32, MUTED).next_to(num, UP, buff=0.6)
        self.play(FadeIn(nxt), FadeIn(num, scale=1.2), run_time=1.0)
        self.play(Write(ask), run_time=0.8)
        self.cue(2)
        hint = T("What is the largest prime factor of this number?", 30, FG).next_to(ask, DOWN, buff=0.6)
        self.play(FadeIn(hint, shift=UP * 0.2), run_time=0.8)
        self.cue(3)
        self.play(FadeOut(VGroup(num, ask, nxt, hint)), run_time=0.5)
        card = end_card(3, "Largest prime factor")
        self.play(FadeIn(card, shift=UP * 0.3), run_time=1.0)
        self.finish()
        if os.environ.get("EULER_VOICE") == "1":
            self.wait(END_SCREEN_HOLD)   # room for YouTube end-screen elements
