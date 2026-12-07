"""Channel intro sting and YouTube end screen (standard from Euler #3 on).

End screen geometry is measured, not guessed: the numbers below are the
fractions YouTube stores for the end-screen elements of our own published
videos (watch page -> endscreenElementRenderer, Dec 6 2026):

    subscribe (channel) element: width 0.15438597 of the frame, square
                                 -> 296.4 px circle at 1920x1080
    video element:               width 0.44912282, 16:9
                                 -> 862.3 x 485.0 px

The layout puts both on one horizontal line and is identical in every
video, so in YouTube Studio the end screen is placed by hand once and then
copied with "Import from video" for every later upload.

Frames are drawn a little OUTSIDE the element boxes (SLOT_MARGIN px), so a
few pixels of placement error never shows a line under a thumbnail.
"""
from __future__ import annotations

import math

import numpy as np
from manim import *  # noqa: F401,F403

from . import (BG, PANEL, GRID, FG, MUTED, C3, C5, C15, GOLD, CHANNEL, SERIES,
               T, Mono)

# ── pixel geometry (1920x1080 reference frame) ──────────────────────────
REF_W, REF_H = 1920, 1080
SUB_D = 0.15438597 * REF_W            # 296.4 px  subscribe circle diameter
VID_W = 0.44912282 * REF_W            # 862.3 px  video element width
VID_H = VID_W * 9 / 16                # 485.0 px
ROW_Y = 540.0                         # px, common centre line (= screen centre; subscribe sits
                                      # where Euler #1/#2's drawn rings are centred)
VID_X0 = 286.3                        # px, left edge of the video element
SUB_X0 = 1337.3                       # px, left edge of the subscribe element
SLOT_MARGIN = 16                      # px drawn outside each element

# The same numbers as YouTube Studio stores them (left/top/width as a
# fraction of the frame). Written to publish notes so placement can be checked.
YT_VIDEO = dict(left=VID_X0 / REF_W, top=(ROW_Y - VID_H / 2) / REF_H, width=VID_W / REF_W)
YT_SUBSCRIBE = dict(left=SUB_X0 / REF_W, top=(ROW_Y - SUB_D / 2) / REF_H, width=SUB_D / REF_W)

END_SCREEN_SECONDS = 20.5   # end card fully visible at least this long (YouTube max is 20)


def _u() -> float:
    return config.frame_width / REF_W


def px(x: float, y: float) -> np.ndarray:
    """Pixel position in the 1920x1080 reference frame -> scene point."""
    u = _u()
    return np.array([(x - REF_W / 2) * u, (REF_H / 2 - y) * u, 0.0])


def glow_rect(w, h, color, radius, width=3, layers=4, spread=6) -> VGroup:
    """Rounded rectangle outline with a soft glow (w, h, radius, spread in px)."""
    u = _u()
    g = VGroup()
    for i in range(layers, 0, -1):
        g.add(RoundedRectangle(width=(w + 2 * i * spread) * u, height=(h + 2 * i * spread) * u,
                               corner_radius=(radius + i * spread) * u, stroke_color=color,
                               stroke_width=width + 2 * i, stroke_opacity=0.10 / i,
                               fill_opacity=0))
    g.add(RoundedRectangle(width=w * u, height=h * u, corner_radius=radius * u,
                           stroke_color=color, stroke_width=width, fill_opacity=0))
    return g


def glow_ring(d, color, width=3, layers=4, spread=6) -> VGroup:
    u = _u()
    g = VGroup()
    for i in range(layers, 0, -1):
        g.add(Circle(radius=(d / 2 + i * spread) * u, stroke_color=color,
                     stroke_width=width + 2 * i, stroke_opacity=0.10 / i))
    g.add(Circle(radius=d / 2 * u, stroke_color=color, stroke_width=width))
    return g


def comet(radius_px=9, color=GOLD) -> VGroup:
    """The 947 comet from the profile picture: white core in a green halo."""
    u = _u()
    halo = VGroup(*[Dot(radius=radius_px * u * k, color=color, fill_opacity=0.10)
                    for k in (3.2, 2.4, 1.7)])
    core = Dot(radius=radius_px * u, color="#F0F8FC")
    return VGroup(halo, core)


def _sacks_primes(n_max=1200, step_px=7.0):
    """Points of the Sacks prime spiral (r ~ sqrt(n), one turn per square)."""
    sieve = np.ones(n_max + 1, bool)
    sieve[:2] = False
    for p in range(2, int(n_max ** 0.5) + 1):
        if sieve[p]:
            sieve[p * p::p] = False
    pts = []
    for n in np.nonzero(sieve)[0]:
        r = math.sqrt(n) * step_px
        th = 2 * math.pi * math.sqrt(n)
        pts.append((n, r, th))
    return pts


