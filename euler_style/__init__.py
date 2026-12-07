"""Shared look & building blocks for the Project Euler video series.

Every scene imports from here so colours, fonts, badges and the reusable
pieces (ProblemCard, CodePanel, RaceBars, NumberStrip, end card) stay
identical across the whole series.

Timing model
------------
Each scene declares the script window it covers (START/END in seconds)
and its narration sentences. Cue times are spread over that window in
proportion to word count, so `self.cue(i)` waits until sentence i would
start.

Voice mode: set EULER_VOICE=1 and, if the problem folder has a
voice_times.json (sentence start times measured from the recorded
narration), every scene gets the exact length and cue times of the
published video. The audio itself is not part of this repository.
"""
from __future__ import annotations

import math
import os
import re
import sys
from pathlib import Path
from manim import *  # noqa: F401,F403

# ── palette (fixed for the whole series) ────────────────────────────────
# Pick with the EULER_THEME environment variable (default "greenblue"):
#   PowerShell:  $env:EULER_THEME = "classic"
#   bash:        export EULER_THEME=classic
# GOLD is the name of the series accent colour in every theme.
THEMES = {
    "classic": dict(  # dark grey, blue / orange / purple, gold accent
        BG="#0E1116", PANEL="#161B22", GRID="#2A313C", FG="#ECEFF4", MUTED="#7B8494",
        C3="#4EA8FF", C5="#FF9F43", C15="#B784FF",
        GOOD="#3DDC97", BAD="#FF5D5D", GOLD="#FFD166"),
    "greenblue": dict(  # pure black, blue / green, overlap cyan, green accent
        BG="#000000", PANEL="#0B0F14", GRID="#1E2833", FG="#EEF3F7", MUTED="#73808E",
        C3="#3D9BFF", C5="#2FD67B", C15="#22D3EE",
        GOOD="#2FD67B", BAD="#FF5A5F", GOLD="#5CF2A6"),
}
THEME = os.environ.get("EULER_THEME", "greenblue")
_p = THEMES[THEME]
BG, PANEL, GRID, FG, MUTED = _p["BG"], _p["PANEL"], _p["GRID"], _p["FG"], _p["MUTED"]
C3 = _p["C3"]       # multiples of 3
C5 = _p["C5"]       # multiples of 5
C15 = _p["C15"]     # overlap
GOOD = _p["GOOD"]   # fast / correct
BAD = _p["BAD"]     # slow / wrong
GOLD = _p["GOLD"]   # series accent

def _pick_font(*names: str) -> str:
    """First installed font from `names` (the last entry is the fallback)."""
    try:
        import manimpango
        have = set(manimpango.list_fonts())
        for n in names:
            if n in have:
                return n
    except Exception:
        pass
    return names[-1]


# The videos are rendered on Windows with Segoe UI / Cascadia Code / Consolas.
# Other systems fall back to fonts that are usually installed there.
FONT = _pick_font("Segoe UI", "Inter", "Helvetica Neue", "DejaVu Sans", "sans-serif")
MONO = _pick_font("Cascadia Code", "JetBrains Mono", "Menlo", "DejaVu Sans Mono", "monospace")
CODE_FONT = _pick_font("Consolas", "Menlo", "DejaVu Sans Mono", "monospace")  # no ligatures
CHANNEL = "Eppur Si Muove"
SERIES = "Project Euler Explained"

config.background_color = BG


# ── text helpers ────────────────────────────────────────────────────────
def T(s, size=36, color=FG, weight=NORMAL, font=FONT, **kw) -> Text:
    return Text(s, font=font, font_size=size, color=color, weight=weight, **kw)


def Mono(s, size=30, color=FG, **kw) -> Text:
    return Text(s, font=MONO, font_size=size, color=color, **kw)


def M(*tex, size=48, color=FG, **kw) -> MathTex:
    return MathTex(*tex, font_size=size, color=color, **kw)


def fmt(n: int) -> str:
    return f"{n:,}"


def human_time(sec: float) -> str:
    """Readable duration for RaceBars labels."""
    if sec < 1e-3:
        return f"{sec * 1e6:.0f} µs"
    if sec < 1:
        return f"{sec * 1e3:.0f} ms"
    if sec < 120:
        return f"{sec:.0f} s"
    if sec < 2 * 3600:
        return f"{sec / 60:.0f} min"
    if sec < 2 * 86400:
        return f"{sec / 3600:.0f} h"
    yrs = sec / 31_557_600
    if yrs < 2:
        return f"{sec / 86400:.0f} days"
    return f"≈ {round(yrs, -2 if yrs > 500 else 0):,.0f} years"


