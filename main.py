#!/usr/bin/env python3
"""The World Today - Thursday 26 November 2026.

Sums up 26 November 2026 world news in one 1024x1024 image: a broadsheet
front page drawn pixel by pixel with the Python standard library only.
Deterministic: no network, no randomness, no clock. Running it twice
produces byte-identical output.
"""

import binascii
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (246, 241, 231)
PANEL = (255, 253, 248)
INK = (24, 24, 28)
RED = (176, 32, 32)
NAVY = (28, 52, 96)
TEAL = (18, 110, 110)
GRAY = (96, 96, 96)
RULE = (60, 60, 60)

# 5x7 bitmap font. Each glyph is 7 rows; each row is a 5-bit number,
# most significant bit = leftmost pixel. Text is upper-cased before drawing.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1C, 0x12, 0x11, 0x11, 0x11, 0x12, 0x1C),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1E, 0x01, 0x01, 0x0E, 0x01, 0x01, 0x1E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    "+": (0, 0x04, 0x04, 0x0E, 0x04, 0x04, 0),
    "%": (0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x06, 0x04, 0, 0x04),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
}

px = bytearray(W * H * 3)
CLIP = None  # (x, y, w, h) or None


def set_clip(x, y, w, h):
    global CLIP
    CLIP = (x, y, w, h)


def clear_clip():
    global CLIP
    CLIP = None


def set_pixel(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i] = color[0]
        px[i + 1] = color[1]
        px[i + 2] = color[2]


