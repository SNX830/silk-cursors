"""Build the Silk cursor pack.

    python build.py

Writes dist/Silk/ (cursor files + install.inf) and docs/preview.png.
Needs: pip install pillow resvg-py
"""

import io
import math
import sys
from pathlib import Path

import resvg_py
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent / "src"))
from design import CURSORS, GRID, to_svg  # noqa: E402
from curfile import ani_bytes, cur_bytes  # noqa: E402

ROOT = Path(__file__).parent
DIST = ROOT / "dist" / "Silk"
DOCS = ROOT / "docs"
SCHEME = "Silk"
VERSION = "1.0.0"

# Order of the 17 roles in a Windows cursor scheme string.
SCHEME_ORDER = ["Arrow", "Help", "AppStarting", "Wait", "Crosshair", "IBeam",
                "NWPen", "No", "SizeNS", "SizeWE", "SizeNWSE", "SizeNESW",
                "SizeAll", "UpArrow", "Hand", "Pin", "Person"]


def render(cursor, frame, size):
    png = resvg_py.svg_to_bytes(svg_string=to_svg(cursor, frame, size))
    return Image.open(io.BytesIO(bytes(png))).convert("RGBA")


def hotspot(cursor, size):
    s = size / GRID
    # floor: the click lands on the very tip, never a pixel past it
    return (min(size - 1, math.floor(cursor.hotspot[0] * s + 1e-6)),
            min(size - 1, math.floor(cursor.hotspot[1] * s + 1e-6)))


def edge_check(cursor, img):
    """Warn if anything touches the border (it would be clipped)."""
    a = img.getchannel("A")
    w, h = img.size
    border = [a.getpixel((x, 0)) for x in range(w)] + [a.getpixel((x, h - 1)) for x in range(w)]
    border += [a.getpixel((0, y)) for y in range(h)] + [a.getpixel((w - 1, y)) for y in range(h)]
    if max(border) > 8:
        print(f"  ! {cursor.key}: touches the canvas edge at {w}px")


def file_name(c):
    return f"{c.key}.{'ani' if c.animated else 'cur'}"


def build_cursor(c):
    def frame_cur(frame):
        imgs = []
        for size in c.sizes:
            img = render(c, frame, size)
            if frame == 0:
                edge_check(c, img)
            imgs.append((img, hotspot(c, size)))
        return cur_bytes(imgs)

    if c.animated:
        data = ani_bytes([frame_cur(f) for f in range(c.frames)], c.jiffies,
                         title=f"{SCHEME} {c.key}", author=SCHEME)
    else:
        data = frame_cur(0)
    (DIST / file_name(c)).write_bytes(data)
    return len(data)


def write_inf():
    by_role = {c.role: c for c in CURSORS}
    keys = [by_role[r].key for r in SCHEME_ORDER]
    scheme_value = ",".join(f"%10%\\%CUR_DIR%\\%{k}%" for k in keys)
    lines = [
        "; Silk cursors - right-click this file and choose Install.",
        "; Then: Mouse settings > Additional mouse settings > Pointers > Scheme: Silk > Apply.",
        "",
        "[Version]",
        'signature="$CHICAGO$"',
        "",
        "[DefaultInstall]",
        "CopyFiles = Scheme.Cur",
        "AddReg    = Scheme.Reg, Wreg",
        "",
        "[DestinationDirs]",
        'Scheme.Cur = 10,"%CUR_DIR%"',
        "",
        "[Scheme.Reg]",
        f'HKCU,"Control Panel\\Cursors\\Schemes","%SCHEME_NAME%",,"{scheme_value}"',
        "",
        "[Wreg]",
        'HKCU,"Control Panel\\Cursors",,0x00020000,"%SCHEME_NAME%"',
    ]
    for role in SCHEME_ORDER:
        k = by_role[role].key
        lines.append(f'HKCU,"Control Panel\\Cursors",{role},0x00020000,"%10%\\%CUR_DIR%\\%{k}%"')
    lines += ['HKCU,"Control Panel\\Cursors","Scheme Source",0x00010001,1', "",
              "[Scheme.Cur]"]
    lines += [file_name(by_role[r]) for r in SCHEME_ORDER]
    lines += ["", "[Strings]", f'CUR_DIR     = "Cursors\\{SCHEME}"',
              f'SCHEME_NAME = "{SCHEME}"']
    lines += [f'{by_role[r].key:<11} = "{file_name(by_role[r])}"' for r in SCHEME_ORDER]
    (DIST / "install.inf").write_text("\r\n".join(lines) + "\r\n", encoding="utf-8")


def font(size):
    for f in ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def preview(path, scale=2, cols=6):
    """Grid of all cursors at real size x scale, on a light and a dark strip."""
    cell_w, cell_h = 180, 132
    rows = -(-len(CURSORS) // cols)
    W, H = cols * cell_w, rows * cell_h * 2
    sheet = Image.new("RGBA", (W, H), "#ffffff")
    d = ImageDraw.Draw(sheet)
    d.rectangle([0, rows * cell_h, W, H], fill="#1c1c1e")
    f = font(13)
    px = 32 * scale
    for band, (bg, fg) in enumerate((("#ffffff", "#6e6e73"), ("#1c1c1e", "#a1a1a6"))):
        for i, c in enumerate(CURSORS):
            x = (i % cols) * cell_w
            y = band * rows * cell_h + (i // cols) * cell_h
            img = render(c, 4 if c.animated else 0, px)
            sheet.alpha_composite(img, (x + (cell_w - px) // 2, y + 18))
            tw = d.textlength(c.label, font=f)
            if tw > cell_w - 8:
                label = c.label.replace("Redimensionnement", "Redim.")
                tw = d.textlength(label, font=f)
            else:
                label = c.label
            d.text((x + (cell_w - tw) / 2, y + 18 + px + 12), label, fill=fg, font=f)
    sheet.convert("RGB").save(path)


def spinner_gif(path, size=64):
    busy = next(c for c in CURSORS if c.key == "busy")
    frames = []
    for f in range(busy.frames):
        bg = Image.new("RGBA", (size + 16, size + 16), "#ffffff")
        bg.alpha_composite(render(busy, f, size), (8, 8))
        frames.append(bg.convert("RGB"))
    frames[0].save(path, save_all=True, append_images=frames[1:],
                   duration=round(busy.jiffies * 1000 / 60), loop=0)


def main():
    DIST.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(exist_ok=True)
    for c in CURSORS:
        n = build_cursor(c)
        print(f"{file_name(c):<16} {n / 1024:7.1f} KB")
    write_inf()
    preview(DOCS / "preview.png")
    spinner_gif(DOCS / "busy.gif")
    print("done ->", DIST)


if __name__ == "__main__":
    main()