# ── script.md ───────────────────────────────────────────────────────────
# Format (one per video folder):
#   ## SceneName | 0:00-0:25
#   Narration sentences, any line breaks.
#   > lines starting with ">" are on-screen notes, not narration
_HEAD = re.compile(r"^##\s+(\w+)\s*\|\s*(\d+):(\d\d)\s*[-–]\s*(\d+):(\d\d)")


def load_script(path) -> dict:
    path = Path(path)
    if not path.exists():
        return {}
    out, name, buf = {}, None, []

    def flush():
        if name:
            text = " ".join(l.strip() for l in buf if l.strip() and not l.lstrip().startswith(">"))
            sents = [s for s in re.split(r"(?<=[.?!])\s+", text) if s]
            out[name] = (start, end, sents)

    for line in path.read_text(encoding="utf-8").splitlines():
        m = _HEAD.match(line)
        if m or line.startswith("#"):
            flush()
            name, buf = None, []
            if m:
                name = m.group(1)
                start = int(m.group(2)) * 60 + int(m.group(3))
                end = int(m.group(4)) * 60 + int(m.group(5))
            continue
        buf.append(line)
    flush()
    return out


# ── timing ──────────────────────────────────────────────────────────────
def cue_times(duration: float, sentences: list[str]) -> list[float]:
    words = [max(1, len(s.split())) for s in sentences]
    total, acc, out = sum(words), 0, []
    for w in words:
        out.append(duration * acc / total)
        acc += w
    return out


VOICE_LEAD = 0.35   # s of picture before the voice starts in each scene
VOICE_TAIL = 0.9    # s after the last word (breathing room / transition)
VOICE_HOLD = 1.3    # s the final picture of a scene stays still before the transition


class EulerScene(Scene):
    """Base scene: background, series badge, narration cues."""

    PROBLEM: int | None = None
    START = 0.0            # where this scene starts in the full video (s)
    END = 0.0              # where it ends (s)
    NARRATION: list[str] = []
    NARRATION_TIMES: list[float] | None = None   # measured, relative to START
    SHOW_BADGE = True

    @property
    def script_len(self) -> float:
        return self.END - self.START

    def setup(self):
        folder = Path(sys.modules[type(self).__module__].__file__).parent
        if not self.NARRATION:      # pull START/END/NARRATION from script.md
            entry = load_script(folder / "script.md").get(type(self).__name__)
            if entry:
                self.START, self.END, self.NARRATION = entry
        self.cues = self.NARRATION_TIMES or cue_times(self.script_len, self.NARRATION)
        # Voice mode: EULER_VOICE=1 and <folder>/voice_times.json
        # -> the scene lasts as long as its recorded voice, cues = real sentence starts.
        self._late = []
        vt = folder / "voice_times.json"
        if os.environ.get("EULER_VOICE") == "1" and vt.exists():
            import json
            v = json.loads(vt.read_text()).get(type(self).__name__)
            if v:
                self.START, self.END = 0.0, VOICE_LEAD + v["speech_end"] + VOICE_TAIL
                self.cues = [VOICE_LEAD + t for t in v["cue_times"]]
                self._late_log = folder / "media" / f"late_{type(self).__name__}.txt"
        if self.PROBLEM is not None and self.SHOW_BADGE:
            self.badge = series_badge(self.PROBLEM)
            self.add_foreground_mobject(self.badge)

    def now(self) -> float:
        return self.renderer.time

    def wait_to(self, t: float):
        dt = t - self.now()
        if dt > 1 / config.frame_rate:
            self.wait(dt)

    def cue(self, i: int):
        """Wait until narration sentence i starts."""
        late = self.now() - self.cues[i]
        if late > 0.3 and hasattr(self, "_late_log"):
            self._late.append((i, round(late, 2)))
            self._late_log.parent.mkdir(parents=True, exist_ok=True)
            self._late_log.write_text(repr(self._late))
        self.wait_to(self.cues[i])

    def until(self, i: int, lo=0.3) -> float:
        """Seconds left until cue i (for sizing run_time)."""
        t = self.script_len if i >= len(self.cues) else self.cues[i]
        return max(lo, t - self.now())

    def play(self, *args, **kwargs):
        super().play(*args, **kwargs)
        self._last_anim = self.now()

    def finish(self):
        """Pad the scene to exactly its script length. With a recorded voice,
        also make sure the last animation is held for at least VOICE_HOLD s
        (so a final formula is readable before the transition)."""
        self.wait_to(self.script_len)
        if hasattr(self, "_late_log"):
            hold = VOICE_HOLD - (self.now() - getattr(self, "_last_anim", 0.0))
            if hold > 1 / config.frame_rate:
                self.wait(hold)


