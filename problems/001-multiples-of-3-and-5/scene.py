"""Project Euler #1 · Multiples of 3 and 5 · the Manim scenes of the video.

Eight scenes, in video order:
  HookRace · ProblemCard · BruteForce · GaussPairs · ScaleUp
  VennOverlap · FastCode · Outro
NARRATION lists are the script, sentence by sentence; animation cues are
derived from them (see euler_style.EulerScene). Audio is not included.

Render one scene (from the repository root):
  manim -pql problems/001-multiples-of-3-and-5/scene.py GaussPairs
Render all eight (480p preview / 1080p60):
  manim -ql -a problems/001-multiples-of-3-and-5/scene.py
  manim -qh -a problems/001-multiples-of-3-and-5/scene.py
Set EULER_VOICE=1 to use the exact timing of the published video
(voice_times.json).
"""
import os
import sys
from pathlib import Path

# make the shared euler_style package (repository root) importable
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from euler_style import *  # noqa: E402,F403

P = 1  # problem number
END_SCREEN_HOLD = 16   # s of end card after the last word (YouTube end screen: 5-20 s)


def S(k, n):
    m = (n - 1) // k
    return k * m * (m + 1) // 2


ANSWER = S(3, 1000) + S(5, 1000) - S(15, 1000)          # 233168
BIG_N = 10 ** 18
BIG_ANSWER = S(3, BIG_N) + S(5, BIG_N) - S(15, BIG_N)

# Per-iteration cost of the Python loop: ~100 ns, i.e. ~10 million iterations
# per second, measured with `python brute.py --measure` on a desktop PC.
# Re-measure on your machine and change it if you like.
LOOP_NS = 100
FORMULA_SEC = 1e-6                                       # rough estimate, ~1 µs


def loop_sec(n):
    return n * LOOP_NS * 1e-9


def color_of(n):
    if n % 15 == 0:
        return C15
    if n % 3 == 0:
        return C3
    if n % 5 == 0:
        return C5
    return None


# ════════════════════════════════════════════════════════════════════════
class HookRace(EulerScene):
    PROBLEM, START, END = P, 0, 20
    NARRATION = [
        "Here is a simple question.",
        "Add up every number below one thousand that is a multiple of three or five.",
        "A computer can do that in a blink.",
        "But what if I ask for every number below one quintillion?",
        "Your loop would run for thousands of years.",
        "Today, we will solve it in one line, using a trick a ten year old "
        "figured out more than two hundred years ago.",
    ]

    def construct(self):
        q = T("Sum of all multiples of 3 or 5 below N", 36,
              t2c={"3": C3, "5": C5}).to_edge(UP, buff=0.9)
        n_lab = VGroup(T("N =", 40, MUTED), Mono("1,000", 44, GOLD)).arrange(RIGHT, buff=0.25)
        n_lab.next_to(q, DOWN, buff=0.4)
        self.play(FadeIn(q, shift=DOWN * 0.2), run_time=0.8)

        def lane(name, color):
            tag = T(name, 28, color, weight=BOLD)
            track = RoundedRectangle(corner_radius=0.15, width=9, height=0.55,
                                     fill_color=PANEL, fill_opacity=1,
                                     stroke_color=GRID, stroke_width=2)
            fill = Rectangle(width=0.01, height=0.47, fill_color=color,
                             fill_opacity=0.85, stroke_width=0)
            fill.move_to(track.get_left(), aligned_edge=LEFT)
            tag.next_to(track, LEFT, buff=0.4)
            return VGroup(tag, track, fill)

        loop = lane("LOOP", BAD)
        form = lane("FORMULA", GOOD)
        lanes = VGroup(loop, form).arrange(DOWN, buff=0.9).shift(DOWN * 0.6 + RIGHT * 0.8)
        for l in lanes:
            l[0].align_to(lanes[0][0], RIGHT)

        def fill_to(lane_, frac, rt=0.4, **kw):
            tr, fl = lane_[1], lane_[2]
            tgt = fl.copy().stretch_to_fit_width(max(0.01, (tr.width - 0.08) * frac))
            tgt.move_to(tr.get_left() + RIGHT * 0.04, aligned_edge=LEFT)
            return Transform(fl, tgt, run_time=rt, **kw)

        self.cue(1)
        self.play(FadeIn(n_lab), FadeIn(lanes), run_time=0.8)
        self.cue(2)
        self.play(fill_to(loop, 1), fill_to(form, 1), run_time=0.5)
        res = Mono(fmt(ANSWER), 30, GOOD)
        res.next_to(form[1], DOWN, buff=0.2)
        done = Mono("done", 24, GOOD).next_to(loop[1], DOWN, buff=0.2)
        self.play(FadeIn(res), FadeIn(done), run_time=0.4)

        # N -> one quintillion
        self.cue(3)
        big = Mono("1,000,000,000,000,000,000", 44, GOLD)
        big.next_to(n_lab[0], RIGHT, buff=0.25)
        dx = -VGroup(n_lab[0], big).get_center()[0]
        big.shift(RIGHT * dx)
        self.play(Transform(n_lab[1], big), n_lab[0].animate.shift(RIGHT * dx),
                  fill_to(loop, 0), fill_to(form, 0),
                  FadeOut(res), FadeOut(done), run_time=0.8)
        n_lab.generate_target()

        # loop crawls; counter ticks
        iters = ValueTracker(0)
        counter = always_redraw(lambda: Mono(
            f"iterations: {int(iters.get_value()):,}", 22, BAD).next_to(loop[1], DOWN, buff=0.2))
        self.add(counter)
        self.play(fill_to(form, 1, rt=0.3))
        big_res = Mono(fmt(BIG_ANSWER), 26, GOOD)
        if big_res.width > form[1].width:
            big_res.scale_to_fit_width(form[1].width)
        big_res.next_to(form[1], DOWN, buff=0.2)
        self.play(FadeIn(big_res, shift=UP * 0.1), run_time=0.4)
        self.play(iters.animate.set_value(48_000_000), rate_func=linear,
                  run_time=max(0.5, self.cues[4] - self.now()))

        self.cue(4)
        eta = T(f"time left: {human_time(loop_sec(BIG_N))}", 30, BAD, weight=BOLD)
        eta.next_to(loop[1], UP, buff=0.2).align_to(loop[1], RIGHT)
        self.play(FadeIn(eta, scale=1.2),
                  iters.animate.set_value(96_000_000), rate_func=linear, run_time=2)

        self.cue(5)
        self.play(iters.animate.set_value(150_000_000), rate_func=linear,
                  run_time=1.0)
        self.remove(counter)
        stuff = VGroup(q, n_lab, lanes, big_res, eta)
        one = M(r"S(3)+S(5)-S(15)", size=64, color=GOOD)
        one[0][0:4].set_color(C3)
        one[0][5:9].set_color(C5)
        one[0][10:].set_color(C15)
        sub = T("one line · a 10-year-old's trick", 30, MUTED).next_to(one, DOWN, buff=0.4)
        self.play(FadeOut(stuff), run_time=0.6)
        self.play(Write(one), FadeIn(sub, shift=UP * 0.2), run_time=1.2)
        self.finish()


