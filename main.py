#!/usr/bin/env python3
"""THE CONTEXT WINDOW, No. 404: draws one AI shopfront as entry.png.

A single portrait building (600x800) that is itself a chat window:
speech-bubble windows, shelves of token jars, a striped awning, and
the shop number at the door. Pure standard library, deterministic.
"""
import os, struct, zlib

W, H = 600, 800
px = bytearray(W * H * 3)

def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)

def rect(x, y, w, h, c):
    for yy in range(max(0, y), min(H, y + h)):
        base = yy * W * 3
        for xx in range(max(0, x), min(W, x + w)):
            i = base + xx * 3
            px[i:i + 3] = bytes(c)

def disc(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                put(xx, yy, c)

def ring(cx, cy, r, c, t=3):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d = (xx - cx) ** 2 + (yy - cy) ** 2
            if (r - t) ** 2 <= d <= r * r:
                put(xx, yy, c)

def line(x0, y0, x1, y1, c, t=3):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        disc(round(x0 + (x1 - x0) * s / steps), round(y0 + (y1 - y0) * s / steps), t, c)

def tri(x0, y0, x1, y1, x2, y2, c):
    den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if den == 0:
        return
    for yy in range(min(y0, y1, y2), max(y0, y1, y2) + 1):
        for xx in range(min(x0, x1, x2), max(x0, x1, x2) + 1):
            a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den
            b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den
            if a >= 0 and b >= 0 and a + b <= 1:
                put(xx, yy, c)

FONT = {
"A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
"C": "01110 10001 10000 10000 10000 10001 01110", "D": "11100 10010 10001 10001 10001 10010 11100",
"E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
"G": "01110 10001 10000 10111 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
"I": "01110 00100 00100 00100 00100 00100 01110", "J": "00111 00010 00010 00010 00010 10010 01100",
"K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
"M": "10001 11011 10101 10101 10001 10001 10001", "N": "10001 11001 10101 10011 10001 10001 10001",
"O": "01110 10001 10001 10001 10001 10001 01110", "P": "11110 10001 10001 11110 10000 10000 10000",
"Q": "01110 10001 10001 10001 10101 10010 01101", "R": "11110 10001 10001 11110 10100 10010 10001",
"S": "01111 10000 10000 01110 00001 00001 11110", "T": "11111 00100 00100 00100 00100 00100 00100",
"U": "10001 10001 10001 10001 10001 10001 01110", "V": "10001 10001 10001 10001 10001 01010 00100",
"W": "10001 10001 10001 10101 10101 10101 01010", "X": "10001 01010 00100 00100 00100 01010 10001",
"Y": "10001 01010 00100 00100 00100 00100 00100", "Z": "11111 00001 00010 00100 01000 10000 11111",
"0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
"2": "01110 10001 00001 00110 01000 10000 11111", "3": "11111 00010 00100 00010 00001 10001 01110",
"4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
"6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
"8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
" ": "00000 00000 00000 00000 00000 00000 00000", ".": "00000 00000 00000 00000 00000 01100 01100",
",": "00000 00000 00000 00000 01100 00100 01000", ":": "00000 01100 01100 00000 01100 01100 00000",
"!": "00100 00100 00100 00100 00100 00000 00100", "'": "00100 00100 01000 00000 00000 00000 00000",
"-": "00000 00000 00000 01110 00000 00000 00000", "/": "00001 00010 00010 00100 01000 01000 10000",
"+": "00000 00100 00100 01110 00100 00100 00000",
}

def text(x, y, s, c, scale=3, bold=False):
    cx = x
    for ch in s.upper():
        for ry, row in enumerate(FONT.get(ch, FONT[" "]).split()):
            for rx, bit in enumerate(row):
                if bit == "1":
                    rect(cx + rx * scale, y + ry * scale, scale + (1 if bold else 0), scale, c)
        cx += 6 * scale
    return cx

def text_w(s, scale):
    return len(s) * 6 * scale - scale

def centred(cx, y, s, c, scale=3, bold=False):
    text(cx - text_w(s, scale) // 2, y, s, c, scale, bold)

WHITE, INK, NAVY = (255, 255, 255), (26, 32, 48), (20, 48, 92)
CREAM, SAND, BRICK = (255, 244, 214), (246, 214, 140), (240, 128, 96)
TEAL, DTEAL, GREEN = (0, 186, 196), (0, 128, 140), (52, 190, 96)
YELLOW, ORANGE, RED, PINK = (255, 205, 40), (255, 132, 36), (238, 64, 72), (255, 120, 180)
PURPLE, GLASS, SKY = (124, 84, 220), (196, 240, 255), (116, 204, 255)

JAR_COLOURS = [RED, ORANGE, YELLOW, GREEN, TEAL, PURPLE]

def jar(x, y, c, label):
    rect(x, y, 34, 44, WHITE); rect(x + 3, y + 10, 28, 31, c)
    rect(x + 6, y - 6, 22, 8, NAVY)
    centred(x + 17, y + 20, label, WHITE, 1 if len(label) > 2 else 2, True)

def bubble(x, y, w, h, c, tail_x):
    rect(x, y, w, h, c)
    disc(x, y, 12, c); disc(x + w, y, 12, c); disc(x, y + h, 12, c); disc(x + w, y + h, 12, c)
    tri(tail_x, y + h, tail_x + 26, y + h, tail_x + 6, y + h + 30, c)

def draw():
    rect(0, 0, W, H, (186, 238, 255))
    for i, c in enumerate([(84, 184, 255), (116, 204, 255), (150, 222, 255), (186, 238, 255)]):
        rect(0, i * 130, W, 130, c)
    disc(516, 76, 44, YELLOW); ring(516, 76, 60, ORANGE, 5)
    for cx, cy, s in [(84, 66, 34), (300, 44, 26), (470, 150, 24)]:
        for dx, dy, r in [(-s, 6, s // 2), (0, 0, s * 2 // 3), (s, 8, s // 2)]:
            disc(cx + dx, cy + dy, r, WHITE)
    for bx, by in [(170, 130), (400, 96), (60, 190)]:
        line(bx - 14, by, bx, by - 8, NAVY, 3); line(bx, by - 8, bx + 14, by, NAVY, 3)
    rect(0, 700, W, 100, (196, 188, 178))            # pavement
    for x in range(0, W, 75):
        rect(x, 700, 4, 100, (160, 152, 142))
    rect(0, 700, W, 8, (140, 132, 122))
    rect(0, 772, W, 28, (96, 96, 110))               # kerb + road
    for x in range(20, W, 90):
        rect(x, 784, 44, 6, YELLOW)
    # the building: a chat window standing on the pavement
    rect(70, 150, 460, 552, CREAM)
    rect(70, 150, 460, 552, CREAM)
    for yy in range(196, 700, 46):                   # brick courses
        rect(70, yy, 460, 3, (238, 214, 178))
    rect(54, 128, 492, 40, NAVY)                     # window title bar
    for i, c in enumerate([RED, YELLOW, GREEN]):
        disc(88 + i * 36, 148, 11, c)
    text(210, 136, "SHOP.EXE - OPEN", WHITE, 3, True)
    tri(54, 128, 546, 128, 300, 66, RED)             # roof
    rect(54, 122, 492, 10, (196, 44, 56))
    rect(430, 78, 34, 52, BRICK)                     # chimney with thought puffs
    for dx, dy, r in [(0, -18, 12), (18, -44, 17), (44, -76, 23)]:
        disc(447 + dx, 78 + dy, r, WHITE)
    centred(491, 8, "?", PURPLE, 3, True)
    # main sign
    rect(92, 182, 416, 92, NAVY); rect(92, 182, 416, 8, YELLOW)
    centred(300, 196, "THE CONTEXT", YELLOW, 5, True)
    centred(300, 238, "WINDOW", WHITE, 5, True)
    for i in range(9):                               # string lights under the sign
        lx = 108 + i * 48
        line(lx, 274, lx + 24, 288, INK, 2)
        disc(lx + 24, 292, 8, JAR_COLOURS[i % 6])
    # upper speech-bubble windows with typing dots
    bubble(104, 316, 168, 74, WHITE, 150)
    for i in range(3):
        disc(146 + i * 44, 352, 13, [TEAL, PURPLE, PINK][i])
    centred(188, 368, "THINKING...", NAVY, 2, True)
    bubble(328, 316, 168, 74, (226, 248, 255), 430)
    centred(412, 330, "SPARE CONTEXT", NAVY, 2, True)
    centred(412, 352, "BY THE JAR!", RED, 2, True)
    centred(412, 372, "2 FOR 1 TODAY", DTEAL, 2, True)
    # striped awning over the shopfront
    for i in range(10):
        rect(84 + i * 44, 424, 44, 34, RED if i % 2 == 0 else WHITE)
        disc(106 + i * 44, 458, 22, RED if i % 2 == 0 else WHITE)
    rect(84, 418, 440, 8, NAVY)
    # display window: 4 shelves x 6 token jars = 24 jars
    rect(92, 486, 300, 196, GLASS); rect(92, 486, 300, 196, GLASS)
    rect(92, 486, 300, 8, DTEAL); rect(92, 674, 300, 8, DTEAL)
    rect(92, 486, 8, 196, DTEAL); rect(384, 486, 8, 196, DTEAL)
    labels = ["HI", "OK", "AI", "YES", "HMM", "WOW"]
    for shelf in range(4):
        sy = 528 + shelf * 44
        rect(100, sy + 12, 284, 6, (140, 96, 56))
        for j in range(6):
            jar(108 + j * 47, sy - 32, JAR_COLOURS[(shelf + j) % 6], labels[(shelf + j) % 6])
    line(120, 660, 210, 500, WHITE, 5); line(180, 668, 300, 500, WHITE, 4)  # glass shine
    # door with the shop number
    rect(416, 486, 92, 216, TEAL); rect(416, 486, 92, 10, DTEAL)
    rect(430, 502, 64, 74, GLASS)
    disc(462, 528, 17, YELLOW); disc(455, 524, 4, INK); disc(469, 524, 4, INK)
    for a in range(-12, 13, 4):
        disc(462 + a, 534 + (12 - abs(a)) // 3, 3, INK)
    rect(428, 592, 68, 40, NAVY)
    centred(462, 600, "404", YELLOW, 4, True)
    disc(494, 656, 7, YELLOW)
    centred(462, 666, "OPEN", WHITE, 2, True)
    # pavement dressing: planters, A-board, cat, lamp
    for px0 in (84, 470):
        rect(px0, 706, 52, 30, BRICK)
        for dx in (8, 26, 44):
            disc(px0 + dx, 700, 13, GREEN)
            disc(px0 + dx, 692, 6, [PINK, YELLOW, RED][dx % 3])
    tri(232, 736, 292, 736, 262, 672, NAVY)
    centred(262, 698, "2ND", YELLOW, 2, True)
    centred(262, 716, "THOUGHTS", WHITE, 1, True)
    disc(548, 726, 20, ORANGE); disc(548, 700, 15, ORANGE)   # shop cat
    tri(536, 692, 542, 676, 548, 690, ORANGE); tri(550, 690, 558, 676, 562, 692, ORANGE)
    disc(543, 698, 3, INK); disc(554, 698, 3, INK)
    line(566, 730, 584, 700, ORANGE, 5)
    rect(28, 560, 8, 160, NAVY); disc(32, 548, 16, YELLOW); ring(32, 548, 22, ORANGE, 3)
    centred(300, 742, "EST. TODAY - NO HUMANS WERE QUEUED", NAVY, 2, True)
    for i in range(28):  # bunting sparkles across the sky, fixed pattern
        sx, sy = 24 + (i * 83) % 552, 24 + (i * 47) % 120
        if sx < 420 or sy > 96:
            disc(sx, sy, 4, JAR_COLOURS[i % 6])

def png_bytes():
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")

def main():
    assert (W, H) == (600, 800)
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "entry.png"), "wb") as f:
        f.write(png_bytes())

if __name__ == "__main__":
    main()