# ── series pieces ───────────────────────────────────────────────────────
def series_badge(problem: int) -> VGroup:
    txt = Mono(f"EULER #{problem}", 20, BG, weight=BOLD)
    box = RoundedRectangle(corner_radius=0.12, width=txt.width + 0.4,
                           height=txt.height + 0.25, fill_color=GOLD,
                           fill_opacity=1, stroke_width=0)
    txt.move_to(box)
    g = VGroup(box, txt)
    g.to_corner(UL, buff=0.35)
    g.set_opacity(0.9)
    return g


def series_intro(problem: int, title: str) -> VGroup:
    """Short title sting: channel, series name, problem number + title."""
    chan = T(CHANNEL.upper(), 24, MUTED, weight=BOLD)
    line = Line(LEFT * 2.6, RIGHT * 2.6, stroke_color=GOLD, stroke_width=3)
    series = T(SERIES, 30, FG)
    num = Mono(f"#{problem}", 110, GOLD, weight=BOLD)
    ttl = T(title, 48, FG, weight=BOLD)
    g = VGroup(chan, line, series, num, ttl).arrange(DOWN, buff=0.28)
    return g


def play_intro_classic(scene: Scene, problem: int, title: str, hold=1.6):
    """Title card used in Euler #1 and #2 (kept so they re-render identically)."""
    g = series_intro(problem, title)
    chan, line, series, num, ttl = g
    scene.play(FadeIn(chan, shift=DOWN * 0.2), Create(line), run_time=0.6)
    scene.play(FadeIn(series), FadeIn(num, scale=1.4), run_time=0.7)
    scene.play(Write(ttl), run_time=0.8)
    scene.wait(hold)
    scene.play(FadeOut(g, shift=UP * 0.3), run_time=0.5)


def problem_card(num: int, title: str, lines: list[str], width=11.5,
                 t2c: dict | None = None) -> VGroup:
    head = Mono(f"PROBLEM {num}", 22, GOLD, weight=BOLD)
    ttl = T(title, 40, weight=BOLD)
    body = VGroup(*[T(l, 28, FG, t2c=t2c or {}) for l in lines]).arrange(
        DOWN, aligned_edge=LEFT, buff=0.16)
    content = VGroup(head, ttl, body).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
    panel = RoundedRectangle(corner_radius=0.2, width=max(width, content.width + 1.0),
                             height=content.height + 0.8, fill_color=PANEL,
                             fill_opacity=1, stroke_color=GRID, stroke_width=2)
    content.move_to(panel).align_to(panel, LEFT).shift(RIGHT * 0.6)
    bar = Rectangle(width=0.12, height=panel.height - 0.4, fill_color=GOLD,
                    fill_opacity=1, stroke_width=0)
    bar.next_to(panel.get_left(), RIGHT, buff=0.22)
    return VGroup(panel, bar, content)


class NumberStrip(VGroup):
    """A row of boxed numbers. `None` entries render as an ellipsis cell."""

    def __init__(self, nums, size=0.58, font_size=24, buff=0.07, **kw):
        super().__init__(**kw)
        self.size = size
        for n in nums:
            sq = RoundedRectangle(corner_radius=0.08, width=size, height=size,
                                  fill_color=PANEL, fill_opacity=1,
                                  stroke_color=GRID, stroke_width=2)
            if n is None:
                lab = T("…", font_size, MUTED)
                sq.set_stroke(opacity=0).set_fill(opacity=0)
            else:
                lab = Mono(str(n), font_size)
            if lab.width > size * 0.82:
                lab.scale_to_fit_width(size * 0.82)
            lab.move_to(sq)
            cell = VGroup(sq, lab)
            cell.n = n
            self.add(cell)
        self.arrange(RIGHT, buff=buff)

    def cell(self, n):
        for c in self:
            if c.n == n:
                return c
        raise KeyError(n)

    def paint(self, n, color, opacity=0.85):
        c = self.cell(n) if not isinstance(n, VGroup) else n
        return AnimationGroup(
            c[0].animate.set_fill(color, opacity).set_stroke(color),
            c[1].animate.set_color(BG),
        )


