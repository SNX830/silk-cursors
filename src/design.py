"""Silk cursor designs.

Every cursor is drawn on a 32 x 32 grid (the Windows base cursor size at 100 %
scaling) and rendered at every size from that grid, so it stays sharp at any
display scaling.

A cursor is a list of shapes. Each shape is drawn in three passes:
  1. shadow  - the outlined silhouette, blurred and faded
  2. outline - the silhouette in white, a little wider than the body
  3. body    - the shape itself, near black
Because the outline of every shape is drawn before any body, overlapping shapes
merge into one clean silhouette with no seams. "Details" are drawn last, on top,
with no outline (finger creases, the "?" glyph...).
"""

import math
from dataclasses import dataclass, field
from typing import Callable

GRID = 32
OUT = 1.4            # white outline thickness, in grid px
BLACK = "#0c0c0d"
WHITE = "#ffffff"
TRACK = "#c2c2c4"    # spinner track
SHADOW_BLUR = 0.85
SHADOW_DY = 0.75
SHADOW_OPACITY = 0.32


def fmt(v):
    if isinstance(v, float):
        return f"{v:.3f}".rstrip("0").rstrip(".")
    return str(v)


@dataclass
class El:
    tag: str
    attrs: dict
    w: float = 0.0          # body stroke width (0 = fill only)
    fill: bool = True
    color: str = BLACK
    outline: bool = True    # take part in the shadow / white outline passes

    def svg(self, color, sw, fill):
        a = " ".join(f'{k}="{fmt(v)}"' for k, v in self.attrs.items())
        f = color if fill else "none"
        if sw > 0:
            s = (f'stroke="{color}" stroke-width="{fmt(sw)}" '
                 'stroke-linejoin="round" stroke-linecap="round"')
        else:
            s = 'stroke="none"'
        return f'<{self.tag} {a} fill="{f}" {s}/>'


# ---------------------------------------------------------------- primitives

def path(d, w=0.0, fill=True, **kw):
    return El("path", {"d": d}, w=w, fill=fill, **kw)


def poly(pts, w=1.2, **kw):
    d = "M" + " L".join(f"{fmt(x)} {fmt(y)}" for x, y in pts) + " Z"
    return path(d, w=w, **kw)


def line(p1, p2, w, **kw):
    return path(f"M{fmt(p1[0])} {fmt(p1[1])} L{fmt(p2[0])} {fmt(p2[1])}",
                w=w, fill=False, **kw)


def rrect(x, y, w, h, r, **kw):
    return El("rect", {"x": x, "y": y, "width": w, "height": h, "rx": r}, **kw)


def circle(cx, cy, r, **kw):
    return El("circle", {"cx": cx, "cy": cy, "r": r}, **kw)


def arc(cx, cy, r, a0, span, w, **kw):
    """Open arc from angle a0 (degrees, 0 = right, clockwise) over span."""
    a1 = a0 + span
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    large = 1 if span > 180 else 0
    d = (f"M{fmt(x0)} {fmt(y0)} A{fmt(r)} {fmt(r)} 0 {large} 1 "
         f"{fmt(x1)} {fmt(y1)}")
    return path(d, w=w, fill=False, **kw)


def rotate_point(p, deg, c=(16, 16)):
    a = math.radians(deg)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a),
            c[1] + x * math.sin(a) + y * math.cos(a))


# ---------------------------------------------------------------- cursor type

@dataclass
class Cursor:
    key: str                 # file name (no extension)
    role: str                # Windows registry value name
    label: str               # human name (Windows 11 settings, in French)
    hotspot: tuple           # in grid px
    draw: Callable           # draw(frame) -> (elements, details)
    transform: str = ""
    frames: int = 1
    jiffies: int = 3         # frame duration for animations, 1/60 s
    sizes: list = field(default_factory=lambda: [32, 48, 64, 96, 128])

    @property
    def animated(self):
        return self.frames > 1