# ════════════════════════════════════════════════════════════════════════
class ProblemCard(EulerScene):
    PROBLEM, START, END = P, 20, 60
    NARRATION = [
        "This is Project Euler, problem one.",
        "Take the natural numbers below ten.",
        "The multiples of three or five are three, five, six, and nine.",
        "They add up to twenty three.",
        "Now do the same for every number below one thousand.",
    ]

    def construct(self):
        self.remove(self.badge)
        play_intro(self, P, "Multiples of 3 and 5", hold=0.5)
        self.add_foreground_mobject(self.badge)
        card = problem_card(P, "Multiples of 3 and 5", [
            "Find the sum of all the multiples of 3 or 5 below 1000.",
        ], t2c={"3": C3, " 5": C5})
        card.scale(0.9).to_edge(UP, buff=0.8)
        self.play(FadeIn(card, shift=DOWN * 0.3), run_time=0.8)

        self.cue(1)
        strip = NumberStrip(range(1, 10), size=0.85, font_size=34).shift(DOWN * 0.4)
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in strip],
                              lag_ratio=0.1), run_time=1.2)

        self.cue(2)
        picks = [3, 5, 6, 9]
        for n in picks:
            self.play(strip.paint(n, color_of(n)), run_time=0.45)

        self.cue(3)
        copies = VGroup(*[strip.cell(n)[1].copy() for n in picks])
        eq = M("3", "+", "5", "+", "6", "+", "9", "=", "23", size=60)
        for i, col in zip([0, 2, 4, 6], [C3, C5, C3, C3]):
            eq[i].set_color(col)
        eq[-1].set_color(GOLD)
        eq.next_to(strip, DOWN, buff=0.8)
        self.play(*[ReplacementTransform(c, eq[i]) for c, i in zip(copies, [0, 2, 4, 6])],
                  FadeIn(VGroup(eq[1], eq[3], eq[5])), run_time=1.0)
        self.play(Write(eq[7:]), run_time=0.6)
        self.play(Indicate(eq[-1], color=GOLD), run_time=0.8)

        # widen the view: 1..20, then "... 999"
        self.cue(4)
        wide = NumberStrip(list(range(1, 21)) + [None, 999], size=0.5, font_size=20)
        wide.shift(DOWN * 0.4)
        self.play(FadeOut(eq), ReplacementTransform(strip, wide[:9]),
                  FadeIn(wide[9:]), run_time=1.0)
        anims = [wide.paint(n, color_of(n)) for n in list(range(1, 21)) + [999]
                 if color_of(n)]
        self.play(LaggedStart(*anims, lag_ratio=0.12), run_time=2.0)
        legend = VGroup(
            VGroup(Square(0.25, fill_color=C3, fill_opacity=1, stroke_width=0), T("× 3", 24)),
            VGroup(Square(0.25, fill_color=C5, fill_opacity=1, stroke_width=0), T("× 5", 24)),
            VGroup(Square(0.25, fill_color=C15, fill_opacity=1, stroke_width=0), T("both", 24)),
        )
        for g in legend:
            g.arrange(RIGHT, buff=0.15)
        legend.arrange(RIGHT, buff=0.6).next_to(wide, DOWN, buff=0.6)
        ask = M(r"\text{sum} = \;?", size=64, color=GOLD).next_to(legend, DOWN, buff=0.5)
        self.play(FadeIn(legend), Write(ask), run_time=1.0)
        self.finish()


