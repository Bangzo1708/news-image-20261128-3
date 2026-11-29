# news-image-20261128 r3 — "THE WORLD TODAY"
# Sums up Saturday 28 November 2026 in one front-page image.
# Pure stdlib Python 3.13: a 5x7 bitmap font, vector shapes and a PNG
# encoder written here, no network, no files read, fully deterministic.
# Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
#
# Stories, all reported on 28 November 2026 (AP / Reuters / RFE/RL and
# same-day wires): the Kunar school blast; Russia's record drone claim;
# the Houthi missile at Riyadh; the MSF deaths in Gaza; Myanmar
# airstrikes on a wedding; Taiwan's vote under Chinese pressure;
# Victoria's landslide; the Mackenzie verdict in Kenya; Germany's
# record budget; Spain's snap vote; Peru's helicopter crash; Uganda's
# mRNA Ebola vaccine trial. Claims are attributed where they are claims.

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------- palette ----------
PAPER = (247, 243, 232)
INK = (20, 33, 61)
NAVY = (16, 28, 54)
RED = (179, 32, 44)
GOLD = (198, 142, 34)
TEAL = (14, 110, 110)
ORANGE = (214, 106, 24)
WHITE = (255, 255, 255)
GREY = (90, 92, 96)
LIGHT = (232, 226, 210)
SKY = (168, 205, 224)
CREAM = (232, 200, 110)
BODY = (60, 60, 60)

# ---------- 5x7 bitmap font: each glyph is 7 rows of 5 bits ----------
FONT = {}
def _g(ch, rows):
    FONT[ch] = rows