class CodePanel(VGroup):
    """Syntax-highlighted code in a window, with a typing animation,
    a line highlighter and an optional output box."""

    def __init__(self, code: str, font_size=24, **kw):
        super().__init__(**kw)
        self.code = Code(
            code_string=code.strip("\n"), language="python",
            formatter_style="monokai", background="window",
            add_line_numbers=True,
            paragraph_config={"font": CODE_FONT, "font_size": font_size,
                              "line_spacing": 0.9},
            background_config={"fill_color": PANEL, "fill_opacity": 1,
                               "stroke_color": GRID, "stroke_width": 2,
                               "corner_radius": 0.2, "buff": 0.3},
        )
        self.add(self.code)
        self.lines = self.code.code_lines
        self.numbers = self.code.line_numbers
        self.hl = None

    def type_in(self, scene: Scene, seconds_per_char=0.035, max_time=None):
        """Show the window, then type every line."""
        scene.play(FadeIn(self.code.background, shift=UP * 0.2), run_time=0.5)
        chars = sum(len(l) for l in self.lines)
        spc = seconds_per_char
        if max_time:
            spc = min(spc, max_time / max(1, chars))
        for num, line in zip(self.numbers, self.lines):
            scene.add(num)
            if len(line) == 0:
                continue
            scene.play(LaggedStart(*[FadeIn(ch) for ch in line], lag_ratio=1),
                       run_time=max(0.15, spc * len(line)), rate_func=linear)

    def show_all(self):
        return FadeIn(self.code)

    def highlight(self, scene: Scene, first: int, last: int | None = None,
                  color=GOLD, run_time=0.4):
        """Highlight 1-based line range [first, last]."""
        last = last or first
        # vertical extent from the line numbers: text glyph boxes of a line can
        # be empty or shifted (spaces, fonts), the numbers are always one glyph tall
        nums = VGroup(*self.numbers[first - 1:last])
        pitch = (self.numbers[0].get_y() - self.numbers[1].get_y()) if len(self.numbers) > 1 else nums.height * 1.6
        top = nums[0].get_y() + pitch / 2
        bot = nums[-1].get_y() - pitch / 2
        box = RoundedRectangle(corner_radius=0.06, width=self.code.background.width - 0.5,
                               height=top - bot, stroke_color=color, stroke_width=2,
                               fill_color=color, fill_opacity=0.12)
        box.move_to([0, (top + bot) / 2, 0])
        box.align_to(self.code.background, LEFT).shift(RIGHT * 0.25)
        if self.hl is None:
            self.hl = box
            scene.play(FadeIn(box), run_time=run_time)
        else:
            scene.play(Transform(self.hl, box), run_time=run_time)
        return self.hl

    def unhighlight(self, scene: Scene):
        if self.hl is not None:
            scene.play(FadeOut(self.hl), run_time=0.3)
            self.hl = None


def output_box(label="output", width=4.2, height=1.1) -> VGroup:
    box = RoundedRectangle(corner_radius=0.15, width=width, height=height,
                           fill_color=PANEL, fill_opacity=1,
                           stroke_color=GRID, stroke_width=2)
    tag = Mono(label, 18, MUTED).next_to(box.get_corner(UL), DR, buff=0.12)
    return VGroup(box, tag)