# ════════════════════════════════════════════════════════════════════════
BRUTE = '''
# Brute force: one step per number
total = 0
for x in range(1, 1000):
    if x % 3 == 0 or x % 5 == 0:
        total += x
print(total)
'''


class BruteForce(EulerScene):
    PROBLEM, START, END = P, 60, 150
    NARRATION = [
        "The obvious way is a loop.",
        "Go through every number from one to nine hundred ninety nine.",
        "If it divides evenly by three, or by five, add it to the total.",
        "That is five lines of Python, and it gives two hundred thirty three thousand, "
        "one hundred sixty eight.",
        "Problem solved?",
        "Not quite.",
        "This loop does one step per number.",
        "One thousand numbers, one thousand steps.",
        "One quintillion numbers, one quintillion steps.",
        "We need a way to skip the counting entirely.",
    ]

    def construct(self):
        panel = CodePanel(BRUTE, font_size=24)
        panel.to_edge(LEFT, buff=0.6).shift(DOWN * 0.1)
        title = T("Brute force", 34, BAD, weight=BOLD).next_to(panel, UP, buff=0.35).align_to(panel, LEFT)
        self.play(FadeIn(title), run_time=0.5)
        panel.type_in(self, max_time=self.cues[1] - 1.2)

        # tracer panel
        self.cue(1)
        x_val = ValueTracker(1)
        total = ValueTracker(0)
        tr_box = output_box("state", width=4.6, height=3.2).to_edge(RIGHT, buff=0.6).shift(DOWN * 0.1)

        def state():
            x = int(x_val.get_value())
            hit = x % 3 == 0 or x % 5 == 0
            col = color_of(x) or MUTED
            rows = VGroup(
                VGroup(Mono("x     =", 26, MUTED), Mono(f"{x}", 30, col)).arrange(RIGHT, buff=0.25),
                VGroup(Mono("hit?  =", 26, MUTED), Mono(str(hit), 30, GOOD if hit else BAD)).arrange(RIGHT, buff=0.25),
                VGroup(Mono("total =", 26, MUTED), Mono(f"{int(total.get_value()):,}", 30, GOLD)).arrange(RIGHT, buff=0.25),
            ).arrange(DOWN, aligned_edge=LEFT, buff=0.35)
            return rows.move_to(tr_box[0]).shift(DOWN * 0.1)

        st = always_redraw(state)
        self.play(FadeIn(tr_box), FadeIn(st), run_time=0.5)
        panel.highlight(self, 3)

        def step_to(x, rt):
            new_total = sum(v for v in range(1, x + 1) if v % 3 == 0 or v % 5 == 0)
            self.play(x_val.animate.set_value(x), total.animate.set_value(new_total),
                      run_time=rt, rate_func=linear)

        for x in range(2, 6):
            panel.highlight(self, 4, run_time=0.14)
            if x in (3, 5):
                panel.highlight(self, 5, run_time=0.14)
            step_to(x, 0.22)
            panel.highlight(self, 3, run_time=0.12)

        self.cue(2)
        panel.highlight(self, 4, 5, color=C3)
        step_to(30, 1.6)

        self.cue(3)
        panel.highlight(self, 3, 5, color=MUTED)
        step_to(999, 1.2)
        panel.highlight(self, 6, color=GOOD)
        out = output_box("output", width=4.6, height=1.1).next_to(tr_box, DOWN, buff=0.4)
        out_val = Mono(fmt(ANSWER), 40, GOOD).move_to(out[0])
        self.play(FadeIn(out), Write(out_val), run_time=0.8)
        five = Brace(panel.code.background, DOWN, color=MUTED)
        five_t = T("5 lines of Python", 24, MUTED).next_to(five, DOWN, buff=0.1)
        self.play(GrowFromCenter(five), FadeIn(five_t), run_time=0.6)

        self.cue(4)
        check = T("solved?", 34, GOLD).next_to(out, DOWN, buff=0.4)
        self.play(FadeIn(check, shift=UP * 0.2), run_time=0.4)
        self.cue(5)
        self.play(check.animate.set_color(BAD), Wiggle(check), run_time=0.8)

        # cost: one step per number
        self.cue(6)
        self.remove(st)
        clear = VGroup(panel, title, tr_box, out, out_val, five, five_t, check)
        if panel.hl is not None:
            clear.add(panel.hl)
        self.play(FadeOut(clear), run_time=0.6)
        law = M(r"\text{steps} = N", size=72).to_edge(UP, buff=1.0)
        law[0][-1].set_color(GOLD)
        self.play(Write(law), run_time=1.0)

        rows = VGroup()
        for n_txt, steps in [("N = 1,000", "1,000 steps"),
                             ("N = 1,000,000,000,000,000,000", "1,000,000,000,000,000,000 steps")]:
            r = VGroup(Mono(n_txt, 28, GOLD), Mono("→", 28, MUTED), Mono(steps, 28, BAD))
            r.arrange(RIGHT, buff=0.3)
            rows.add(r)
        rows.arrange(DOWN, buff=0.8, aligned_edge=LEFT)
        if rows.width > 13:
            rows.scale_to_fit_width(13)
        rows.next_to(law, DOWN, buff=1.0)

        self.cue(7)
        self.play(FadeIn(rows[0], shift=RIGHT * 0.3), run_time=0.8)
        self.cue(8)
        self.play(FadeIn(rows[1], shift=RIGHT * 0.3), run_time=0.8)
        self.play(Indicate(rows[1][2], color=BAD), run_time=1.0)

        self.cue(9)
        skip = T("Skip the counting.", 52, GOOD, weight=BOLD).to_edge(DOWN, buff=1.0)
        cross = Cross(law, stroke_color=BAD, stroke_width=6)
        self.play(Create(cross), FadeIn(skip, shift=UP * 0.3), run_time=1.0)
        self.finish()