_g('A', ("01110", "10001", "10001", "11111", "10001", "10001", "10001"))
_g('B', ("11110", "10001", "10001", "11110", "10001", "10001", "11110"))
_g('C', ("01110", "10001", "10000", "10000", "10000", "10001", "01110"))
_g('D', ("11110", "10001", "10001", "10001", "10001", "10001", "11110"))
_g('E', ("11111", "10000", "10000", "11110", "10000", "10000", "11111"))
_g('F', ("11111", "10000", "10000", "11110", "10000", "10000", "10000"))
_g('G', ("01110", "10001", "10000", "10111", "10001", "10001", "01111"))
_g('H', ("10001", "10001", "10001", "11111", "10001", "10001", "10001"))
_g('I', ("01110", "00100", "00100", "00100", "00100", "00100", "01110"))
_g('J', ("00111", "00010", "00010", "00010", "00010", "10010", "01100"))
_g('K', ("10001", "10010", "10100", "11000", "10100", "10010", "10001"))
_g('L', ("10000", "10000", "10000", "10000", "10000", "10000", "11111"))
_g('M', ("10001", "11011", "10101", "10101", "10001", "10001", "10001"))
_g('N', ("10001", "11001", "10101", "10011", "10001", "10001", "10001"))
_g('O', ("01110", "10001", "10001", "10001", "10001", "10001", "01110"))
_g('P', ("11110", "10001", "10001", "11110", "10000", "10000", "10000"))
_g('Q', ("01110", "10001", "10001", "10001", "10101", "10010", "01101"))
_g('R', ("11110", "10001", "10001", "11110", "10100", "10010", "10001"))
_g('S', ("01111", "10000", "10000", "01110", "00001", "00001", "11110"))
_g('T', ("11111", "00100", "00100", "00100", "00100", "00100", "00100"))
_g('U', ("10001", "10001", "10001", "10001", "10001", "10001", "01110"))
_g('V', ("10001", "10001", "10001", "10001", "10001", "01010", "00100"))
_g('W', ("10001", "10001", "10001", "10101", "10101", "11011", "10001"))
_g('X', ("10001", "10001", "01010", "00100", "01010", "10001", "10001"))
_g('Y', ("10001", "10001", "01010", "00100", "00100", "00100", "00100"))
_g('Z', ("11111", "00001", "00010", "00100", "01000", "10000", "11111"))
_g('0', ("01110", "10001", "10011", "10101", "11001", "10001", "01110"))
_g('1', ("00100", "01100", "00100", "00100", "00100", "00100", "01110"))
_g('2', ("01110", "10001", "00001", "00110", "01000", "10000", "11111"))
_g('3', ("11111", "00010", "00100", "00010", "00001", "10001", "01110"))
_g('4', ("00010", "00110", "01010", "10010", "11111", "00010", "00010"))
_g('5', ("11111", "10000", "11110", "00001", "00001", "10001", "01110"))
_g('6', ("00110", "01000", "10000", "11110", "10001", "10001", "01110"))
_g('7', ("11111", "00001", "00010", "00100", "01000", "01000", "01000"))
_g('8', ("01110", "10001", "10001", "01110", "10001", "10001", "01110"))
_g('9', ("01110", "10001", "10001", "01111", "00001", "00010", "01100"))
_g('.', ("00000", "00000", "00000", "00000", "00000", "01100", "01100"))
_g(',', ("00000", "00000", "00000", "00000", "01100", "00100", "01000"))
_g(':', ("00000", "01100", "01100", "00000", "01100", "01100", "00000"))
_g(';', ("00000", "01100", "01100", "00000", "01100", "00100", "01000"))
_g("'", ("00100", "00100", "01000", "00000", "00000", "00000", "00000"))
_g('-', ("00000", "00000", "00000", "01110", "00000", "00000", "00000"))
_g('/', ("00001", "00010", "00010", "00100", "01000", "01000", "10000"))
_g('(', ("00010", "00100", "01000", "01000", "01000", "00100", "00010"))
_g(')', ("01000", "00100", "00010", "00010", "00010", "00100", "01000"))
_g('%', ("11001", "11010", "00010", "00100", "01000", "01011", "10011"))
_g('+', ("00000", "00100", "00100", "11111", "00100", "00100", "00000"))
_g('!', ("00100", "00100", "00100", "00100", "00100", "00000", "00100"))
_g('?', ("01110", "10001", "00001", "00110", "00100", "00000", "00100"))
_g('&', ("01100", "10010", "10100", "01000", "10101", "10010", "01101"))
_g('=', ("00000", "00000", "11111", "00000", "11111", "00000", "00000"))
_g('"', ("01010", "01010", "00000", "00000", "00000", "00000", "00000"))
_g('$', ("00100", "01111", "10100", "01110", "00101", "11110", "00100"))
_g('*', ("00000", "00100", "10101", "01110", "10101", "00100", "00000"))
_g(' ', ("00000", "00000", "00000", "00000", "00000", "00000", "00000"))
_g('\u2022', ("00000", "00000", "01100", "01100", "01100", "00000", "00000"))
_g('\u2014', ("00000", "00000", "00000", "11111", "00000", "00000", "00000"))


class Canvas:
    """An RGB canvas with the few drawing primitives the page needs."""

    def __init__(self, w=W, h=H, bg=PAPER):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        for i in range(w * h):
            self.buf[i * 3:i * 3 + 3] = bytes(bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + len(row)] = row

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def tri(self, x1, y1, x2, y2, x3, y3, c):
        minx, maxx = min(x1, x2, x3), max(x1, x2, x3)
        miny, maxy = min(y1, y2, y3), max(y1, y2, y3)
        d = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y2 - y3) * (xx - x3) + (x3 - x2) * (yy - y3)) / d
                b = ((y3 - y1) * (xx - x3) + (x1 - x3) * (yy - y3)) / d
                if a >= 0 and b >= 0 and (1 - a - b) >= 0:
                    self.set(xx, yy, c)

    def burst(self, cx, cy, r, c):
        """A 12-point starburst (the explosion in the lead picture)."""
        pts = []
        for k in range(24):
            ang = k * math.pi / 12
            rr = r if k % 2 == 0 else r * 0.45
            pts.append((cx + int(rr * math.cos(ang)),
                        cy + int(rr * math.sin(ang))))
        for k in range(24):
            x1, y1 = pts[k]
            x2, y2 = pts[(k + 1) % 24]
            self.tri(cx, cy, x1, y1, x2, y2, c)

    def text_w(self, s, scale):
        return len(s.upper()) * 6 * scale - scale

    def text(self, x, y, s, scale, c, align="l"):
        s = s.upper()
        cw = 6 * scale
        tw = len(s) * cw - scale
        if align == "c":
            x -= tw // 2
        elif align == "r":
            x -= tw
        for ci, ch in enumerate(s):
            glyph = FONT.get(ch, FONT[' '])
            ox = x + ci * cw
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == '1':
                        self.rect(ox + gx * scale, y + gy * scale,
                                  scale, scale, c)
        return tw

    def wrap(self, x, y, s, scale, c, maxw, lh=None):
        """Word-wrap text; returns the y just below the last line."""
        lh = lh or (9 * scale)
        lines, cur = [], ""
        for word in s.upper().split(" "):
            trial = (cur + " " + word).strip()
            if self.text_w(trial, scale) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        for i, ln in enumerate(lines):
            self.text(x, y + i * lh, ln, scale, c)
        return y + len(lines) * lh