def fill_rect(x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if CLIP is not None:
        cx, cy, cw, ch = CLIP
        x0 = max(x0, cx)
        y0 = max(y0, cy)
        x1 = min(x1, cx + cw)
        y1 = min(y1, cy + ch)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        px[i:i + len(row)] = row


def border_rect(x, y, w, h, color, t=2):
    fill_rect(x, y, w, t, color)
    fill_rect(x, y + h - t, w, t, color)
    fill_rect(x, y, t, h, color)
    fill_rect(x + w - t, y, t, h, color)


def fill_circle(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        dy = yy - cy
        span = int((r * r - dy * dy) ** 0.5)
        fill_rect(cx - span, yy, span * 2 + 1, 1, color)


def fill_triangle(x0, y0, x1, y1, x2, y2, color):
    min_y = min(y0, y1, y2)
    max_y = max(y0, y1, y2)
    pts = [(x0, y0), (x1, y1), (x2, y2)]
    for yy in range(min_y, max_y + 1):
        xs = []
        for i in range(3):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % 3]
            if ay == by:
                continue
            if min(ay, by) <= yy <= max(ay, by):
                xs.append(ax + (bx - ax) * (yy - ay) // (by - ay))
        if len(xs) >= 2:
            fill_rect(min(xs), yy, max(xs) - min(xs) + 1, 1, color)


def char_w(scale):
    return 6 * scale


def text_w(s, scale):
    return len(s) * char_w(scale) - scale


def draw_text(x, y, s, scale, color):
    s = s.upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    fill_rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += char_w(scale)
    return cx


def draw_centered(y, s, scale, color):
    draw_text((W - text_w(s, scale)) // 2, y, s, scale, color)


def wrap(s, scale, max_w):
    words = s.upper().split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(x, y, s, scale, color, max_w, leading=None):
    if leading is None:
        leading = 9 * scale
    for line in wrap(s, scale, max_w):
        draw_text(x, y, line, scale, color)
        y += leading
    return y


def panel(x, y, w, h, kicker, kicker_color, headline, body,
          headline_scale=2, body_scale=2):
    fill_rect(x, y, w, h, PANEL)
    border_rect(x, y, w, h, RULE, 2)
    pad = 12
    set_clip(x + 3, y + 3, w - 6, h - 6)
    cy = y + pad
    draw_text(x + pad, cy, kicker, 2, kicker_color)
    cy += 22
    cy = draw_wrapped(x + pad, cy, headline, headline_scale, INK, w - 2 * pad,
                      leading=9 * headline_scale)
    cy += 4
    draw_wrapped(x + pad, cy, body, body_scale, INK, w - 2 * pad,
                 leading=9 * body_scale)
    clear_clip()


def hero_art(x, y, w, h):
    set_clip(x, y, w, h)
    # Evening sky in horizontal bands.
    bands = [(30, 34, 58), (38, 40, 64), (52, 48, 66), (74, 56, 62),
             (104, 66, 56), (138, 78, 52)]
    bh = h // len(bands) + 1
    for i, c in enumerate(bands):
        fill_rect(x, y + i * bh, w, bh, c)
    horizon = y + h - 64
    # Low sun glow, high in the sky at left.
    fill_circle(x + 84, y + 44, 20, (232, 140, 60))
    fill_circle(x + 84, y + 44, 13, (246, 178, 84))
    # Skyline silhouettes with lit windows.
    dark = (18, 20, 30)
    buildings = [(0, 70, 60), (58, 46, 96), (112, 64, 52), (188, 40, 84),
                 (236, 56, 64), (300, 44, 104), (352, 62, 58), (420, 48, 88),
                 (476, 66, 50), (548, 72, 72)]
    for bx, bw, bhgt in buildings:
        fill_rect(x + bx, horizon - bhgt, bw, bhgt, dark)
        for wy in range(horizon - bhgt + 8, horizon - 8, 14):
            for wx in range(x + bx + 6, x + bx + bw - 6, 12):
                if (wx * 7 + wy * 13) % 5 == 0:
                    fill_rect(wx, wy, 4, 6, (240, 200, 110))
    # Road.
    fill_rect(x, horizon, w, h - (horizon - y), (40, 40, 44))
    for dx in range(x + 10, x + w - 30, 44):
        fill_rect(dx, horizon + 30, 24, 4, (220, 200, 120))
    # Tanker truck: tank body, cab, wheels.
    tx = x + 150
    ty = horizon - 46
    fill_rect(tx, ty, 210, 34, (150, 152, 158))
    fill_circle(tx, ty + 17, 17, (150, 152, 158))
    fill_circle(tx + 210, ty + 17, 17, (150, 152, 158))
    fill_rect(tx + 226, ty + 6, 44, 28, (110, 60, 50))
    fill_rect(tx + 232, ty + 10, 20, 12, (180, 205, 220))
    fill_circle(tx + 36, ty + 38, 11, (16, 16, 18))
    fill_circle(tx + 176, ty + 38, 11, (16, 16, 18))
    fill_circle(tx + 246, ty + 38, 11, (16, 16, 18))
    # Flames over the tank.
    flames = [(180, 0, 46), (225, -14, 58), (268, -4, 42), (305, -20, 64),
              (345, -8, 48)]
    for fx, fy, fh in flames:
        fill_triangle(x + fx - 16, ty + 6, x + fx + 16, ty + 6,
                      x + fx, ty + fy - fh, (214, 84, 30))
        fill_triangle(x + fx - 10, ty + 6, x + fx + 10, ty + 6,
                      x + fx, ty + fy - fh + 14, (240, 150, 40))
        fill_triangle(x + fx - 5, ty + 6, x + fx + 5, ty + 6,
                      x + fx, ty + fy - fh + 26, (250, 210, 90))
    # Smoke, kept inside the panel by the clip.
    for sx, sy, sr in [(250, -78, 16), (282, -98, 20), (322, -118, 24),
                       (368, -136, 28)]:
        fill_circle(x + sx, ty + sy, sr, (70, 70, 76))
        fill_circle(x + sx + 12, ty + sy + 5, sr - 5, (88, 88, 94))
    clear_clip()
    border_rect(x, y, w, h, RULE, 2)


def build():
    fill_rect(0, 0, W, H, PAPER)
    M = 30
    # Masthead.
    draw_centered(24, "THE WORLD TODAY", 7, INK)
    draw_centered(84, "THURSDAY 26 NOVEMBER 2026 - WORLD NEWS IN ONE IMAGE", 2, GRAY)
    fill_rect(M, 112, W - 2 * M, 3, INK)
    fill_rect(M, 119, W - 2 * M, 1, INK)

    # Hero block.
    hx, hy, hw = M, 132, 620
    hero_art(hx, hy, hw, 220)
    cy = hy + 232
    draw_text(hx, cy, "EGYPT - MIDDLE EAST", 2, RED)
    cy += 22
    cy = draw_wrapped(hx, cy, "CAIRO FUEL TANKER FIRE KILLS 31", 4, INK, hw,
                      leading=38)
    cy += 2
    draw_wrapped(hx, cy,
                 "A fuel tanker overturned on Cairo's Ring Road in El "
                 "Warraq, Giza, and exploded, killing 31 people and "
                 "injuring 21. The fire engulfed 27 vehicles. The health "
                 "minister said the toll was preliminary.",
                 2, INK, hw)

    # Right rail: three stories.
    rx, rw = 666, 328
    panel(rx, 132, rw, 138, "UNITED STATES - TRADE", NAVY,
          "US PROPOSES NEW TARIFFS ON 14 PARTNERS",
          "Duties up to 20% on China, EU, Japan and India.")
    panel(rx, 278, rw, 138, "NORTH KOREA", RED,
          "KIM SHOWS OFF NEW NUCLEAR WARHEADS",
          "Kim Jong Un inspected new nuclear warheads in a fresh show "
          "of force.")
    panel(rx, 424, rw, 138, "EUROPE - UKRAINE WAR", NAVY,
          "MERZ: RUSSIA WANTS MORE THAN UKRAINE",
          "Chancellor Merz warned Moscow's aims go beyond Ukraine.")

    # Middle row: three stories.
    panel(30, 578, 312, 214, "SPACE - TECHNOLOGY", TEAL,
          "SPACEX GETS OK FOR ORBITAL DATA CENTERS",
          "Regulators approved SpaceX plans to put data centers in "
          "orbit, a first step toward computing in space powered by "
          "constant sunlight.")
    panel(356, 578, 312, 214, "ASIA - SPACE", TEAL,
          "JAXA AND INDIA TEAM UP ON MOON WATER ROVER",
          "Japan and India will jointly search for water ice near the "
          "Moon's south pole with a new rover, hunting a resource that "
          "could fuel lunar bases.")
    panel(682, 578, 312, 214, "HONG KONG", RED,
          "CITY REMEMBERS 168 FIRE VICTIMS",
          "Hong Kong held memorials for the 168 people killed in last "
          "year's tower fire, as families pressed for answers and safer "
          "buildings.")

    # Bottom row: Africa panel + also-today list.
    panel(30, 808, 620, 144, "AFRICA - SECURITY", NAVY,
          "INSURGENTS TURN TO ATTACK DRONES IN THE SAHEL",
          "Armed groups in the Sahel are fielding weaponised drones, "
          "officials warn, changing the fight across the region and "
          "forcing armies to rethink air defence.")
    ax, ay, aw, ah = 666, 808, 328, 144
    fill_rect(ax, ay, aw, ah, PANEL)
    border_rect(ax, ay, aw, ah, RULE, 2)
    draw_text(ax + 12, ay + 12, "ALSO TODAY", 2, RED)
    items = ["NY PARADE OFF IN STORM",
             "BANGLADESH PAY UP 36%",
             "UK EU DEAL TO PARLIAMENT"]
    iy = ay + 40
    for item in items:
        fill_rect(ax + 12, iy + 4, 6, 6, RED)
        draw_text(ax + 26, iy, item, 2, INK)
        iy += 26

    # Footer.
    fill_rect(M, 966, W - 2 * M, 2, INK)
    draw_centered(978, "THE WORLD TODAY - THURSDAY 26 NOVEMBER 2026", 2, GRAY)


def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data +
            struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF))


def encode_png():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    build()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(encode_png())


if __name__ == "__main__":
    main()