def to_svg(cursor, frame=0, size=GRID):
    elems, details = cursor.draw(frame)
    tr = f' transform="{cursor.transform}"' if cursor.transform else ""
    shadow = "".join(e.svg(BLACK, e.w + 2 * OUT, e.fill) for e in elems if e.outline)
    outline = "".join(e.svg(WHITE, e.w + 2 * OUT, e.fill) for e in elems if e.outline)
    body = "".join(e.svg(e.color, e.w, e.fill) for e in elems if e.color)
    det = "".join(e.svg(e.color, e.w, e.fill) for e in details)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {GRID} {GRID}" '
        f'width="{size}" height="{size}">'
        '<defs><filter id="sh" filterUnits="userSpaceOnUse" x="-8" y="-8" '
        f'width="48" height="48"><feGaussianBlur stdDeviation="{SHADOW_BLUR}"/>'
        '</filter></defs>'
        f'<g opacity="{SHADOW_OPACITY}" filter="url(#sh)">'
        f'<g transform="translate(0 {SHADOW_DY})"><g{tr}>{shadow}</g></g></g>'
        f'<g{tr}>{outline}</g><g{tr}>{body}</g><g{tr}>{det}</g>'
        "</svg>"
    )


# ---------------------------------------------------------------- shapes

TIP = (5.0, 3.5)       # arrow tip: the normal pointer's hotspot


def arrow_shape(tip=TIP, length=14.0, axis=63.0, half=22.0, notch=0.66):
    """Tail-less, rounded arrow head (the 'agent' style pointer)."""
    tx, ty = tip
    a1, a2 = math.radians(axis + half), math.radians(axis - half)
    wing1 = (tx + length * math.cos(a1), ty + length * math.sin(a1))
    wing2 = (tx + length * math.cos(a2), ty + length * math.sin(a2))
    n = length * math.cos(math.radians(half)) * notch
    inner = (tx + n * math.cos(math.radians(axis)), ty + n * math.sin(math.radians(axis)))
    return poly([tip, wing1, inner, wing2], w=1.3)


def spinner(cx, cy, r, t, frame, frames, span=110):
    a0 = -90 + frame * 360 / frames
    return [
        circle(cx, cy, r, w=t, fill=False, color=TRACK),
        arc(cx, cy, r, a0, span, t, outline=False),
    ]


HAND_HOTSPOT = (10.5, 4.2)
HAND_SCALE = 0.88


def hand_shape():
    """Pointing hand, index finger up. Returns (elements, creases).

    Drawn on a comfortable grid, then shrunk around the fingertip (the hotspot)
    so it stays as small as the Windows hand. Outline width is not scaled.
    """
    k = HAND_SCALE
    hx, hy = HAND_HOTSPOT

    def P(x, y):
        return (hx + (x - hx) * k, hy + (y - hy) * k)

    def R(x, y, w, h, r):
        px, py = P(x, y)
        return rrect(px, py, w * k, h * k, r * k)

    def L(p1, p2, w, **kw):
        return line(P(*p1), P(*p2), w * k, **kw)

    fw, x0 = 3.0, 9.0
    elems = [
        R(x0, 4.0, fw, 12.0, fw / 2),                 # index
        R(x0 + fw, 9.6, fw, 7.6, fw / 2),             # middle
        R(x0 + 2 * fw, 10.4, fw, 7.0, fw / 2),        # ring
        R(x0 + 3 * fw, 11.6, 2.7, 6.4, 1.35),         # little finger
        R(x0, 13.8, 3 * fw + 2.7, 9.6, 3.6),          # palm
        L((9.9, 19.6), (6.4, 15.4), 3.0),             # thumb
    ]
    crease = 0.75
    details = [
        line(P(x0 + fw, 11.2), P(x0 + fw, 14.6), crease, color=WHITE),
        line(P(x0 + 2 * fw, 12.0), P(x0 + 2 * fw, 15.0), crease, color=WHITE),
        line(P(x0 + 3 * fw, 13.2), P(x0 + 3 * fw, 15.6), crease, color=WHITE),
    ]
    return elems, details




def double_arrow(half_len=9.0, head_len=4.4, head_half=3.7, shaft=1.8, c=(16, 16)):
    cx, cy = c
    lt, rt = cx - half_len, cx + half_len
    return [
        line((lt + head_len - 0.4, cy), (rt - head_len + 0.4, cy), shaft),
        poly([(lt, cy), (lt + head_len, cy - head_half), (lt + head_len, cy + head_half)], w=1.0),
        poly([(rt, cy), (rt - head_len, cy - head_half), (rt - head_len, cy + head_half)], w=1.0),
    ]