# ════════════════════════════════════════════════════════════════════════
class GaussPairs(EulerScene):
    PROBLEM, START, END = P, 150, 270
    NARRATION = [
        "The story goes that a young Carl Friedrich Gauss was asked to add the "
        "numbers from one to one hundred.",
        "He did not add them one by one.",
        "He wrote the list forward, and then backward underneath.",
        "One plus one hundred is one hundred one.",
        "Two plus ninety nine is one hundred one.",
        "Every pair is one hundred one, and there are one hundred pairs.",
        "But we counted every number twice, so we divide by two.",
        "The answer is five thousand fifty.",
        "In general, the sum from one to n is n times n plus one, divided by two.",
    ]

    def construct(self):
        head = M(r"1+2+3+\dots+100 = \;?", size=60).to_edge(UP, buff=0.9)
        who = T("Carl Friedrich Gauss, age ~10", 26, MUTED).next_to(head, DOWN, buff=0.3)
        self.play(Write(head), run_time=1.5)
        self.play(FadeIn(who), run_time=0.6)

        # "not one by one": a running sum flickers, then gets crossed out
        self.cue(1)
        run = ValueTracker(0)
        naive = always_redraw(lambda: Mono(
            f"1 + 2 + … = {int(run.get_value() * (run.get_value() + 1) / 2):,}", 32, MUTED
        ).move_to(DOWN * 0.3))
        self.add(naive)
        self.play(run.animate.set_value(17), run_time=0.9, rate_func=linear)
        cross = Cross(naive, stroke_color=BAD, stroke_width=5)
        self.add(cross)
        self.wait(0.15)
        naive.clear_updaters()
        self.play(FadeOut(naive), FadeOut(cross), FadeOut(who), run_time=0.5)

        # forward and backward rows (readable: 1 2 3 4 … 97 98 99 100)
        self.cue(2)
        fwd_n = [1, 2, 3, 4, None, 97, 98, 99, 100]
        bwd_n = [100, 99, 98, 97, None, 4, 3, 2, 1]
        fwd = NumberStrip(fwd_n, size=0.95, font_size=30, buff=0.15).shift(UP * 1.0)
        bwd = NumberStrip(bwd_n, size=0.95, font_size=30, buff=0.15).next_to(fwd, DOWN, buff=0.25)
        for c in fwd:
            if c.n:
                c[0].set_stroke(C3)
        for c in bwd:
            if c.n:
                c[0].set_stroke(C5)
        self.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.2) for c in fwd], lag_ratio=0.12), run_time=1.6)
        ghost = fwd.copy()
        self.play(ghost.animate.next_to(fwd, DOWN, buff=0.25), run_time=0.8)
        # reverse: each cell flies to its mirrored slot
        self.play(*[ReplacementTransform(ghost[i], bwd[len(bwd) - 1 - i]) for i in range(len(bwd))],
                  path_arc=PI / 3, run_time=1.6)

        sums = VGroup()
        for a, b in zip(fwd, bwd):
            if a.n is None:
                s = T("…", 30, MUTED)
            else:
                s = Mono("101", 26, GOLD)
            s.next_to(b, DOWN, buff=0.35).set_x(a.get_x())
            sums.add(s)
        line = Line(bwd.get_corner(DL) + DOWN * 0.12, bwd.get_corner(DR) + DOWN * 0.12,
                    stroke_color=MUTED, stroke_width=2)

        def col_box(i):
            return SurroundingRectangle(VGroup(fwd[i], bwd[i], sums[i]), buff=0.08,
                                        corner_radius=0.1, stroke_color=GOLD, stroke_width=3)

        self.cue(3)
        self.play(Create(line), run_time=0.4)
        box = col_box(0)
        self.play(Create(box), FadeIn(sums[0], shift=UP * 0.2), run_time=0.8)
        self.cue(4)
        self.play(Transform(box, col_box(1)), FadeIn(sums[1], shift=UP * 0.2), run_time=0.8)

        self.cue(5)
        rest = [i for i in range(2, len(sums)) if i != 1]
        self.play(FadeOut(box), LaggedStart(*[FadeIn(sums[i], shift=UP * 0.2) for i in rest],
                                            lag_ratio=0.15), run_time=1.6)
        count = Brace(VGroup(fwd, bwd, sums), DOWN, color=MUTED)
        count_t = T("100 pairs", 28, FG).next_to(count, DOWN, buff=0.15)
        self.play(GrowFromCenter(count), FadeIn(count_t), run_time=0.8)
        prod = M(r"100 \times 101", size=60).next_to(count_t, DOWN, buff=0.4)
        self.play(Write(prod), run_time=0.8)

        self.cue(6)
        twice = T("every number appears twice", 28, C15).next_to(VGroup(fwd, bwd), RIGHT, buff=0.3)
        if twice.get_right()[0] > 7:
            twice.next_to(head, DOWN, buff=0.25)
        self.play(FadeIn(twice), Indicate(fwd, color=C3), Indicate(bwd, color=C5), run_time=1.4)
        half = M(r"\frac{100 \times 101}{2}", size=60).next_to(count_t, DOWN, buff=0.3)
        self.play(TransformMatchingShapes(prod, half), run_time=1.0)

        self.cue(7)
        ans = M(r"\frac{100 \times 101}{2} = 5050", size=60).next_to(count_t, DOWN, buff=0.3)
        ans[0][-4:].set_color(GOLD)
        self.play(TransformMatchingShapes(half, ans), run_time=0.8)
        self.play(Circumscribe(ans[0][-4:], color=GOLD), run_time=1.0)

        # general formula + dot proof (n = 10, readable)
        self.cue(8)
        self.play(FadeOut(VGroup(fwd, bwd, sums, line, count, count_t, twice, head)),
                  ans.animate.scale(0.7).to_corner(UR, buff=0.6), run_time=0.8)
        n = 10
        r = 0.13
        gap = 0.36
        stair = VGroup(*[Dot([j * gap, -i * gap, 0], radius=r, color=C3)
                         for i in range(n) for j in range(i + 1)])
        stair2 = VGroup(*[Dot([j * gap, -i * gap, 0], radius=r, color=C5)
                          for i in range(n) for j in range(i + 1, n + 1)])
        VGroup(stair, stair2).move_to(LEFT * 4.2 + DOWN * 0.3)
        self.play(LaggedStart(*[GrowFromCenter(d) for d in stair], lag_ratio=0.01), run_time=1.4)
        flipped = stair.copy().set_color(C5).rotate(PI).move_to(stair2)
        self.play(TransformFromCopy(stair, flipped), path_arc=PI, run_time=1.4)
        grid = VGroup(stair, flipped)
        b1 = Brace(grid, DOWN, color=MUTED)
        b1t = M("n+1", size=40).next_to(b1, DOWN, buff=0.1)
        b2 = Brace(grid, LEFT, color=MUTED)
        b2t = M("n", size=40).next_to(b2, LEFT, buff=0.1)
        self.play(GrowFromCenter(b1), GrowFromCenter(b2), Write(b1t), Write(b2t), run_time=1.0)
        formula = M(r"1+2+\dots+n", "=", r"\frac{n(n+1)}{2}", size=60)
        formula.next_to(grid, RIGHT, buff=1.0).shift(UP * 0.2)
        if formula.get_right()[0] > 6.6:
            formula.scale_to_fit_width(6.6 - formula.get_left()[0])
        formula[2].set_color(GOLD)
        self.play(Write(formula), run_time=1.4)
        frame = SurroundingRectangle(formula, buff=0.25, corner_radius=0.15,
                                     stroke_color=GOLD, stroke_width=3)
        self.play(Create(frame), run_time=0.8)
        self.finish()


