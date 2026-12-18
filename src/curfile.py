"""Writers for Windows .cur (static) and .ani (animated) cursor files.

Images are stored as 32-bit BGRA DIBs (with alpha), the format every Windows
version since XP reads. One file holds several sizes; Windows picks the one
that matches the display scaling.
"""

import struct
from PIL import Image


def _dib(img: Image.Image) -> bytes:
    img = img.convert("RGBA")
    w, h = img.size
    xor = img.transpose(Image.FLIP_TOP_BOTTOM).tobytes("raw", "BGRA")
    row = ((w + 31) // 32) * 4
    alpha = img.transpose(Image.FLIP_TOP_BOTTOM).getchannel("A").tobytes()
    mask = bytearray()
    for y in range(h):
        bits = bytearray(row)
        for x in range(w):
            if alpha[y * w + x] == 0:          # fully transparent -> mask bit set
                bits[x >> 3] |= 0x80 >> (x & 7)
        mask += bits
    header = struct.pack("<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0,
                         len(xor) + len(mask), 0, 0, 0, 0)
    return header + xor + bytes(mask)


def cur_bytes(images):
    """images: list of (PIL image, (hotspot_x, hotspot_y)) - one per size."""
    n = len(images)
    out = struct.pack("<HHH", 0, 2, n)
    offset = 6 + 16 * n
    entries, blobs = b"", b""
    for img, (hx, hy) in images:
        w, h = img.size
        data = _dib(img)
        entries += struct.pack("<BBBBHHII", w % 256, h % 256, 0, 0,
                               int(hx), int(hy), len(data), offset)
        offset += len(data)
        blobs += data
    return out + entries + blobs


def _chunk(cid: bytes, data: bytes) -> bytes:
    pad = b"\0" if len(data) % 2 else b""
    return cid + struct.pack("<I", len(data)) + data + pad


def ani_bytes(frames, jiffies, title="", author=""):
    """frames: list of .cur file bytes; jiffies: frame duration (1/60 s)."""
    n = len(frames)
    anih = struct.pack("<9I", 36, n, n, 0, 0, 0, 0, jiffies, 1)  # 1 = AF_ICON
    body = b"ACON"
    if title or author:
        info = b"INFO"
        if title:
            info += _chunk(b"INAM", title.encode("ascii", "replace") + b"\0")
        if author:
            info += _chunk(b"IART", author.encode("ascii", "replace") + b"\0")
        body += _chunk(b"LIST", info)
    body += _chunk(b"anih", anih)
    body += _chunk(b"LIST", b"fram" + b"".join(_chunk(b"icon", f) for f in frames))
    return b"RIFF" + struct.pack("<I", len(body)) + body
