"""Alarm Cat (u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3).

Pure-stdlib deterministic cartoon: a tiny exhausted alarm clock tries
everything to wake a huge orange cat sleeping in earmuffs. No text at all.
Writes entry.png to MAKEFUN_OUTPUT_DIR (default /output).
Gate: whole PNG, <= 1 MiB, <= 1024x1024.
"""
import math
import os
import struct
import tempfile
import zlib

W = H = 1024
INK = (58, 36, 32)
WALL = (255, 231, 199)
FLOOR = (222, 164, 116)
FLOOR_D = (198, 138, 92)
SKY = (168, 220, 245)
SUN = (255, 196, 64)
CURTAIN = (239, 112, 112)
ORANGE = (247, 145, 44)
ORANGE_D = (217, 105, 28)
CREAM = (255, 240, 214)
PINK = (250, 168, 178)
TEAL = (45, 168, 168)
TEAL_D = (32, 128, 138)
RED = (228, 66, 58)
RED_D = (188, 44, 42)
YELLOW = (255, 205, 66)
GREY = (150, 158, 170)
BLUE = (110, 190, 240)
WHITE = (255, 255, 255)
WOOD = (160, 104, 64)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        x0, x1 = max(0, x0), min(self.w, x1)
        for y in range(max(0, y0), min(self.h, y1)):
            i = (y * self.w + x0) * 3
            self.px[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(cy - ry, cy + ry + 1):
            t = 1 - ((y - cy) / ry) ** 2
            if t < 0:
                continue
            dx = int(rx * math.sqrt(t))
            self.rect(cx - dx, y, cx + dx + 1, y + 1, c)

    def disc(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def oellipse(self, cx, cy, rx, ry, c, t=9):
        self.ellipse(cx, cy, rx, ry, INK)
        self.ellipse(cx, cy, rx - t, ry - t, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                if y1 == y2:
                    continue
                if min(y1, y2) <= y < max(y1, y2):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, int(xs[i + 1]) + 1, y + 1, c)

    def line(self, x1, y1, x2, y2, wdt, c):
        n = max(2, int(math.hypot(x2 - x1, y2 - y1)))
        r = max(1, wdt // 2)
        for i in range(n + 1):
            x = int(x1 + (x2 - x1) * i / n)
            y = int(y1 + (y2 - y1) * i / n)
            self.disc(x, y, r, c)

    def opoly(self, pts, c, t=9):
        self.poly(pts, c)
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            self.line(x1, y1, x2, y2, t, INK)

    def arc(self, cx, cy, rx, ry, a0, a1, wdt, c):
        n = 140
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            self.disc(int(cx + rx * math.cos(a)),
                      int(cy + ry * math.sin(a)), max(1, wdt // 2), c)

    def rrect(self, x0, y0, x1, y1, r, c):
        self.rect(x0 + r, y0, x1 - r, y1, c)
        self.rect(x0, y0 + r, x1, y1 - r, c)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.disc(cx, cy, r, c)

    def orrect(self, x0, y0, x1, y1, r, c, t=9):
        self.rrect(x0, y0, x1, y1, r, INK)
        self.rrect(x0 + t, y0 + t, x1 - t, y1 - t, max(4, r - t), c)


def sweat(cv, x, y, s=1.0, flip=1):
    pts = [(x, y - int(26 * s)), (x + flip * int(15 * s), y + int(8 * s)),
           (x + flip * int(6 * s), y + int(20 * s)),
           (x - flip * int(12 * s), y + int(18 * s)),
           (x - flip * int(14 * s), y + int(2 * s))]
    cv.opoly(pts, BLUE, 6)
    cv.disc(x - flip * 4, y + 4, max(3, int(4 * s)), WHITE)


def draw(cv):
    # --- room ---
    cv.rect(0, 0, W, 800, WALL)
    cv.rect(0, 800, W, H, FLOOR)
    for x in range(60, W, 170):
        cv.line(x, 806, x - 50, H, 5, FLOOR_D)
    cv.line(0, 800, W, 800, 8, INK)

    # --- window with sunrise (top-left) ---
    cv.orrect(56, 52, 356, 368, 26, SKY, 10)
    cv.disc(272, 282, 48, SUN)
    cv.ellipse(150, 356, 88, 30, (140, 205, 140))
    cv.ellipse(282, 360, 70, 26, (118, 190, 128))
    cv.rect(40, 369, 372, 396, WALL)                      # clip hills to frame
    cv.line(56, 368, 356, 368, 10, INK)
    cv.line(56, 60, 56, 368, 10, INK)
    cv.line(356, 60, 356, 368, 10, INK)
    cv.line(206, 62, 206, 358, 10, INK)
    cv.line(66, 210, 346, 210, 10, INK)
    cv.opoly([(56, 52), (128, 52), (104, 250), (56, 300)], CURTAIN, 8)
    cv.opoly([(356, 52), (292, 52), (316, 250), (356, 300)], CURTAIN, 8)

    # rug under clock
    cv.oellipse(235, 905, 215, 62, (245, 190, 150), 8)
    cv.ellipse(235, 905, 150, 38, (250, 212, 175))

    # --- bed (right) ---
    cv.orrect(400, 700, 1006, 884, 40, (205, 232, 242), 10)  # mattress
    cv.orrect(392, 612, 640, 740, 52, WHITE, 10)          # pillow
    cv.ellipse(516, 676, 96, 44, (235, 242, 250))

    # --- CAT: huge, dominating the right ---
    # body
    cv.oellipse(800, 612, 222, 198, ORANGE, 11)
    cv.ellipse(812, 668, 140, 118, CREAM)                 # belly
    for (x, y, ln) in ((700, 478, 52), (782, 448, 58), (866, 462, 54),
                       (936, 520, 48)):
        cv.line(x, y, x + 12, y + ln, 17, ORANGE_D)       # back stripes
    # head
    cv.opoly([(478, 420), (500, 268), (592, 356)], ORANGE, 10)   # ear L
    cv.opoly([(700, 350), (778, 262), (782, 424)], ORANGE, 10)   # ear R
    cv.poly([(502, 392), (514, 312), (562, 362)], PINK)
    cv.poly([(724, 356), (762, 306), (762, 392)], PINK)
    cv.oellipse(632, 500, 192, 172, ORANGE, 11)
    cv.ellipse(632, 566, 118, 88, CREAM)                  # muzzle patch
    for (x, y) in ((560, 352), (632, 340), (704, 352)):
        cv.line(x, y, x, y + 44, 16, ORANGE_D)            # forehead stripes
    # earmuffs: band over head + big teal cups
    cv.arc(632, 492, 196, 182, 195, 345, 30, INK)
    cv.arc(632, 492, 196, 182, 195, 345, 18, TEAL_D)
    cv.oellipse(452, 508, 58, 78, TEAL, 10)
    cv.ellipse(452, 508, 30, 48, TEAL_D)
    cv.oellipse(814, 508, 58, 78, TEAL, 10)
    cv.ellipse(814, 508, 30, 48, TEAL_D)
    # sleeping face: closed happy eyes, tiny nose, content mouth
    cv.arc(548, 492, 40, 30, 15, 165, 11, INK)
    cv.arc(716, 492, 40, 30, 15, 165, 11, INK)
    cv.opoly([(614, 552), (650, 552), (632, 574)], (240, 110, 130), 7)
    cv.arc(608, 576, 26, 20, 10, 150, 9, INK)
    cv.arc(656, 576, 26, 20, 30, 170, 9, INK)
    cv.oellipse(520, 566, 34, 20, PINK, 0)                # blush
    cv.oellipse(744, 566, 34, 20, PINK, 0)
    for (x1, y1, x2, y2) in ((500, 548, 424, 536), (502, 574, 428, 578),
                             (764, 548, 802, 540), (762, 574, 800, 576)):
        cv.line(x1, y1, x2, y2, 7, INK)                   # whiskers
    # front paw draped over belly, hugging a small golden bell
    cv.oellipse(690, 730, 104, 56, ORANGE, 9)
    cv.oellipse(610, 742, 44, 44, YELLOW, 8)              # bell as cuddle toy
    cv.line(580, 758, 640, 758, 8, INK)
    cv.disc(610, 772, 9, INK)
    for dx in (-40, 0, 40):
        cv.line(712 + dx, 706, 712 + dx, 732, 8, INK)
    # sleep bubbles rising past the right ear (no letters!)
    for (x, y, r) in ((838, 306, 15), (888, 244, 22), (946, 172, 30)):
        cv.disc(x, y, r, INK)
        cv.disc(x, y, r - 5, (205, 235, 250))
        cv.disc(x - r // 3, y - r // 3, max(3, r // 4), WHITE)

    # blanket fold low over cat's lower body (paw + bell stay visible)
    cv.opoly([(540, 884), (540, 826), (760, 796), (1006, 826),
              (1006, 884)], TEAL, 10)
    cv.arc(700, 842, 90, 30, 0, 180, 10, TEAL_D)
    cv.arc(880, 850, 80, 26, 0, 180, 10, TEAL_D)
    # tail curling in front of the blanket, tip flicking up at the right
    cv.arc(800, 852, 168, 52, 205, 345, 50, INK)
    cv.arc(800, 852, 168, 52, 205, 345, 34, ORANGE)
    for a in (235, 270, 305):
        x = int(800 + 168 * math.cos(math.radians(a)))
        y = int(852 + 52 * math.sin(math.radians(a)))
        cv.line(x, y - 15, x, y + 15, 13, ORANGE_D)
    cv.oellipse(958, 782, 40, 58, ORANGE, 9)              # tail tip flicked up
    cv.line(938, 752, 978, 752, 13, ORANGE_D)
    cv.line(934, 786, 982, 786, 13, ORANGE_D)
    # bed legs
    cv.rect(452, 884, 492, 948, WOOD)
    cv.rect(930, 884, 970, 948, WOOD)

    # --- sound arcs from megaphone bouncing off earmuff ---
    for r in (34, 64):
        cv.arc(424, 558, r, r, -48, 48, 11, RED)

    # --- ALARM CLOCK: tiny and utterly exhausted (left) ---
    # trembling legs + feet
    cv.line(168, 742, 138, 838, 22, INK)
    cv.line(268, 742, 300, 838, 22, INK)
    cv.oellipse(128, 852, 52, 24, INK, 0)
    cv.oellipse(312, 852, 52, 24, INK, 0)
    for (x, y) in ((104, 780), (330, 780), (92, 716), (344, 716)):
        cv.line(x, y - 26, x, y + 26, 9, GREY)            # shake lines
    # drooping bells
    cv.line(150, 512, 104, 452, 16, INK)
    cv.line(286, 512, 338, 458, 16, INK)
    cv.oellipse(96, 438, 62, 40, YELLOW, 9)
    cv.oellipse(348, 446, 62, 40, YELLOW, 9)
    cv.arc(96, 446, 40, 24, 180, 360, 8, (230, 165, 40))   # bell dome shading
    cv.arc(348, 454, 40, 24, 180, 360, 8, (230, 165, 40))
    cv.line(140, 470, 196, 430, 13, INK)                  # bent hammer
    cv.disc(202, 426, 17, INK)
    # body + face
    cv.oellipse(218, 628, 138, 138, RED, 11)
    cv.oellipse(218, 628, 112, 112, CREAM, 8)
    for a in range(0, 360, 30):                           # tick dots, no digits
        x = int(218 + 94 * math.cos(math.radians(a)))
        y = int(628 + 94 * math.sin(math.radians(a)))
        cv.disc(x, y, 7, INK)
    # spiral dizzy eyes
    for cx in (172, 264):
        for r in (26, 17, 8):
            cv.arc(cx, 588, r, r, 0, 330, 7, INK)
    # drooping hands (pointing down, giving up)
    cv.line(218, 628, 196, 692, 13, INK)
    cv.line(218, 628, 258, 680, 10, INK)
    cv.disc(218, 628, 13, INK)
    # open mouth, tongue lolling out
    cv.oellipse(218, 700, 34, 26, (120, 40, 46), 7)
    cv.opoly([(200, 714), (238, 714), (232, 772), (206, 772)], PINK, 7)
    cv.line(219, 722, 219, 762, 6, (225, 120, 140))
    # arm holding megaphone toward the cat
    cv.line(330, 660, 356, 566, 20, INK)
    cv.disc(358, 560, 17, INK)
    cv.opoly([(338, 592), (338, 524), (428, 478), (428, 638)], YELLOW, 9)
    cv.oellipse(428, 558, 18, 80, RED, 8)
    cv.rect(322, 542, 342, 574, INK)
    # other arm dangling a snapped drumstick
    cv.line(112, 668, 66, 752, 20, INK)
    cv.disc(62, 758, 16, INK)
    cv.line(62, 758, 30, 812, 11, WOOD)
    cv.disc(26, 820, 14, WOOD)
    cv.line(78, 800, 118, 846, 11, WOOD)                  # broken-off half
    cv.disc(124, 852, 13, WOOD)
    # overturned bucket-drum at its feet
    cv.opoly([(330, 884), (362, 800), (452, 800), (478, 884)], GREY, 9)
    cv.oellipse(407, 800, 48, 16, (190, 198, 210), 7)
    cv.line(356, 842, 462, 842, 8, INK)
    # sweat flying everywhere
    sweat(cv, 84, 540, 1.1, -1)
    sweat(cv, 128, 462, 0.9, -1)
    sweat(cv, 262, 408, 0.85, 1)
    sweat(cv, 66, 640, 0.9, -1)


def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw.extend(cv.px[y * cv.w * 3:(y + 1) * cv.w * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main() -> None:
    cv = Canvas(W, H, WALL)
    draw(cv)
    data = png_bytes(cv)
    assert len(data) <= 1048576, f"png is {len(data)} bytes, gate is 1 MiB"
    assert W <= 1024 and H <= 1024, "gate is 1024x1024 max"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=out_dir, suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.chmod(tmp, 0o644)
        os.replace(tmp, os.path.join(out_dir, "entry.png"))
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


if __name__ == "__main__":
    main()