# ════════════════════════════════════════════════════════════════════════
class ScaleUp(EulerScene):
    PROBLEM, START, END = P, 270, 360
    NARRATION = [
        "Now the multiples of three.",
        "Three, six, nine, all the way to nine hundred ninety nine.",
        "Pull out the three, and you get three times the sum of one, two, three, "
        "up to three hundred thirty three.",
        "That is a Gauss sum.",
        "Three times three hundred thirty three times three hundred thirty four, "
        "over two, gives one hundred sixty six thousand, eight hundred thirty three.",
        "Do the same for five.",
        "The largest multiple below one thousand is nine hundred ninety five, "
        "which is five times one hundred ninety nine.",
        "That sum is ninety nine thousand, five hundred.",
    ]

    def multiples_block(self, k, color, last_m, y):
        mult = [k, 2 * k, 3 * k, 4 * k, None, (last_m - 1) * k, last_m * k]
        base = [1, 2, 3, 4, None, last_m - 1, last_m]
        strip = NumberStrip(mult, size=0.95, font_size=30, buff=0.15)
        for c in strip:
            if c.n:
                c[0].set_fill(color, 0.85).set_stroke(color)
                c[1].set_color(BG)
        strip.move_to([0.8, y, 0])
        base_strip = NumberStrip(base, size=0.95, font_size=30, buff=0.15).move_to(strip)
        for c in base_strip:
            if c.n:
                c[0].set_stroke(color)
        return strip, base_strip

    def construct(self):
        title = T("Multiples of 3", 40, C3, weight=BOLD).to_edge(UP, buff=0.8)
        self.play(FadeIn(title, shift=DOWN * 0.2), run_time=0.6)

        self.cue(1)
        m3 = (1000 - 1) // 3   # 333
        strip, base = self.multiples_block(3, C3, m3, 1.2)
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in strip], lag_ratio=0.15),
                  run_time=1.8)

        self.cue(2)
        factor = M(r"3\,\times", size=60, color=C3).next_to(base, LEFT, buff=0.35)
        self.play(*[ReplacementTransform(a, b) for a, b in zip(strip, base)],
                  FadeIn(factor, shift=RIGHT * 0.4), run_time=1.4)
        br = Brace(base, DOWN, color=MUTED)
        br_t = M(r"333 \text{ terms}", size=36, color=MUTED).next_to(br, DOWN, buff=0.1)
        self.play(GrowFromCenter(br), FadeIn(br_t), run_time=0.8)

        self.cue(3)
        tag = T("Gauss sum!", 30, GOLD).next_to(base, UP, buff=0.3)
        self.play(FadeIn(tag, scale=1.3), Indicate(base, color=GOLD), run_time=1.0)

        self.cue(4)
        eq3 = M(r"3 \cdot \frac{333 \cdot 334}{2}", "=", r"166{,}833", size=56)
        eq3.next_to(br_t, DOWN, buff=0.6)
        eq3[0].set_color(C3)
        eq3[2].set_color(GOLD)
        self.play(Write(eq3[0]), run_time=1.6)
        self.play(Write(eq3[1:]), run_time=1.2)
        chip3 = M(r"S(3) = 166{,}833", size=40, color=C3)
        chip3.to_corner(UR, buff=0.5).shift(DOWN * 0.2)
        self.play(ReplacementTransform(eq3, chip3),
                  FadeOut(VGroup(base, factor, br, br_t, tag)), run_time=1.0)

        # multiples of five
        self.cue(5)
        title5 = T("Multiples of 5", 40, C5, weight=BOLD).move_to(title)
        self.play(Transform(title, title5), run_time=0.6)
        m5 = (1000 - 1) // 5   # 199
        strip5, base5 = self.multiples_block(5, C5, m5, 1.2)
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in strip5], lag_ratio=0.15),
                  run_time=1.6)

        self.cue(6)
        last = strip5[-1]
        self.play(Circumscribe(last, color=GOLD), run_time=1.0)
        note = M(r"995 = 5 \times 199", size=44).next_to(strip5, DOWN, buff=0.6)
        note[0][4].set_color(C5)
        self.play(Write(note), run_time=1.0)
        factor5 = M(r"5\,\times", size=60, color=C5).next_to(base5, LEFT, buff=0.35)
        self.play(*[ReplacementTransform(a, b) for a, b in zip(strip5, base5)],
                  FadeIn(factor5, shift=RIGHT * 0.4), run_time=1.4)

        self.cue(7)
        eq5 = M(r"5 \cdot \frac{199 \cdot 200}{2}", "=", r"99{,}500", size=56)
        eq5.next_to(note, DOWN, buff=0.5)
        eq5[0].set_color(C5)
        eq5[2].set_color(GOLD)
        self.play(Write(eq5), run_time=1.6)
        chip5 = M(r"S(5) = 99{,}500", size=40, color=C5).next_to(chip3, DOWN, buff=0.25).align_to(chip3, RIGHT)
        self.play(ReplacementTransform(eq5, chip5),
                  FadeOut(VGroup(base5, factor5, note, title)), run_time=1.0)

        general = M(r"S(k) = k \cdot \frac{m(m+1)}{2}", size=64)
        where = M(r"m = \left\lfloor \frac{n-1}{k} \right\rfloor", size=48, color=MUTED)
        VGroup(general, where).arrange(DOWN, buff=0.5).move_to(LEFT * 1.0)
        self.play(Write(general), run_time=1.4)
        self.play(FadeIn(where, shift=UP * 0.2), run_time=0.8)
        self.finish()