def prime_spiral(center_px, inner_px, outer_px, opacity=0.5, dot_px=2.4,
                 step_px=7.0, fade_pow=1.3) -> VGroup:
    """Faint prime spiral around a point, only between inner and outer radius."""
    u = _u()
    c = px(*center_px)
    g = VGroup()
    cols = [C3, C5, C15]
    for n, r, th in _sacks_primes(n_max=int((outer_px / step_px) ** 2), step_px=step_px):
        if r < inner_px:
            continue
        fade = 1 - (r - inner_px) / (outer_px - inner_px)
        d = Dot(c + np.array([r * math.cos(th), r * math.sin(th), 0]) * u,
                radius=dot_px * u, color=cols[n % 3], fill_opacity=opacity * max(fade, 0) ** fade_pow)
        g.add(d)
    return g


# ── end screen ──────────────────────────────────────────────────────────
def yt_end_screen(next_kicker: str, next_title: str, footer: str | None = None,
                  prompt: str | None = None, sub_note: str = "new video every week") -> VGroup:
    """End card whose slots line up exactly with YouTube's end-screen elements.

    Returns VGroup(video_part, subscribe_part, extras) with attributes
    .orbit_center/.orbit_r for the animated comet (see play_end_screen).
    next_kicker: short tag shown in the slot before YouTube covers it
    (e.g. "#3" or "WHY IT WORKS #2"); next_title: its title.
    """
    u = _u()
    vcx = VID_X0 + VID_W / 2
    scx = SUB_X0 + SUB_D / 2
    m = SLOT_MARGIN

    # video slot: frame outside the element, inside stays black (thumbnail covers it)
    vframe = glow_rect(VID_W + 2 * m, VID_H + 2 * m, GOLD, radius=22).move_to(px(vcx, ROW_Y))
    fill = RoundedRectangle(width=(VID_W + 2 * m) * u, height=(VID_H + 2 * m) * u,
                            corner_radius=22 * u, stroke_width=0, fill_color=PANEL,
                            fill_opacity=1).move_to(vframe)
    k = Mono(next_kicker, 54, GOLD, weight=BOLD)
    t = T(next_title, 30, FG)
    for mob in (k, t):
        if mob.width > VID_W * u * 0.85:
            mob.scale_to_fit_width(VID_W * u * 0.85)
    inside = VGroup(k, t).arrange(DOWN, buff=0.25).move_to(vframe).set_opacity(0.55)
    label = VGroup(T("WATCH NEXT", 24, GOLD, weight=BOLD),
                   Triangle(color=GOLD, fill_opacity=1, stroke_width=0).scale(0.07).rotate(-PI / 2)
                   ).arrange(RIGHT, buff=0.15)
    label.next_to(vframe, UP, buff=0.22).align_to(vframe, LEFT).shift(RIGHT * 0.1)
    video_part = VGroup(fill, vframe, inside, label)

    # subscribe slot: ring just outside YouTube's circle + orbit + prime spiral
    ring = glow_ring(SUB_D + 2 * m, GOLD)
    ring.move_to(px(scx, ROW_Y))
    orbit_r = (SUB_D / 2 + m + 30) * u
    orbit = DashedVMobject(Circle(radius=orbit_r, stroke_color=C3, stroke_width=1.6,
                                  stroke_opacity=0.55), num_dashes=60).move_to(ring)
    spiral = prime_spiral((scx, ROW_Y), inner_px=SUB_D / 2 + m + 60, outer_px=330)
    sub_lab = T("SUBSCRIBE", 28, FG, weight=BOLD)
    note = T(sub_note, 20, MUTED)
    labs = VGroup(sub_lab, note).arrange(DOWN, buff=0.1)
    labs.move_to(px(scx, ROW_Y + SUB_D / 2 + m + 30 + 78))
    sub_part = VGroup(spiral, orbit, ring, labs)

    extras = VGroup()
    if prompt:
        pr = T(prompt, 26, MUTED)
        if pr.width > 1500 * u:
            pr.scale_to_fit_width(1500 * u)
        extras.add(pr.move_to(px(960, 150)))
    extras.add(T(footer or f"{CHANNEL} · {SERIES}", 22, MUTED).move_to(px(960, 1005)))

    card = VGroup(video_part, sub_part, extras)
    card.orbit_center = ring.get_center()
    card.orbit_r = orbit_r
    card.spiral = spiral
    return card