def save_png(cv, path):
    """Encode the canvas as a deterministic PNG (filter 0, level 9)."""
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def story_card(cv, x, y, w, h, num, kicker, head, body, accent):
    """One numbered story card: badge, kicker, headline, one-line body."""
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 4, accent)
    cv.rect(x, y + 12, 34, 34, accent)
    cv.text(x + 17, y + 19, str(num), 3, WHITE, "c")
    cv.text(x + 46, y + 14, kicker, 2, RED)
    end = cv.wrap(x + 46, y + 36, head, 2, INK, w - 58, 17)
    cv.wrap(x + 12, end + 6, body, 2, BODY, w - 24, 16)


def build():
    cv = Canvas()

    # ---------- masthead ----------
    cv.rect(0, 0, W, 118, NAVY)
    cv.rect(0, 118, W, 5, GOLD)
    cv.text(512, 18, "THE WORLD TODAY", 6, WHITE, "c")
    cv.text(512, 76, "SATURDAY, 28 NOVEMBER 2026  \u2022  ONE DAY, ONE PAGE",
            3, CREAM, "c")

    # ---------- lead story: the Kunar school blast ----------
    cv.rect(24, 138, 596, 306, WHITE)
    cv.rect(24, 138, 596, 5, RED)
    cv.text(44, 152, "LEAD STORY \u2022 AFGHANISTAN", 2, RED)
    cv.wrap(44, 178, "BLAST BESIDE SCHOOL KILLS AT LEAST 7 PUPILS", 4, INK, 556, 34)
    # drawn scene: a schoolhouse, the blast, drifting smoke
    sx = 44
    cv.rect(sx, 304, 210, 88, (196, 164, 120))
    cv.tri(sx - 12, 306, sx + 105, 254, sx + 222, 306, RED)
    cv.rect(sx + 28, 330, 34, 62, NAVY)
    cv.rect(sx + 92, 322, 40, 30, SKY)
    cv.rect(sx + 150, 322, 40, 30, SKY)
    cv.burst(sx + 330, 330, 64, ORANGE)
    cv.burst(sx + 330, 330, 38, GOLD)
    cv.burst(sx + 330, 330, 18, RED)
    cv.circle(sx + 455, 292, 13, (140, 140, 140))
    cv.circle(sx + 482, 272, 18, (160, 160, 160))
    cv.circle(sx + 507, 292, 12, (140, 140, 140))
    cv.circle(sx + 530, 276, 9, (160, 160, 160))
    cv.wrap(44, 400, "A DEPOT BLAST BESIDE A SCHOOL IN KUNAR KILLED AT LEAST 7 PUPILS AND HURT ABOUT 100.",
            2, BODY, 556, 16)

    # ---------- right column: drone war + Riyadh ----------
    cv.rect(636, 138, 364, 146, WHITE)
    cv.rect(636, 138, 364, 5, NAVY)
    cv.text(652, 152, "UKRAINE \u2022 DRONE WAR", 2, RED)
    cv.wrap(652, 176, "RUSSIA CLAIMS 1,246 DRONES DOWNED", 3, INK, 340, 26)
    cv.wrap(652, 234, "UKRAINE SAYS 141 OF 162 RUSSIAN DRONES DOWNED.", 2, BODY, 332, 16)
    cv.rect(636, 298, 364, 146, WHITE)
    cv.rect(636, 298, 364, 5, ORANGE)
    cv.text(652, 312, "SAUDI ARABIA \u2022 RIYADH", 2, RED)
    cv.wrap(652, 336, "HOUTHI MISSILE AT RIYADH SHOT DOWN", 3, INK, 332, 26)
    cv.wrap(652, 394, "THIRD WEAPON TYPE FIRED AT THE KINGDOM IN 72 HOURS.", 2, BODY, 332, 16)

    # ---------- the day in numbers ----------
    cv.text(24, 458, "THE DAY IN NUMBERS", 3, INK)
    stats = [("1,246", "DRONES DOWNED"), ("123", "CULT DEATHS"),
             ("556 BN", "EURO BUDGET"), ("33", "WARPLANES")]
    bw = (W - 48) // len(stats)
    for i, (big, lab) in enumerate(stats):
        x = 24 + i * bw
        cv.rect(x, 486, bw - 12, 74, NAVY if i % 2 == 0 else RED)
        cv.text(x + (bw - 12) // 2, 494, big, 4, WHITE, "c")
        cv.text(x + (bw - 12) // 2, 530, lab, 2, LIGHT, "c")

    # ---------- six more stories, numbered ----------
    cards = [
        (1, "GAZA", "ISRAELI STRIKE KILLS 2 MSF AID WORKERS",
         "OUTSIDE A CLINIC IN GAZA CITY; 17 OF THE CHARITY'S STAFF NOW DEAD.", RED),
        (2, "MYANMAR", "AIRSTRIKES KILL DOZENS AT A WEDDING",
         "ABOUT 20 DIE AS A WEDDING VENUE IS HIT IN SHAN STATE.", ORANGE),
        (3, "TAIWAN", "TAIWAN VOTES AS CHINA SENDS JETS",
         "LOCAL ELECTIONS AND A NUCLEAR VOTE; 33 WARPLANES, 8 WARSHIPS NEARBY.", NAVY),
        (4, "AUSTRALIA", "VICTORIA SWEEPS LABOR OUT",
         "CONSERVATIVES WIN A LANDSLIDE, ENDING 12 YEARS OF LABOR RULE.", TEAL),
        (5, "KENYA", "CULT LEADER GUILTY OF 123 DEATHS",
         "PAUL MACKENZIE TOLD FOLLOWERS TO FAST TO DEATH IN SHAKAHOLA.", RED),
        (6, "GERMANY", "RECORD BUDGET PASSES: 556 BN EURO",
         "BUNDESTAG APPROVES 2027 SPENDING WITH 210 BN EURO NEW DEBT.", NAVY),
    ]
    gw, gh = 312, 172
    for i, (num, kick, head, body, accent) in enumerate(cards):
        x = 24 + (i % 3) * (gw + 20)
        y = 574 + (i // 3) * (gh + 12)
        story_card(cv, x, y, gw, gh, num, kick, head, body, accent)

    # ---------- also today + footer ----------
    cv.rect(24, 938, 976, 32, LIGHT)
    cv.text(40, 947, "ALSO: SPAIN VOTES SUNDAY \u2022 PERU CRASH KILLS 8 \u2022 UGANDA TRIALS MRNA EBOLA VACCINE",
            2, INK)
    cv.rect(0, 978, W, 2, INK)
    cv.text(512, 988, "28 NOVEMBER 2026 \u2022 THE WORLD IN ONE PAGE \u2022 ALL STORIES REPORTED ON THIS DAY",
            2, GREY, "c")
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = save_png(build(), path)
    print(f"wrote {path} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
