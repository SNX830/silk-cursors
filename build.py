"""Build the Silk cursor pack.

    python build.py

Writes dist/Silk/ (cursor files + install.inf) and the README images in docs/.
Needs: pip install pillow resvg-py
"""

import io
import math
import sys
from pathlib import Path

import resvg_py
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent / "src"))
from design import CURSORS, GRID, to_svg  # noqa: E402
from curfile import ani_bytes, cur_bytes  # noqa: E402
import showcase  # noqa: E402

ROOT = Path(__file__).parent
DIST = ROOT / "dist" / "Silk"
DOCS = ROOT / "docs"
SCHEME = "Silk"
VERSION = "1.0.1"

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
    # bytes, not write_text: on Windows write_text would turn \r\n into \r\r\n
    (DIST / "install.inf").write_bytes(("\r\n".join(lines) + "\r\n").encode("ascii"))


def main():
    DIST.mkdir(parents=True, exist_ok=True)
    DOCS.mkdir(exist_ok=True)
    for c in CURSORS:
        n = build_cursor(c)
        print(f"{file_name(c):<16} {n / 1024:7.1f} KB")
    write_inf()
    showcase.make_all(render, DOCS)
    print("done ->", DIST)


if __name__ == "__main__":
    main()