# ════════════════════════════════════════════════════════════════════════
class VennOverlap(EulerScene):
    PROBLEM, START, END = P, 360, 435
    NARRATION = [
        "But wait.",
        "Fifteen is a multiple of three, and also of five.",
        "We added it twice.",
        "So did thirty, forty five, and every multiple of fifteen.",
        "This is the principle of inclusion and exclusion: add both groups, "
        "then subtract the overlap once.",
        "The multiples of fifteen add up to thirty three thousand, one hundred sixty five.",
        "So the answer is one hundred sixty six thousand, eight hundred thirty three, "
        "plus ninety nine thousand, five hundred, minus thirty three thousand, "
        "one hundred sixty five.",
        "That is two hundred thirty three thousand, one hundred sixty eight.",
        "Same as the loop.",
    ]

    def construct(self):
        A = Circle(radius=2.3, stroke_color=C3, stroke_width=4, fill_color=C3, fill_opacity=0.12)
        B = Circle(radius=2.3, stroke_color=C5, stroke_width=4, fill_color=C5, fill_opacity=0.12)
        A.shift(LEFT * 1.35)
        B.shift(RIGHT * 1.35)
        venn = VGroup(A, B).shift(UP * 0.5)
        la = T("multiples of 3", 26, C3).next_to(A, UP, buff=0.15).shift(LEFT * 0.6)
        lb = T("multiples of 5", 26, C5).next_to(B, UP, buff=0.15).shift(RIGHT * 0.6)
        wait = T("But wait…", 44, GOLD, weight=BOLD).move_to(UP * 3.2)
        self.play(FadeIn(wait, scale=1.2), run_time=0.4)
        self.play(FadeOut(wait), DrawBorderThenFill(A), DrawBorderThenFill(B),
                  FadeIn(la), FadeIn(lb), run_time=0.8)

        def place(nums, center, color, dx=0.75, dy=0.6, cols=2):
            g = VGroup()
            for i, n in enumerate(nums):
                t = Mono(str(n), 26, color)
                t.move_to(center + RIGHT * ((i % cols) - (cols - 1) / 2) * dx + DOWN * (i // cols) * dy)
                g.add(t)
            return g

        left_n = place([3, 6, 9, 12, 18, 21], A.get_center() + LEFT * 0.75 + UP * 0.6, C3)
        right_n = place([5, 10, 20, 25, 35, 40], B.get_center() + RIGHT * 0.75 + UP * 0.6, C5)
        mid_n = place([15, 30, 45], venn.get_center() + UP * 0.6, C15, cols=1, dy=0.62)
        self.play(LaggedStart(*[FadeIn(t) for t in left_n], lag_ratio=0.1),
                  LaggedStart(*[FadeIn(t) for t in right_n], lag_ratio=0.1), run_time=0.8)

        self.cue(1)
        fifteen = mid_n[0]
        f_from_a = fifteen.copy().set_color(C3).move_to(A.get_center() + LEFT * 0.9 + DOWN * 1.4)
        f_from_b = fifteen.copy().set_color(C5).move_to(B.get_center() + RIGHT * 0.9 + DOWN * 1.4)
        self.play(FadeIn(f_from_a), FadeIn(f_from_b), run_time=0.6)
        self.play(f_from_a.animate.move_to(fifteen), f_from_b.animate.move_to(fifteen),
                  run_time=1.2)
        self.remove(f_from_a, f_from_b)
        self.add(fifteen)

        self.cue(2)
        twice = Mono("×2", 26, BAD).next_to(fifteen, RIGHT, buff=0.12)
        self.play(FadeIn(twice, scale=1.5), Flash(fifteen, color=C15), run_time=0.8)

        self.cue(3)
        self.play(LaggedStart(*[FadeIn(t, shift=DOWN * 0.2) for t in mid_n[1:]], lag_ratio=0.3),
                  run_time=1.0)
        lens = Intersection(A, B, fill_color=C15, fill_opacity=0.35, stroke_color=C15, stroke_width=3)
        self.play(FadeIn(lens), run_time=0.8)
        dots = Mono("…", 26, C15).next_to(mid_n, DOWN, buff=0.15)
        self.play(FadeIn(dots), run_time=0.4)

        self.cue(4)
        ie = M(r"S(3)", "+", r"S(5)", "-", r"S(15)", size=60)
        ie[0].set_color(C3)
        ie[2].set_color(C5)
        ie[4].set_color(C15)
        ie.to_edge(DOWN, buff=0.8)
        tag = T("inclusion–exclusion", 28, MUTED).next_to(ie, UP, buff=0.25)
        self.play(FadeIn(tag), Write(ie[:3]), run_time=1.4)
        self.play(Write(ie[3:]), Indicate(lens, color=C15), run_time=1.2)

        self.cue(5)
        s15 = M(r"S(15) = 15 \cdot \frac{66 \cdot 67}{2} = 33{,}165", size=44, color=C15)
        s15.next_to(tag, UP, buff=0.3)
        self.play(FadeOut(twice), Write(s15), run_time=1.6)

        self.cue(6)
        venn_all = VGroup(A, B, la, lb, left_n, right_n, mid_n, lens, dots)
        self.play(FadeOut(venn_all), FadeOut(s15), FadeOut(tag),
                  ie.animate.move_to(UP * 1.6), run_time=1.0)
        nums = M(r"166{,}833", "+", r"99{,}500", "-", r"33{,}165", size=60)
        nums[0].set_color(C3)
        nums[2].set_color(C5)
        nums[4].set_color(C15)
        nums.next_to(ie, DOWN, buff=0.6)
        self.play(TransformFromCopy(ie[0], nums[0]), run_time=1.0)
        for i in (2, 4):
            self.play(TransformFromCopy(ie[i], nums[i]), FadeIn(nums[i - 1]), run_time=1.0)

        self.cue(7)
        res = M("=", r"233{,}168", size=72).next_to(nums, DOWN, buff=0.5)
        res[1].set_color(GOLD)
        self.play(Write(res), run_time=1.2)
        self.play(Circumscribe(res[1], color=GOLD), run_time=1.0)

        self.cue(8)
        same = VGroup(T("loop:", 30, MUTED), Mono(fmt(ANSWER), 32, FG),
                      T("✓", 40, GOOD, weight=BOLD)).arrange(RIGHT, buff=0.3)
        same.next_to(res, DOWN, buff=0.5)
        self.play(FadeIn(same, shift=UP * 0.2), run_time=0.8)
        self.finish()


# ════════════════════════════════════════════════════════════════════════
FAST = '''
# Closed form: constant time
def S(k, n):
    m = (n - 1) // k
    return k * m * (m + 1) // 2

print(S(3, 1000) + S(5, 1000) - S(15, 1000))
'''


class FastCode(EulerScene):
    PROBLEM, START, END = P, 435, 495
    NARRATION = [
        "In code, we write one small function.",
        "It takes a step size k and a limit n, counts how many multiples there are, "
        "and returns k times m times m plus one, over two.",
        "Then the answer is the function for three, plus the function for five, "
        "minus the function for fifteen.",
        "Let us race them.",
        "Below one thousand, both are instant.",
        "Below one billion, the loop takes about a minute.",
        "Below one quintillion, the loop would need thousands of years.",
        "The formula? Still instant.",
    ]

    def construct(self):
        panel = CodePanel(FAST, font_size=26).move_to(UP * 0.3)
        title = T("Closed form", 34, GOOD, weight=BOLD).next_to(panel, UP, buff=0.35).align_to(panel, LEFT)
        self.play(FadeIn(title), run_time=0.5)
        panel.type_in(self, max_time=self.cues[1] - 1.0)

        self.cue(1)
        panel.highlight(self, 2)
        self.wait(1.2)
        panel.highlight(self, 3, color=C3)
        self.wait(1.6)
        panel.highlight(self, 4, color=GOLD)

        self.cue(2)
        panel.highlight(self, 6, color=GOOD)
        out = output_box("output", width=3.6).next_to(panel, RIGHT, buff=0.4)
        if out.get_right()[0] > 7:
            out.next_to(panel, DOWN, buff=0.3)
        out_v = Mono(fmt(ANSWER), 36, GOOD).move_to(out[0])
        self.play(FadeIn(out), Write(out_v), run_time=0.8)

        self.cue(3)
        clear = VGroup(panel, title, out, out_v)
        if panel.hl is not None:
            clear.add(panel.hl)
        self.play(FadeOut(clear), run_time=0.6)
        head = T("Race: loop vs formula", 38, FG, weight=BOLD).to_edge(UP, buff=0.7)
        rows = []
        for n, name in [(10 ** 3, "N = 10³"), (10 ** 9, "N = 10⁹"), (10 ** 18, "N = 10¹⁸")]:
            rows.append((f"{name}  loop", loop_sec(n), BAD))
            rows.append((f"{name}  formula", FORMULA_SEC, GOOD))
        bars = RaceBars(rows, width=7.2, bar_h=0.36, gap=0.2)
        bars.move_to(DOWN * 0.3).to_edge(LEFT, buff=0.7)
        self.play(FadeIn(head), FadeIn(bars.labels), Create(bars.axis), FadeIn(bars.ticks),
                  run_time=1.0)
        est = T("loop times extrapolated from a 10⁷ run on a desktop PC", 18, MUTED).to_corner(DR, buff=0.3)
        self.add(est)

        self.cue(4)
        self.play(bars.grow(0), bars.grow(1), run_time=1.0)
        self.cue(5)
        self.play(bars.grow(2, run_time=2.0), bars.grow(3, run_time=0.4))
        self.cue(6)
        self.play(bars.grow(4, run_time=3.0))
        self.cue(7)
        self.play(bars.grow(5, run_time=0.3))
        self.play(Indicate(bars.values[5], color=GOOD, scale_factor=1.4), run_time=1.0)
        self.finish()


# ════════════════════════════════════════════════════════════════════════
class Outro(EulerScene):
    PROBLEM, START, END = P, 495, 540
    NARRATION = [
        "The lesson of problem one: before you write a loop, ask if there is a "
        "pattern you can count instead.",
        "Next time, we look at the Fibonacci numbers, and a strange fact.",
        "Every third one is even.",
        "Why?",
        "Subscribe, and I will see you in problem two.",
    ]

    def construct(self):
        lesson = VGroup(T("Before you write a loop,", 44),
                        T("look for a pattern you can count.", 44, GOLD, weight=BOLD)
                        ).arrange(DOWN, buff=0.3)
        self.play(FadeIn(lesson[0], shift=UP * 0.2), run_time=0.8)
        self.play(Write(lesson[1]), run_time=1.4)

        self.cue(1)
        self.play(lesson.animate.scale(0.6).to_edge(UP, buff=0.8), run_time=0.8)
        fib = [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144]
        strip = NumberStrip(fib, size=0.85, font_size=28, buff=0.12)
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in strip], lag_ratio=0.1),
                  run_time=1.6)

        self.cue(2)
        anims = []
        for c in strip:
            if c.n % 2 == 0:
                anims.append(strip.paint(c, GOLD))
            else:
                # animate box + label together so the label stays on top
                anims.append(AnimationGroup(c[0].animate.set_stroke(MUTED),
                                            c[1].animate.set_color(FG)))
        self.play(LaggedStart(*anims, lag_ratio=0.15), run_time=1.2)
        pattern = VGroup(*[T(w, 26, GOLD if w == "even" else MUTED)
                           for w in ["odd", "odd", "even"] * 4])
        for t, c in zip(pattern, strip):
            t.next_to(c, DOWN, buff=0.2)
        self.play(LaggedStart(*[FadeIn(t) for t in pattern], lag_ratio=0.08), run_time=0.8)

        self.cue(3)
        why = T("Why?", 72, GOLD, weight=BOLD).next_to(strip, DOWN, buff=1.0)
        self.play(FadeIn(why, scale=1.5), run_time=0.6)

        self.cue(4)
        self.play(FadeOut(VGroup(lesson, strip, pattern, why)), run_time=0.6)
        card = end_card(2, "Even Fibonacci numbers")
        self.play(FadeIn(card, shift=UP * 0.3), run_time=1.0)
        self.finish()
        if os.environ.get("EULER_VOICE") == "1":
            self.wait(END_SCREEN_HOLD)   # room for YouTube end-screen elements