# ---------------------------------------------------------------- the 17 roles

def d_arrow(_):
    return [arrow_shape()], []


def d_help(_):
    cx, cy, r = 19.4, 19.2, 4.7
    q = (f"M{fmt(cx - 1.75)} {fmt(cy - 1.35)} "
         f"C{fmt(cx - 1.75)} {fmt(cy - 3.35)} {fmt(cx + 1.85)} {fmt(cy - 3.5)} "
         f"{fmt(cx + 1.85)} {fmt(cy - 1.3)} "
         f"C{fmt(cx + 1.85)} {fmt(cy + 0.1)} {fmt(cx)} {fmt(cy + 0.1)} {fmt(cx)} {fmt(cy + 1.25)}")
    return ([arrow_shape(), circle(cx, cy, r)],
            [path(q, w=1.45, fill=False, color=WHITE),
             circle(cx, cy + 3.05, 0.92, color=WHITE)])


def d_working(frame):
    return [arrow_shape()] + spinner(20.0, 20.0, 3.5, 2.0, frame, 18), []


def d_busy(frame):
    return spinner(16, 16, 6.6, 2.6, frame, 18), []


def d_cross(_):
    c, g, L, w = 16, 2.6, 8.0, 1.5
    return [
        line((c - L, c), (c - g, c), w), line((c + g, c), (c + L, c), w),
        line((c, c - L), (c, c - g), w), line((c, c + g), (c, c + L), w),
        circle(c, c, 0.9),
    ], []


def d_text(_):
    c, top, bot, s = 16, 7.6, 24.4, 2.9
    w = 1.55
    curl_top = (f"M{fmt(c - s)} {fmt(top)} C{fmt(c - 0.9)} {fmt(top)} {fmt(c)} {fmt(top + 0.7)} "
                f"{fmt(c)} {fmt(top + 2.0)} C{fmt(c)} {fmt(top + 0.7)} {fmt(c + 0.9)} {fmt(top)} "
                f"{fmt(c + s)} {fmt(top)}")
    curl_bot = (f"M{fmt(c - s)} {fmt(bot)} C{fmt(c - 0.9)} {fmt(bot)} {fmt(c)} {fmt(bot - 0.7)} "
                f"{fmt(c)} {fmt(bot - 2.0)} C{fmt(c)} {fmt(bot - 0.7)} {fmt(c + 0.9)} {fmt(bot)} "
                f"{fmt(c + s)} {fmt(bot)}")
    return [
        path(curl_top, w=w, fill=False),
        path(curl_bot, w=w, fill=False),
        line((c, top + 1.6), (c, bot - 1.6), w),
    ], []


PEN_ANGLE = -45


def d_pen(_):
    tip = (6.5, 16.0)
    cone = 4.4
    hw = 2.3
    body_end = 22.0
    elems = [
        poly([tip, (tip[0] + cone, 16 - hw), (tip[0] + cone, 16 + hw)], w=0.9),
        rrect(tip[0] + cone - 0.2, 16 - hw, body_end - tip[0] - cone + 0.2, 2 * hw, 0.5),
        rrect(body_end + 0.6, 16 - hw, 3.6, 2 * hw, 1.2),
        rrect(body_end - 0.4, 16 - hw, 1.6, 2 * hw, 0.2),
    ]
    details = [
        line((tip[0] + cone, 16 - hw + 0.9), (tip[0] + cone, 16 + hw - 0.9), 0.7, color=WHITE),
        line((body_end + 0.6, 16 - hw + 0.9), (body_end + 0.6, 16 + hw - 0.9), 0.7, color=WHITE),
    ]
    return elems, details


def d_no(_):
    c, r, t = 16, 6.6, 2.4
    off = r * math.cos(math.radians(45))
    return [
        circle(c, c, r, w=t, fill=False),
        line((c - off, c - off), (c + off, c + off), t),
    ], []


def d_double(_):
    return double_arrow(), []