def play_end_screen(scene: Scene, card: VGroup, run_time=1.2):
    """Bring the end card in and start the orbiting comet (runs until the end)."""
    vid, sub, extras = card
    scene.play(FadeIn(vid[0]), Create(vid[1]), FadeIn(vid[3], shift=RIGHT * 0.2),
               FadeIn(sub[2], scale=0.85), FadeIn(sub[1]),
               LaggedStart(*[FadeIn(d, scale=0.3) for d in sub[0]], lag_ratio=0.004),
               FadeIn(extras), run_time=run_time)
    scene.play(FadeIn(vid[2]), FadeIn(sub[3], shift=UP * 0.15), run_time=0.5)
    # comet on the orbit + slow spiral rotation: "eppur si muove"
    c = comet()
    ang = ValueTracker(PI / 2)
    tail = VGroup(*[Dot(radius=_u() * (6 - i * 0.35), color=GOLD, fill_opacity=0.45 * (1 - i / 14))
                    for i in range(14)])

    def upd_comet(m):
        a = ang.get_value()
        m.move_to(card.orbit_center + card.orbit_r * np.array([math.cos(a), math.sin(a), 0]))

    def upd_tail(m):
        a = ang.get_value()
        for i, d in enumerate(m):
            b = a - (i + 1) * 0.045
            d.move_to(card.orbit_center + card.orbit_r * np.array([math.cos(b), math.sin(b), 0]))

    c.add_updater(upd_comet)
    tail.add_updater(upd_tail)
    upd_comet(c), upd_tail(tail)
    scene.add(tail, c)
    ang.add_updater(lambda m, dt: m.increment_value(dt * 2 * PI / 7.0))   # one lap / 7 s
    card.spiral.add_updater(lambda m, dt: m.rotate(dt * 2 * PI / 90, about_point=card.orbit_center))
    scene.add(ang)
    card._shown_at = scene.renderer.time
    card.comet = VGroup(tail, c)


def hold_end_screen(scene: Scene, card: VGroup, seconds=END_SCREEN_SECONDS):
    """Wait until the end card has been on screen for `seconds` (YouTube needs 20)."""
    left = seconds - (scene.renderer.time - card._shown_at)
    if left > 0:
        scene.wait(left)


# ── intro sting ─────────────────────────────────────────────────────────
def play_brand_intro(scene: Scene, kicker: str, big, title: str, hold=0.8):
    """~3 s sting after the hook: prime spiral blooms, the 947 comet streaks
    in along it, and lands as the episode number.

    kicker: small caps line ("PROJECT EULER EXPLAINED"); big: str or Mobject
    ("#3", or a short formula); title: episode title.
    """
    u = _u()
    bigm = Mono(big, 120, GOLD, weight=BOLD) if isinstance(big, str) else big
    kick = T(kicker.upper(), 24, FG, weight=BOLD).set_opacity(0.75)
    line = Line(LEFT * 2.4, RIGHT * 2.4, stroke_color=GOLD, stroke_width=3)
    ttl = T(title, 48, FG, weight=BOLD)
    if ttl.width > config.frame_width * 0.85:
        ttl.scale_to_fit_width(config.frame_width * 0.85)
    stack = VGroup(kick, line, bigm, ttl).arrange(DOWN, buff=0.3)
    stack.shift(-bigm.get_center()[1] * UP)          # number sits on the centre line
    centre = bigm.get_center()

    spiral = prime_spiral((960, 540), inner_px=30, outer_px=640, opacity=1.0,
                          dot_px=4.6, step_px=13.0, fade_pow=0.6)
    spiral.shift(centre)
    spiral.sort(lambda p: np.linalg.norm(p - centre))
    # comet path: 1.5 turns spiralling in to the number
    pts = [centre + px(960 + r * math.cos(a), 540 - r * math.sin(a))
           for r, a in ((600 * (1 - s) ** 1.2, 0.6 + 3 * PI * s) for s in np.linspace(0, 1, 60))]
    path = VMobject().set_points_smoothly(pts)
    c = comet(radius_px=12)
    c.move_to(pts[0])
    trail = TracedPath(c.get_center, stroke_color=GOLD, stroke_width=5,
                       dissipating_time=0.3)
    scene.add(trail)

    scene.play(LaggedStart(*[FadeIn(d, scale=0.2) for d in spiral], lag_ratio=0.004),
               MoveAlongPath(c, path, rate_func=rush_into), run_time=1.1)
    flash = Circle(radius=0.2, stroke_color="#F0F8FC", stroke_width=6).move_to(centre)
    scene.remove(trail, c)
    scene.play(spiral.animate.set_opacity(0.15).scale(1.3, about_point=centre),
               FadeIn(bigm, scale=1.8),
               flash.animate.scale(10).set_stroke(opacity=0),
               FadeIn(kick, shift=DOWN * 0.15), Create(line),
               run_time=0.55)
    scene.remove(flash)
    spiral.add_updater(lambda m, dt: m.rotate(dt * 0.25, about_point=centre))
    scene.play(Write(ttl), run_time=0.6)
    scene.wait(hold)
    spiral.clear_updaters()
    scene.play(FadeOut(VGroup(stack, spiral), scale=1.08), run_time=0.45)