class RaceBars(VGroup):
    """Log-scale time bars. rows = [(label, seconds, color), ...]."""

    # spaced at least ~3 decades apart so the labels never touch
    TICKS = [(1e-6, "1 µs"), (1e-3, "1 ms"), (1, "1 s"),
             (86400, "1 day"), (31_557_600_000, "1000 yr")]

    def __init__(self, rows, width=9.0, bar_h=0.42, gap=0.28,
                 lo=1e-7, hi=1e12, label_w=2.6, **kw):
        super().__init__(**kw)
        self.lo, self.hi, self.width_ = lo, hi, width
        self.bars, self.values = [], []
        axis_y = -(len(rows) * (bar_h + gap))
        self.origin = ORIGIN
        labels = VGroup()
        for i, (lab, sec, col) in enumerate(rows):
            y = -i * (bar_h + gap)
            l = T(lab, 24, FG)
            l.move_to([-label_w / 2 - 0.2, y, 0]).align_to([-0.25, 0, 0], RIGHT)
            bar = Rectangle(width=0.01, height=bar_h, fill_color=col,
                            fill_opacity=0.9, stroke_width=0)
            bar.move_to([0, y, 0], aligned_edge=LEFT)
            val = Mono(human_time(sec), 22, col)
            val.next_to(bar, RIGHT, buff=0.15)
            val.set_opacity(0)
            labels.add(l)
            self.bars.append(bar)
            self.values.append(val)
            bar.target_w = max(0.06, self.x_of(sec))
        axis = Line([0, axis_y + bar_h / 2, 0], [width, axis_y + bar_h / 2, 0],
                    stroke_color=GRID, stroke_width=2)
        ticks = VGroup()
        for s, name in self.TICKS:
            x = self.x_of(s)
            ticks.add(Line([x, axis.get_y() - 0.08, 0], [x, axis.get_y() + 0.08, 0],
                           stroke_color=MUTED, stroke_width=2))
            ticks.add(T(name, 16, MUTED).move_to([x, axis.get_y() - 0.3, 0]))
        self.axis, self.ticks, self.labels = axis, ticks, labels
        self.add(labels, axis, ticks, *self.bars, *self.values)

    def x_of(self, sec):
        f = (math.log10(sec) - math.log10(self.lo)) / (math.log10(self.hi) - math.log10(self.lo))
        return max(0.0, min(1.0, f)) * self.width_

    def grow(self, i, run_time=1.2):
        bar, val = self.bars[i], self.values[i]
        left = bar.get_left()
        target = bar.copy().stretch_to_fit_width(bar.target_w).move_to(left, aligned_edge=LEFT)
        val_target = val.copy().set_opacity(1).next_to(target, RIGHT, buff=0.15)
        return AnimationGroup(Transform(bar, target), Transform(val, val_target),
                              run_time=run_time)


def end_card(next_problem: int, next_title: str) -> VGroup:
    """Last ~20 s: room for YouTube end-screen elements."""
    nxt = T("NEXT", 22, GOLD, weight=BOLD)
    frame = RoundedRectangle(corner_radius=0.2, width=6.4, height=3.6,
                             stroke_color=GOLD, stroke_width=3,
                             fill_color=PANEL, fill_opacity=1)
    inside = VGroup(Mono(f"#{next_problem}", 64, GOLD, weight=BOLD),
                    T(next_title, 30, FG)).arrange(DOWN, buff=0.25).move_to(frame)
    left = VGroup(nxt, VGroup(frame, inside)).arrange(DOWN, buff=0.25)
    # YouTube's subscribe element is a fixed 298 px circle in a 1920 px frame
    sub_ring = Circle(radius=298 / 1920 * config.frame_width / 2, stroke_color=FG, stroke_width=3)
    sub_txt = T("Subscribe", 26, FG, weight=BOLD)
    sub_txt.scale_to_fit_width(min(sub_txt.width, sub_ring.width * 0.78)).move_to(sub_ring)
    right = VGroup(sub_ring, sub_txt)
    g = VGroup(left, right).arrange(RIGHT, buff=1.4)
    foot = T(f"{CHANNEL} · {SERIES}", 22, MUTED).to_edge(DOWN, buff=0.5)
    return VGroup(g, foot)


# ── vertical (9:16) helper for Shorts ───────────────────────────────────
def use_vertical():
    """Call at module top of a shorts file. Keeps the CLI quality
    (-ql/-qh) but swaps width/height: -qh → 1080x1920 @60."""
    w, h = config.pixel_width, config.pixel_height
    if w > h:
        config.pixel_width, config.pixel_height = h, w
    config.frame_width = 9
    config.frame_height = 16


# intro sting + YouTube end screen (standard from Euler #3 on)
from .screens import *  # noqa: E402,F401,F403


def play_intro(scene: Scene, problem: int, title: str, hold=0.8):
    """Series intro from Euler #3 on: prime-spiral + 947-comet sting (~3.5 s).
    Set EULER_INTRO=classic to get the old title card instead."""
    if os.environ.get("EULER_INTRO") == "classic":
        return play_intro_classic(scene, problem, title, hold)
    play_brand_intro(scene, SERIES, f"#{problem}", title, hold=hold)
