"""Images for the README (docs/): banner, cursor sheet, animation, real size.

Called by build.py. Everything is rendered from the same SVG as the cursors,
so the pictures always match the files in dist/.
"""

from PIL import Image, ImageDraw, ImageFont

from design import CURSORS

LABELS = {
    "pointer": "Normal select", "help": "Help select", "working": "Working in background",
    "busy": "Busy", "precision": "Precision select", "text": "Text select",
    "handwriting": "Handwriting", "unavailable": "Unavailable", "vert": "Vertical resize",
    "horz": "Horizontal resize", "dgn1": "Diagonal resize 1", "dgn2": "Diagonal resize 2",
    "move": "Move", "alternate": "Alternate select", "link": "Link select",
    "pin": "Location select", "person": "Person select",
}

THEMES = {
    "light": {"bg": "#f5f5f7", "card": "#ffffff", "fg": "#1d1d1f", "muted": "#6e6e73"},
    "dark": {"bg": "#000000", "card": "#1c1c1e", "fg": "#f5f5f7", "muted": "#a1a1a6"},
}

BY_KEY = {c.key: c for c in CURSORS}


def font(size, weight="regular"):
    files = {"regular": ["segoeui.ttf"], "semibold": ["seguisb.ttf", "segoeuib.ttf"],
             "bold": ["segoeuib.ttf"]}[weight] + ["arial.ttf"]
    for f in files:
        try:
            return ImageFont.truetype(f"C:/Windows/Fonts/{f}", size)
        except OSError:
            pass
    return ImageFont.load_default()


def frame_of(c):
    return 4 if c.animated else 0


def paste_centered(img, cur, cx, cy):
    """Paste a cursor so its visible shape (not its canvas) is centred on cx, cy."""
    l, t, r, b = cur.getchannel("A").point(lambda a: 255 if a > 24 else 0).getbbox()
    img.alpha_composite(cur, (round(cx - (l + r) / 2), round(cy - (t + b) / 2)))


def rounded(d, box, r, fill):
    d.rounded_rectangle(box, r, fill=fill)


def banner(render, path, theme):
    """Title on the left, a 3x2 card of cursors on the right."""
    t = THEMES[theme]
    W, H = 1600, 560
    img = Image.new("RGBA", (W, H), t["bg"])
    d = ImageDraw.Draw(img)
    d.text((110, 170), "Silk", fill=t["fg"], font=font(150, "semibold"))
    d.text((116, 360), "Smooth, minimal black cursors", fill=t["muted"], font=font(40))
    d.text((116, 412), "for Windows 10 and 11", fill=t["muted"], font=font(40))

    keys = ["pointer", "link", "text", "busy", "move", "precision"]
    cell, px = 190, 128
    x0, y0 = W - 110 - 3 * cell, (H - 2 * cell) // 2
    rounded(d, (x0 - 20, y0 - 20, x0 + 3 * cell + 20, y0 + 2 * cell + 20), 44, t["card"])
    for i, k in enumerate(keys):
        c = BY_KEY[k]
        paste_centered(img, render(c, frame_of(c), px),
                       x0 + (i % 3) * cell + cell / 2, y0 + (i // 3) * cell + cell / 2)
    img.convert("RGB").save(path)


def sheet(render, path, cols=6):
    """Every cursor with its English name, on a light and a dark band."""
    cell_w, cell_h, px = 270, 200, 96
    rows = -(-len(CURSORS) // cols)
    W, H = cols * cell_w, rows * cell_h * 2
    img = Image.new("RGBA", (W, H), "#ffffff")
    d = ImageDraw.Draw(img)
    d.rectangle([0, rows * cell_h, W, H], fill="#1c1c1e")
    f = font(24)
    for band, fg in enumerate(("#6e6e73", "#a1a1a6")):
        for i, c in enumerate(CURSORS):
            x = (i % cols) * cell_w
            y = band * rows * cell_h + (i // cols) * cell_h
            paste_centered(img, render(c, frame_of(c), px), x + cell_w / 2, y + 28 + px / 2)
            label = LABELS[c.key]
            tw = d.textlength(label, font=f)
            d.text((x + (cell_w - tw) / 2, y + 28 + px + 18), label, fill=fg, font=f)
    img.convert("RGB").save(path)


def animation(render, path, px=96):
    """Busy and Working spinners, on light and dark."""
    keys = ["busy", "working"]
    n = BY_KEY["busy"].frames
    pad, gap = 36, 24
    tile = px + 2 * pad
    W = 2 * (2 * tile + gap) + 3 * gap
    H = tile + 2 * gap
    # one offset per cursor, from frame 0, so the spinner does not jitter
    offset = {}
    for k in keys:
        l, t, r, b = render(BY_KEY[k], 0, px).getchannel("A").point(
            lambda a: 255 if a > 24 else 0).getbbox()
        offset[k] = (round(tile / 2 - (l + r) / 2), round(tile / 2 - (t + b) / 2))
    frames = []
    for f in range(n):
        img = Image.new("RGBA", (W, H), "#ffffff")
        d = ImageDraw.Draw(img)
        x = gap
        for theme in ("light", "dark"):
            for k in keys:
                rounded(d, (x, gap, x + tile, gap + tile), 28,
                        "#f5f5f7" if theme == "light" else "#1c1c1e")
                img.alpha_composite(render(BY_KEY[k], f, px),
                                    (x + offset[k][0], gap + offset[k][1]))
                x += tile + gap
            x += gap
        frames.append(img.convert("RGB"))
    ms = round(BY_KEY["busy"].jiffies * 1000 / 60)
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=ms, loop=0,
                   optimize=True)


def real_size(render, path):
    """All cursors at 32 px, i.e. their size on a 100 % display."""
    px, step, pad = 32, 44, 16
    W = len(CURSORS) * step + 2 * pad - (step - px)
    H = 2 * (px + 2 * pad)
    img = Image.new("RGBA", (W, H), "#ffffff")
    ImageDraw.Draw(img).rectangle([0, H // 2, W, H], fill="#1c1c1e")
    for band in range(2):
        for i, c in enumerate(CURSORS):
            img.alpha_composite(render(c, frame_of(c), px),
                                (pad + i * step, band * (H // 2) + pad))
    img.convert("RGB").save(path)


def make_all(render, docs):
    banner(render, docs / "banner-light.png", "light")
    banner(render, docs / "banner-dark.png", "dark")
    sheet(render, docs / "cursors.png")
    animation(render, docs / "animation.gif")
    real_size(render, docs / "real-size.png")