def d_move(_):
    c, L, hl, hh, w = 16, 9.0, 3.6, 3.2, 1.7
    e = [line((c - L + hl - 0.4, c), (c + L - hl + 0.4, c), w),
         line((c, c - L + hl - 0.4), (c, c + L - hl + 0.4), w)]
    e += [
        poly([(c, c - L), (c - hh, c - L + hl), (c + hh, c - L + hl)], w=0.9),
        poly([(c, c + L), (c - hh, c + L - hl), (c + hh, c + L - hl)], w=0.9),
        poly([(c - L, c), (c - L + hl, c - hh), (c - L + hl, c + hh)], w=0.9),
        poly([(c + L, c), (c + L - hl, c - hh), (c + L - hl, c + hh)], w=0.9),
    ]
    # outline-only disc behind the centre: fills the small gaps between arms
    return [circle(c, c, 4.6, color=None)] + e, []


def d_up(_):
    c, tip, hl, hh = 16, 6.0, 5.6, 4.6
    return [
        line((c, tip + hl - 0.5), (c, 24.5), 2.0),
        poly([(c, tip), (c - hh, tip + hl), (c + hh, tip + hl)], w=1.1),
    ], []


def d_hand(_):
    return hand_shape()


def d_pin(_):
    elems, details = hand_shape()
    cx, cy, r = 22.4, 19.6, 3.0
    # teardrop: circle on top of a point
    k = r * 0.72
    drop = (f"M{fmt(cx)} {fmt(cy + r + 2.7)} L{fmt(cx - k)} {fmt(cy + k * 0.95)} "
            f"A{fmt(r)} {fmt(r)} 0 1 1 {fmt(cx + k)} {fmt(cy + k * 0.95)} Z")
    elems = elems + [path(drop, w=0.8)]
    details = details + [circle(cx, cy, 1.25, color=WHITE)]
    return elems, details


def d_person(_):
    elems, details = hand_shape()
    cx = 22.6
    elems = elems + [
        circle(cx, 18.7, 1.95),
        path(f"M{fmt(cx - 3.7)} 25.6 C{fmt(cx - 3.7)} 21.7 {fmt(cx + 3.7)} 21.7 "
             f"{fmt(cx + 3.7)} 25.6 Z", w=0.8),
    ]
    return elems, details


C = (16, 16)
CURSORS = [
    Cursor("pointer", "Arrow", "Sélection normale", TIP, d_arrow),
    Cursor("help", "Help", "Aide à la sélection", TIP, d_help),
    Cursor("working", "AppStarting", "Traitement en arrière-plan", TIP, d_working,
           frames=18, jiffies=3, sizes=[32, 48, 64, 96]),
    Cursor("busy", "Wait", "Occupé", C, d_busy, frames=18, jiffies=3, sizes=[32, 48, 64, 96]),
    Cursor("precision", "Crosshair", "Précision de la sélection", C, d_cross),
    Cursor("text", "IBeam", "Sélection de texte", C, d_text),
    Cursor("handwriting", "NWPen", "Stylet", rotate_point((6.5, 16.0), PEN_ANGLE), d_pen,
           transform=f"rotate({PEN_ANGLE} 16 16)"),
    Cursor("unavailable", "No", "Non disponible", C, d_no),
    Cursor("vert", "SizeNS", "Redimensionnement vertical", C, d_double, transform="rotate(90 16 16)"),
    Cursor("horz", "SizeWE", "Redimensionnement horizontal", C, d_double),
    Cursor("dgn1", "SizeNWSE", "Redimensionnement diagonal 1", C, d_double, transform="rotate(45 16 16)"),
    Cursor("dgn2", "SizeNESW", "Redimensionnement diagonal 2", C, d_double, transform="rotate(-45 16 16)"),
    Cursor("move", "SizeAll", "Déplacer", C, d_move),
    Cursor("alternate", "UpArrow", "Autre sélection", (16, 6.0), d_up),
    Cursor("link", "Hand", "Sélection de lien", HAND_HOTSPOT, d_hand),
    Cursor("pin", "Pin", "Sélection d'un emplacement", HAND_HOTSPOT, d_pin),
    Cursor("person", "Person", "Sélection d'une personne", HAND_HOTSPOT, d_person),
]
