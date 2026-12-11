"""flatbg.py - detailed flat-vector backgrounds for flat.py (all original drawings).

bg_image(kind, seed, SW, SH) -> RGB PIL image. Kinds: street, town, street_night, living, house,
kitchen, bedroom, classroom, hallway, office, clinic, shop, yard, park, ship.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

INK = (22, 22, 26)
OW = 6
GF = "/usr/share/fonts/truetype/google-fonts/ofl/"
SIGNFONT = GF + "anton/Anton-Regular.ttf"


def dk(c, k=0.8): return tuple(max(0, min(255, int(v * k))) for v in c[:3])
def lt(c, k=0.35): return tuple(int(v + (255 - v) * k) for v in c[:3])


class Pen:
    def __init__(self, im, rnd):
        self.im, self.d, self.r = im, ImageDraw.Draw(im), rnd

    def rect(self, b, fill, w=OW, r=0):
        b = [min(b[0], b[2]), min(b[1], b[3]), max(b[0], b[2]), max(b[1], b[3])]
        if r: self.d.rounded_rectangle(b, radius=r, fill=fill, outline=INK if w else None, width=w)
        else: self.d.rectangle(b, fill=fill, outline=INK if w else None, width=w)

    def circ(self, cx, cy, r, fill, w=OW, ry=None):
        self.d.ellipse([cx - r, cy - (ry or r), cx + r, cy + (ry or r)], fill=fill, outline=INK if w else None, width=w)

    def poly(self, pts, fill, w=OW):
        self.d.polygon(pts, fill=fill, outline=INK if w else None, width=w)

    def line(self, pts, col=INK, w=OW):
        self.d.line(pts, fill=col, width=w, joint="curve")

    def text(self, cx, cy, t, size, col=INK, font=SIGNFONT):
        f = ImageFont.truetype(font, size)
        tw = self.d.textlength(t, font=f)
        self.d.text((cx - tw / 2, cy - size * 0.62), t, font=f, fill=col)

    # ---- props
    def plant(self, x, y, s=1.0, pot=(214, 110, 70)):
        g = (92, 170, 92)
        for a in (-60, -25, 10, 45, 80):
            ang = math.radians(a - 90)
            ex, ey = x + math.cos(ang) * 120 * s, y - 60 * s + math.sin(ang) * 120 * s
            self.poly([(x, y - 50 * s), (ex - 22 * s, ey + 10 * s), (ex, ey - 10 * s), (ex + 22 * s, ey + 10 * s)], g, 5)
        self.poly([(x - 55 * s, y - 70 * s), (x + 55 * s, y - 70 * s), (x + 40 * s, y), (x - 40 * s, y)], pot, 6)
        self.rect([x - 62 * s, y - 86 * s, x + 62 * s, y - 66 * s], dk(pot, 0.9), 5)

    def tree(self, x, y, s=1.0, col=(104, 176, 92)):
        self.rect([x - 22 * s, y - 230 * s, x + 22 * s, y], (140, 96, 60), 6)
        for dx, dy, r in ((-75, -260, 95), (75, -260, 95), (0, -340, 115), (0, -230, 90)):
            self.circ(x + dx * s, y + dy * s, r * s, col)
        for dx, dy, r in ((-40, -300, 20), (50, -330, 16), (20, -250, 14)):
            self.circ(x + dx * s, y + dy * s, r * s, lt(col, 0.3), 0)

    def lamp_post(self, x, y, h=620, night=False):
        self.rect([x - 12, y - h, x + 12, y], (50, 56, 70), 5)
        self.rect([x - 34, y - 26, x + 34, y], (50, 56, 70), 5)
        self.poly([(x - 46, y - h), (x + 46, y - h), (x + 30, y - h - 70), (x - 30, y - h - 70)], (250, 230, 150) if night else (236, 236, 220), 6)
        self.rect([x - 52, y - h - 86, x + 52, y - h - 68], (50, 56, 70), 5)
        if night:
            glow = Image.new("RGBA", self.im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
            for r, a in ((220, 30), (150, 40), (90, 50)):
                gd.ellipse([x - r, y - h - 35 - r, x + r, y - h - 35 + r], fill=(255, 230, 140, a))
            self.im.paste(Image.alpha_composite(self.im.convert("RGBA"), glow).convert("RGB"))
            self.d = ImageDraw.Draw(self.im)

    def awning(self, x0, x1, y, c1, c2=(250, 250, 250), n=6):
        sw = (x1 - x0) / n
        for i in range(n):
            self.poly([(x0 + i * sw, y), (x0 + (i + 1) * sw, y), (x0 + (i + 1) * sw + 6, y + 70), (x0 + i * sw - 6, y + 70)], c1 if i % 2 == 0 else c2, 4)
        for i in range(n):
            self.d.chord([x0 + i * sw - 6, y + 40, x0 + (i + 1) * sw + 6, y + 100], 0, 180, fill=c1 if i % 2 == 0 else c2, outline=INK, width=4)

    def window(self, x0, y0, x1, y1, sky=(150, 205, 245), night=False, curtains=None, sill_plant=False, sun=True):
        self.rect([x0 - 14, y0 - 14, x1 + 14, y1 + 14], (252, 250, 246), 7)
        inner = [x0 + 8, y0 + 8, x1 - 8, y1 - 8]
        self.rect(inner, (30, 40, 86) if night else sky, 5)
        if not night:
            # little landscape outside
            hy = y1 - (y1 - y0) * 0.28
            self.d.chord([x0 - 40, hy - 40, x0 + (x1 - x0) * 0.7, y1 + 60], 180, 360, fill=(140, 200, 120))
            self.d.chord([x0 + (x1 - x0) * 0.3, hy - 20, x1 + 40, y1 + 80], 180, 360, fill=(116, 184, 104))
            self.d.rectangle([x0 + 8, y1 - 8, x1 - 8, y1 - 2], fill=(116, 184, 104))
            if sun: self.circ(x1 - (x1 - x0) * 0.22, y0 + (y1 - y0) * 0.24, (x1 - x0) * 0.08, (250, 214, 70), 0)
            for cx in (x0 + (x1 - x0) * 0.3,):
                cy = y0 + (y1 - y0) * 0.3
                for dx, r in ((-30, 22), (0, 30), (30, 22)): self.circ(cx + dx, cy, r, (255, 255, 255), 0)
        else:
            self.circ(x1 - (x1 - x0) * 0.25, y0 + (y1 - y0) * 0.25, (x1 - x0) * 0.08, (250, 244, 220), 0)
            for _ in range(8):
                sx, sy = self.r.uniform(x0 + 20, x1 - 20), self.r.uniform(y0 + 20, y1 - 40); self.circ(sx, sy, 3, (240, 240, 255), 0)
        self.line([((x0 + x1) / 2, y0 + 8), ((x0 + x1) / 2, y1 - 8)], INK, 7)
        self.line([(x0 + 8, (y0 + y1) / 2), (x1 - 8, (y0 + y1) / 2)], INK, 7)
        self.rect([x0 - 30, y1 + 10, x1 + 30, y1 + 34], (250, 248, 240), 6)
        if curtains:
            for sx in (x0 - 60, x1 + 10):
                self.poly([(sx, y0 - 40), (sx + 50, y0 - 40), (sx + 60 if sx < x0 else sx + 40, y1 + 40), (sx - 10 if sx < x0 else sx + 10, y1 + 60)], curtains, 6)
            self.rect([x0 - 80, y0 - 52, x1 + 80, y0 - 36], (150, 110, 80), 5, 6)
        if sill_plant: self.plant(x0 + 60, y1 + 12, 0.45)

    def frame_pic(self, x0, y0, x1, y1, kind=0):
        self.rect([x0, y0, x1, y1], (196, 150, 100), 7)
        b = [x0 + 18, y0 + 18, x1 - 18, y1 - 18]
        if kind == 0:   # mountains
            self.rect(b, (176, 214, 240), 4)
            self.poly([(b[0], b[3]), (b[0] + (b[2] - b[0]) * 0.35, b[1] + (b[3] - b[1]) * 0.3), (b[0] + (b[2] - b[0]) * 0.6, b[3])], (110, 160, 120), 4)
            self.poly([(b[0] + (b[2] - b[0]) * 0.4, b[3]), (b[0] + (b[2] - b[0]) * 0.72, b[1] + (b[3] - b[1]) * 0.2), (b[2], b[3])], (90, 140, 110), 4)
        elif kind == 1:  # flower vase painting
            self.rect(b, (250, 236, 214), 4)
            cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            for dx, dy, c in ((-24, -24, (230, 90, 90)), (24, -20, (250, 200, 70)), (0, -46, (150, 110, 210))): self.circ(cx + dx, cy + dy, 18, c, 4)
            self.poly([(cx - 26, cy), (cx + 26, cy), (cx + 18, b[3] - 10), (cx - 18, b[3] - 10)], (80, 140, 200), 4)
        else:            # abstract
            self.rect(b, (240, 200, 120), 4)
            self.circ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, min(b[2] - b[0], b[3] - b[1]) * 0.28, (230, 110, 80), 4)

    def clock(self, x, y, r=58):
        self.circ(x, y, r, (252, 252, 252), 7)
        for k in range(12):
            a = math.radians(k * 30); self.line([(x + math.cos(a) * r * 0.72, y + math.sin(a) * r * 0.72), (x + math.cos(a) * r * 0.85, y + math.sin(a) * r * 0.85)], INK, 4)
        self.line([(x, y), (x, y - r * 0.6)], INK, 6); self.line([(x, y), (x + r * 0.45, y + r * 0.1)], INK, 6)

    def bookshelf(self, x0, y0, x1, y1):
        self.rect([x0, y0, x1, y1], (170, 118, 76), 7)
        rows = 4; rh = (y1 - y0) / rows
        cols = [(220, 80, 70), (80, 140, 210), (250, 200, 70), (110, 180, 110), (160, 110, 200), (240, 150, 90)]
        for i in range(rows):
            yb = y0 + (i + 1) * rh
            self.rect([x0 + 10, yb - 10, x1 - 10, yb], (140, 96, 60), 4)
            x = x0 + 18
            while x < x1 - 40:
                bw = self.r.randint(18, 34); bh = rh * self.r.uniform(0.55, 0.8)
                if self.r.random() < 0.12 and x < x1 - 90:
                    self.circ(x + 30, yb - 30, 22, (240, 240, 240), 4); x += 64; continue
                self.rect([x, yb - 10 - bh, x + bw, yb - 10], self.r.choice(cols), 4)
                x += bw + 3

    def sofa(self, x0, x1, ytop, yfloor, col=(230, 150, 110)):
        self.rect([x0 + 30, ytop, x1 - 30, ytop + 200], dk(col, 0.92), 7, 40)
        self.rect([x0, ytop + 150, x1, yfloor - 30], col, 7, 30)
        self.rect([x0 - 10, ytop + 110, x0 + 70, yfloor - 30], dk(col, 0.88), 7, 30)
        self.rect([x1 - 70, ytop + 110, x1 + 10, yfloor - 30], dk(col, 0.88), 7, 30)
        mid = (x0 + x1) / 2
        self.line([(mid, ytop + 160), (mid, yfloor - 40)], INK, 5)
        for cx, c in ((x0 + 150, (250, 210, 90)), (x1 - 150, (120, 180, 220))):
            self.rect([cx - 70, ytop + 70, cx + 70, ytop + 190], c, 6, 24)
        for lx in (x0 + 40, x1 - 40): self.rect([lx - 12, yfloor - 32, lx + 12, yfloor], (110, 80, 60), 4)

    def floor_lamp(self, x, yfloor, h=760):
        self.line([(x, yfloor), (x, yfloor - h)], INK, 10)
        self.circ(x, yfloor - 6, 50, (60, 60, 70), 5, ry=14)
        self.poly([(x - 90, yfloor - h + 40), (x + 90, yfloor - h + 40), (x + 55, yfloor - h - 110), (x - 55, yfloor - h - 110)], (250, 222, 150), 7)

    def rug(self, cx, cy, rx, ry, c=(196, 92, 84)):
        self.circ(cx, cy, rx, c, 6, ry=ry)
        self.circ(cx, cy, rx * 0.78, lt(c, 0.25), 4, ry=ry * 0.72)
        self.circ(cx, cy, rx * 0.5, c, 4, ry=ry * 0.44)

    def wallpaper(self, b, base, kind="stripe"):
        x0, y0, x1, y1 = b
        self.d.rectangle(b, fill=base)
        alt = dk(base, 0.95)
        if kind == "stripe":
            for x in range(int(x0), int(x1), 90): self.d.rectangle([x, y0, x + 40, y1], fill=alt)
        elif kind == "dots":
            for y in range(int(y0) + 40, int(y1), 110):
                for x in range(int(x0) + (55 if (y // 110) % 2 else 0), int(x1), 110): self.d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=alt)
        elif kind == "tiles":
            for y in range(int(y0), int(y1), 80):
                for x in range(int(x0), int(x1), 80): self.d.rectangle([x, y, x + 80, y + 80], outline=dk(base, 0.9), width=3)

    def wood_floor(self, y, SW, SH, col=(206, 166, 120)):
        self.d.rectangle([0, y, SW, SH], fill=col)
        for k in range(1, 8):
            yy = y + k * (SH - y) / 7.5
            self.d.line([(0, yy), (SW, yy)], fill=dk(col, 0.86), width=4)
        for k in range(14):
            yy0 = y + (k % 7) * (SH - y) / 7.5
            xx = self.r.randint(0, SW)
            self.d.line([(xx, yy0), (xx, yy0 + (SH - y) / 7.5)], fill=dk(col, 0.86), width=4)
        self.d.rectangle([0, y - 26, SW, y], fill=(250, 248, 240)); self.d.line([(0, y - 26), (SW, y - 26)], fill=INK, width=4)
        self.d.line([(0, y), (SW, y)], fill=INK, width=OW)


def grain(img, seed, amt=6):
    rng = np.random.default_rng(seed)
    a = np.asarray(img).astype(np.int16)
    n = rng.normal(0, amt, (a.shape[0] // 3 + 1, a.shape[1] // 3 + 1)).repeat(3, 0).repeat(3, 1)[:a.shape[0], :a.shape[1]]
    a[..., :3] += n[..., None].astype(np.int16)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def sky(p, SW, y1, night=False, sunset=False):
    if night: top, bot = (20, 26, 64), (54, 60, 120)
    elif sunset: top, bot = (250, 170, 120), (252, 220, 160)
    else: top, bot = (110, 184, 240), (186, 226, 250)
    bands = 7
    for i in range(bands):
        c = tuple(int(top[k] + (bot[k] - top[k]) * i / (bands - 1)) for k in range(3))
        p.d.rectangle([0, y1 * i / bands, SW, y1 * (i + 1) / bands + 1], fill=c)
    if night:
        for _ in range(90):
            x, y = p.r.uniform(0, SW), p.r.uniform(0, y1 * 0.6); rr = p.r.choice((2, 2, 3, 4))
            p.d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(240, 240, 255))
        p.circ(SW * 0.8, y1 * 0.12, 60, (250, 244, 220), 0); p.circ(SW * 0.8 + 24, y1 * 0.12 - 14, 52, (20, 26, 64) if True else None, 0)
    else:
        p.circ(SW * 0.84, y1 * 0.09, 70, (252, 220, 90), 0)
        for _ in range(4):
            cx, cy = p.r.uniform(40, SW - 40), p.r.uniform(40, y1 * 0.22)
            for dx, dy, r in ((-60, 12, 44), (-10, -14, 60), (48, 8, 48), (90, 18, 32)):
                p.circ(cx + dx, cy + dy, r, (255, 255, 255), 0)
        for _ in range(3):   # birds
            bx, by = p.r.uniform(80, SW - 80), p.r.uniform(y1 * 0.12, y1 * 0.3)
            p.d.arc([bx - 22, by - 10, bx, by + 12], 200, 340, fill=INK, width=4)
            p.d.arc([bx, by - 10, bx + 22, by + 12], 200, 340, fill=INK, width=4)


def skyline(p, SW, base, night=False):
    col = (176, 196, 226) if not night else (40, 48, 96)
    x = -20
    while x < SW:
        w = p.r.randint(90, 170); h = p.r.randint(160, 420)
        p.d.rectangle([x, base - h, x + w, base], fill=col)
        if p.r.random() < 0.3: p.d.rectangle([x + w / 2 - 6, base - h - 60, x + w / 2 + 6, base - h], fill=col)
        x += w + p.r.randint(-10, 20)


def building(p, x, bw, top, GY, c, night, sign=None):
    p.rect([x, top, x + bw, GY], c)
    p.rect([x - 10, top - 26, x + bw + 10, top], dk(c, 0.75), 6)
    # upper windows with flower boxes / balconies
    wy = top + 50
    while wy < GY - 380:
        for wx in (x + 28, x + bw / 2 + 10):
            ww = bw / 2 - 38
            lit = (252, 220, 110) if night and p.r.random() < 0.65 else ((52, 62, 110) if night else (176, 220, 246))
            p.rect([wx, wy, wx + ww, wy + 90], lit, 5)
            p.line([(wx + ww / 2, wy), (wx + ww / 2, wy + 90)], INK, 4)
            if not night and p.r.random() < 0.35:
                p.rect([wx - 8, wy + 90, wx + ww + 8, wy + 112], (170, 110, 70), 4)
                for k in range(3): p.circ(wx + 12 + k * (ww / 2.4), wy + 86, 12, p.r.choice([(230, 90, 100), (250, 200, 70), (240, 140, 200)]), 3)
        wy += 140
    # shop front
    sy = GY - 330
    p.rect([x + 10, sy - 70, x + bw - 10, sy], (250, 246, 236), 5)
    if sign: p.text(x + bw / 2, sy - 34, sign, 46, INK)
    p.awning(x + 6, x + bw - 6, sy, p.r.choice([(220, 80, 80), (70, 140, 210), (90, 170, 110), (240, 170, 60)]), n=max(3, int(bw / 60)))
    p.rect([x + 22, sy + 110, x + bw * 0.58, GY - 30], (40, 56, 100) if night else (196, 232, 248), 5)
    p.line([(x + 40, sy + 130), (x + 90, sy + 200)], (255, 255, 255) if not night else (90, 110, 160), 6)
    p.rect([x + bw * 0.66, sy + 120, x + bw - 22, GY], dk(c, 0.62), 5, 6)
    p.circ(x + bw * 0.66 + 18, sy + 330, 6, (250, 210, 80), 0)


def bg_image(kind, seed, SW, SH):
    rnd = random.Random(seed)
    im = Image.new("RGB", (SW, SH), (240, 228, 205)); p = Pen(im, rnd)
    GY = int(SH * 0.80)
    if kind in ("street", "town", "street_night"):
        night = kind == "street_night"
        sky(p, SW, GY, night)
        skyline(p, SW, int(SH * 0.42), night)
        cols = [(130, 196, 150), (240, 150, 100), (120, 172, 226), (186, 146, 212), (244, 194, 116), (232, 136, 156)]
        if night: cols = [dk(c, 0.6) for c in cols]
        signs = ["BAKERY", "BOOKS", "CAFE", "FLOWERS", "TOYS", "SHOES", "MUSIC", "TAILOR"]
        rnd.shuffle(signs)
        x, i = -50, 0
        while x < SW:
            bw = rnd.randint(300, 380); top = rnd.randint(int(SH * 0.18), int(SH * 0.30))
            building(p, x, bw, top, GY, cols[(i + seed) % len(cols)], night, signs[i % len(signs)])
            x += bw - 4; i += 1
        p.d.rectangle([0, GY, SW, SH], fill=(196, 196, 204) if not night else (96, 96, 112))
        for xx in range(0, SW, 140): p.d.line([(xx, GY), (xx - 40, GY + 120)], fill=dk((196, 196, 204), 0.9), width=4)
        p.d.rectangle([0, GY + 120, SW, GY + 140], fill=(170, 170, 178)); p.line([(0, GY + 120), (SW, GY + 120)], INK, 4)
        p.d.rectangle([0, GY + 140, SW, SH], fill=(92, 96, 108) if not night else (50, 52, 64))
        for xx in range(0, SW, 220): p.d.rectangle([xx + 40, GY + 260, xx + 160, GY + 280], fill=(250, 240, 200))
        p.line([(0, GY), (SW, GY)], INK, OW)
        p.lamp_post(int(SW * 0.08), GY + 60, night=night)
        p.lamp_post(int(SW * 0.93), GY + 60, night=night)
    elif kind in ("living", "house", "bedroom"):
        p.wallpaper([0, 0, SW, GY], (240, 224, 196) if kind != "bedroom" else (206, 222, 240), "stripe" if kind != "bedroom" else "dots")
        p.window(int(SW * 0.56), int(SH * 0.08), int(SW * 0.88), int(SH * 0.30), curtains=(120, 170, 210) if kind != "bedroom" else (240, 150, 170), sill_plant=True)
        p.frame_pic(int(SW * 0.08), int(SH * 0.09), int(SW * 0.30), int(SH * 0.21), 0)
        p.frame_pic(int(SW * 0.34), int(SH * 0.13), int(SW * 0.46), int(SH * 0.22), 1)
        p.clock(int(SW * 0.40), int(SH * 0.05), 46)
        p.bookshelf(int(SW * 0.72), int(SH * 0.40), int(SW * 1.02), GY - 26)
        p.floor_lamp(int(SW * 0.06), GY - 26)
        if kind == "bedroom":
            p.rect([int(SW * 0.12), int(SH * 0.52), int(SW * 0.66), GY - 30], (250, 250, 250), 7, 20)
            p.rect([int(SW * 0.12), int(SH * 0.58), int(SW * 0.66), GY - 30], (120, 170, 230), 7, 20)
            p.rect([int(SW * 0.10), int(SH * 0.44), int(SW * 0.16), GY], (170, 118, 76), 6)
        else:
            p.sofa(int(SW * 0.14), int(SW * 0.66), int(SH * 0.52), GY - 26)
        p.wood_floor(GY, SW, SH)
        p.rug(SW * 0.45, GY + (SH - GY) * 0.55, SW * 0.42, (SH - GY) * 0.3)
    elif kind == "kitchen":
        p.wallpaper([0, 0, SW, GY], (236, 244, 236), "tiles")
        p.window(int(SW * 0.34), int(SH * 0.08), int(SW * 0.66), int(SH * 0.27), curtains=(240, 200, 90))
        for x0 in (int(SW * 0.02), int(SW * 0.72)):
            p.rect([x0, int(SH * 0.05), x0 + int(SW * 0.26), int(SH * 0.27)], (250, 250, 250), 6)
            p.line([(x0 + int(SW * 0.13), int(SH * 0.05)), (x0 + int(SW * 0.13), int(SH * 0.27))], INK, 5)
        p.rect([0, int(SH * 0.52), SW, GY - 26], (250, 250, 250), 6)
        p.rect([-10, int(SH * 0.50), SW + 10, int(SH * 0.535)], (196, 150, 104), 6)
        for x in range(0, SW, int(SW / 4)):
            p.rect([x + 16, int(SH * 0.56), x + SW / 4 - 16, GY - 46], (236, 238, 244), 5, 8)
            p.rect([x + SW / 8 - 30, int(SH * 0.58), x + SW / 8 + 30, int(SH * 0.59)], (150, 150, 160), 4)
        p.rect([int(SW * 0.80), int(SH * 0.28), int(SW * 1.02), GY - 26], (226, 236, 244), 7, 16)
        p.line([(int(SW * 0.80), int(SH * 0.44)), (int(SW * 1.02), int(SH * 0.44))], INK, 5)
        p.circ(int(SW * 0.40), int(SH * 0.485), 70, (250, 250, 250), 6, ry=26)
        for dx, c in ((-30, (230, 70, 70)), (10, (250, 200, 60)), (40, (120, 190, 90))): p.circ(int(SW * 0.40) + dx, int(SH * 0.47), 24, c, 4)
        p.wood_floor(GY, SW, SH, (226, 210, 176))
    elif kind == "classroom":
        p.wallpaper([0, 0, SW, GY], (238, 226, 196), "stripe")
        bx0, by0, bx1, by1 = int(SW * 0.10), int(SH * 0.07), int(SW * 0.90), int(SH * 0.33)
        p.rect([bx0 - 16, by0 - 16, bx1 + 16, by1 + 16], (176, 128, 84), 8)
        p.rect([bx0, by0, bx1, by1], (52, 108, 82), 6)
        chalk = (232, 240, 232)
        p.text(bx0 + 200, by0 + 90, "2 + 2 = 4", 80, chalk)
        p.text(bx0 + 220, by0 + 210, "A  B  C", 70, chalk)
        p.d.ellipse([bx1 - 220, by0 + 70, bx1 - 120, by0 + 170], outline=chalk, width=6)
        for k in range(8):
            a = math.radians(k * 45); p.line([(bx1 - 170 + math.cos(a) * 64, by0 + 120 + math.sin(a) * 64), (bx1 - 170 + math.cos(a) * 92, by0 + 120 + math.sin(a) * 92)], chalk, 6)
        p.d.line([(bx0 + 40, by1 - 50), (bx0 + 420, by1 - 50)], fill=chalk, width=5)
        p.rect([bx0, by1 + 10, bx1, by1 + 28], (196, 150, 104), 5)
        for k, c in enumerate([(230, 90, 90), (250, 200, 70), (90, 160, 220), (120, 190, 110), (190, 130, 220), (240, 150, 90)]):
            p.rect([int(SW * 0.06) + k * int(SW * 0.15), int(SH * 0.015), int(SW * 0.06) + k * int(SW * 0.15) + 110, int(SH * 0.045)], c, 4)
        p.clock(int(SW * 0.06), int(SH * 0.40), 52)
        p.rect([int(SW * 0.80), int(SH * 0.38), int(SW * 0.98), int(SH * 0.50)], (210, 160, 110), 6)
        for k in range(4): p.rect([int(SW * 0.82) + (k % 2) * 90, int(SH * 0.39) + (k // 2) * 100, int(SW * 0.82) + (k % 2) * 90 + 74, int(SH * 0.39) + (k // 2) * 100 + 84],
                                 [(250, 250, 160), (200, 240, 250), (250, 200, 220), (210, 250, 200)][k], 3)
        p.rect([int(SW * 0.86), int(SH * 0.60), int(SW * 0.96), int(SH * 0.62)], (150, 110, 80), 4)
        p.circ(int(SW * 0.91), int(SH * 0.565), 56, (110, 170, 230), 6)
        p.d.arc([int(SW * 0.91) - 56, int(SH * 0.565) - 30, int(SW * 0.91) + 56, int(SH * 0.565) + 30], 0, 360, fill=(110, 190, 110), width=10)
        p.line([(int(SW * 0.91), int(SH * 0.565) + 56), (int(SW * 0.91), int(SH * 0.60))], INK, 6)
        p.wood_floor(GY, SW, SH, (190, 146, 104))
        for x0 in (-60, int(SW * 0.62)):
            p.rect([x0, GY + 120, x0 + 480, GY + 160], (220, 170, 110), 6)
            for lx in (x0 + 30, x0 + 450): p.rect([lx - 8, GY + 160, lx + 8, SH], (90, 90, 100), 4)
    elif kind == "hallway":
        p.d.rectangle([0, 0, SW, int(SH * 0.09)], fill=(236, 236, 228))
        for x in range(60, SW, 300): p.rect([x, int(SH * 0.01), x + 180, int(SH * 0.03)], (255, 252, 220), 4, 6)
        p.rect([int(SW * 0.18), int(SH * 0.045), int(SW * 0.82), int(SH * 0.085)], (60, 110, 200), 5, 8)
        p.text(SW / 2, int(SH * 0.066), "GO  TIGERS!", 60, (255, 255, 255))
        cols = [(80, 132, 214), (80, 132, 214), (236, 112, 82), (80, 132, 214), (250, 196, 70)]
        x, i = -20, 0
        while x < SW:
            c = cols[i % len(cols)]
            p.rect([x, int(SH * 0.10), x + 150, GY - 26], c, 6)
            for k in range(4): p.line([(x + 40, int(SH * 0.13) + k * 20), (x + 110, int(SH * 0.13) + k * 20)], dk(c, 0.6), 5)
            p.rect([x + 110, int(SH * 0.40), x + 126, int(SH * 0.46)], (220, 220, 226), 4)
            p.line([(x + 30, int(SH * 0.10) + 10), (x + 30, GY - 40)], lt(c, 0.25), 6)
            if rnd.random() < 0.25: p.rect([x + 40, int(SH * 0.24), x + 100, int(SH * 0.30)], rnd.choice([(250, 250, 160), (250, 200, 220)]), 3)
            x += 150; i += 1
        p.d.rectangle([0, GY - 26, SW, GY], fill=(170, 170, 176)); p.line([(0, GY - 26), (SW, GY - 26)], INK, 4)
        p.d.rectangle([0, GY, SW, SH], fill=(232, 232, 224))
        for y in range(GY, SH, 110):
            for x in range(((y - GY) // 110) % 2 * 110, SW, 220): p.d.rectangle([x, y, x + 110, y + 110], fill=(206, 206, 198))
        p.line([(0, GY), (SW, GY)], INK, OW)
    elif kind == "office":
        p.wallpaper([0, 0, SW, GY], (224, 232, 240), "stripe")
        wx0, wy0, wx1, wy1 = int(SW * 0.06), int(SH * 0.06), int(SW * 0.56), int(SH * 0.34)
        p.rect([wx0 - 14, wy0 - 14, wx1 + 14, wy1 + 14], (250, 250, 250), 7)
        sky(Pen(im, rnd), SW, 0) if False else p.rect([wx0, wy0, wx1, wy1], (160, 210, 246), 5)
        xx = wx0
        while xx < wx1:
            w = rnd.randint(50, 90); h = rnd.randint(120, int((wy1 - wy0) * 0.85))
            p.d.rectangle([xx, wy1 - h, min(xx + w, wx1), wy1], fill=rnd.choice([(120, 150, 200), (150, 170, 210), (100, 130, 180)]))
            for yy in range(wy1 - h + 16, wy1 - 10, 34):
                for x2 in range(xx + 10, min(xx + w, wx1) - 10, 24): p.d.rectangle([x2, yy, x2 + 10, yy + 14], fill=(230, 240, 250))
            xx += w + 6
        p.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], INK, 7)
        p.rect([int(SW * 0.64), int(SH * 0.07), int(SW * 0.94), int(SH * 0.22)], (252, 252, 252), 6)
        pts = [(int(SW * 0.67), int(SH * 0.19)), (int(SW * 0.73), int(SH * 0.15)), (int(SW * 0.79), int(SH * 0.17)), (int(SW * 0.86), int(SH * 0.10)), (int(SW * 0.91), int(SH * 0.11))]
        p.line(pts, (60, 170, 90), 10)
        for k in range(4): p.rect([int(SW * 0.68) + k * 60, int(SH * 0.205) - (k + 1) * 18, int(SW * 0.68) + k * 60 + 36, int(SH * 0.205)], (90, 140, 220), 3)
        p.clock(int(SW * 0.79), int(SH * 0.28), 52)
        p.rect([int(SW * 0.04), int(SH * 0.50), int(SW * 0.18), GY - 26], (170, 176, 188), 6)
        for k in range(3): p.rect([int(SW * 0.055), int(SH * 0.52) + k * 120, int(SW * 0.165), int(SH * 0.52) + k * 120 + 96], (196, 200, 210), 4); p.rect([int(SW * 0.09), int(SH * 0.555) + k * 120, int(SW * 0.13), int(SH * 0.565) + k * 120], (120, 120, 130), 3)
        p.plant(int(SW * 0.92), GY - 26, 1.1)
        p.rect([int(SW * 0.30), int(SH * 0.57), int(SW * 0.76), int(SH * 0.60)], (150, 110, 80), 6)
        p.rect([int(SW * 0.45), int(SH * 0.45), int(SW * 0.64), int(SH * 0.55)], (50, 56, 72), 6, 8)
        p.rect([int(SW * 0.46), int(SH * 0.455), int(SW * 0.63), int(SH * 0.54)], (120, 190, 240), 3)
        p.rect([int(SW * 0.53), int(SH * 0.55), int(SW * 0.56), int(SH * 0.57)], (50, 56, 72), 4)
        p.rect([int(SW * 0.34), int(SH * 0.53), int(SW * 0.38), int(SH * 0.57)], (250, 250, 250), 4, 6)
        p.wood_floor(GY, SW, SH, (180, 184, 196))
    elif kind == "clinic":
        p.wallpaper([0, 0, SW, GY], (214, 238, 232), "tiles")
        p.rect([int(SW * 0.08), int(SH * 0.05), int(SW * 0.32), int(SH * 0.29)], (252, 252, 252), 6)
        for i, t in enumerate(("E", "F P", "T O Z", "L P E D")):
            p.text(int(SW * 0.20), int(SH * 0.085) + i * 105, t, int(90 * (1 - i * 0.2)))
        p.rect([int(SW * 0.40), int(SH * 0.06), int(SW * 0.56), int(SH * 0.15)], (252, 252, 252), 6)
        p.rect([int(SW * 0.465), int(SH * 0.075), int(SW * 0.495), int(SH * 0.135)], (230, 70, 70), 0)
        p.rect([int(SW * 0.425), int(SH * 0.095), int(SW * 0.535), int(SH * 0.115)], (230, 70, 70), 0)
        p.rect([int(SW * 0.64), int(SH * 0.10), int(SW * 0.92), int(SH * 0.62)], (184, 190, 200), 6, 10)
        p.rect([int(SW * 0.67), int(SH * 0.13), int(SW * 0.89), int(SH * 0.25)], (34, 52, 62), 5)
        hy = int(SH * 0.19)
        p.line([(int(SW * 0.69), hy), (int(SW * 0.74), hy), (int(SW * 0.76), hy - 50), (int(SW * 0.79), hy + 50), (int(SW * 0.81), hy), (int(SW * 0.87), hy)], (90, 230, 130), 7)
        for k in range(3): p.circ(int(SW * 0.71) + k * 70, int(SH * 0.29), 18, [(230, 80, 80), (250, 200, 70), (90, 200, 120)][k], 4)
        p.rect([-20, int(SH * 0.56), int(SW * 0.30), int(SH * 0.60)], (250, 250, 250), 6, 10)
        p.rect([-20, int(SH * 0.60), int(SW * 0.30), GY - 26], (150, 200, 220), 6)
        p.plant(int(SW * 0.50), GY - 26, 0.9)
        p.wood_floor(GY, SW, SH, (180, 210, 206))
    elif kind == "shop":
        p.wallpaper([0, 0, SW, GY], (240, 224, 190), "stripe")
        for row in range(4):
            y = int(SH * 0.06) + row * 210
            p.rect([-10, y + 170, SW + 10, y + 192], (170, 120, 80), 5)
            x = 14
            while x < SW - 50:
                t = rnd.random()
                if t < 0.4:
                    bw = rnd.randint(60, 90); bh = rnd.randint(90, 150)
                    c = rnd.choice([(230, 90, 80), (90, 160, 220), (250, 200, 80), (120, 190, 120), (240, 240, 240), (200, 140, 220)])
                    p.rect([x, y + 170 - bh, x + bw, y + 170], c, 4, 6); p.rect([x + 8, y + 170 - bh * 0.7, x + bw - 8, y + 170 - bh * 0.4], (250, 250, 250), 3)
                    x += bw + 10
                else:
                    bw = rnd.randint(50, 70); c = rnd.choice([(250, 180, 80), (220, 90, 90), (140, 200, 110)])
                    p.rect([x + 6, y + 70, x + bw - 6, y + 170], (230, 240, 246), 4, 10); p.rect([x + 10, y + 110, x + bw - 10, y + 166], c, 0, 8)
                    p.rect([x + 4, y + 56, x + bw - 4, y + 76], (190, 140, 90), 4); x += bw + 10
        for lx in (int(SW * 0.25), int(SW * 0.75)):
            p.line([(lx, 0), (lx, int(SH * 0.02))], INK, 5)
            p.d.chord([lx - 80, int(SH * 0.02) - 20, lx + 80, int(SH * 0.02) + 110], 180, 360, fill=(250, 210, 90), outline=INK, width=6)
        p.rect([-20, int(SH * 0.60), SW + 20, GY - 26], (196, 140, 92), 7)
        p.rect([-20, int(SH * 0.585), SW + 20, int(SH * 0.61)], (220, 170, 110), 6)
        p.rect([int(SW * 0.70), int(SH * 0.52), int(SW * 0.90), int(SH * 0.585)], (110, 120, 140), 6, 8)
        p.rect([int(SW * 0.72), int(SH * 0.53), int(SW * 0.82), int(SH * 0.555)], (150, 230, 160), 3)
        p.wood_floor(GY, SW, SH, (200, 170, 130))
    elif kind in ("yard", "park"):
        sky(p, SW, GY)
        for x0, c, top in ((-40, (236, 170, 140), int(SH * 0.30)), (int(SW * 0.36), (160, 196, 226), int(SH * 0.27)), (int(SW * 0.72), (240, 216, 150), int(SH * 0.31))):
            p.rect([x0, top, x0 + 360, int(SH * 0.60)], c)
            p.poly([(x0 - 20, top), (x0 + 180, top - 150), (x0 + 380, top)], dk(c, 0.7))
            p.rect([x0 + 60, top + 60, x0 + 150, top + 150], (180, 222, 248), 5); p.rect([x0 + 210, top + 60, x0 + 300, top + 150], (180, 222, 248), 5)
        p.d.rectangle([0, int(SH * 0.52), SW, GY], fill=(140, 204, 110))
        p.tree(int(SW * 0.84), int(SH * 0.66), 1.3)
        for x in range(-20, SW, 86):
            p.poly([(x, int(SH * 0.52)), (x + 35, int(SH * 0.49)), (x + 70, int(SH * 0.52)), (x + 70, int(SH * 0.66)), (x, int(SH * 0.66))], (246, 230, 196), 5)
        p.rect([-10, int(SH * 0.55), SW + 10, int(SH * 0.565)], (220, 200, 160), 4)
        p.rect([-10, int(SH * 0.62), SW + 10, int(SH * 0.635)], (220, 200, 160), 4)
        for k in range(9):
            fx, fy = rnd.uniform(20, SW - 20), rnd.uniform(int(SH * 0.69), GY - 20)
            p.line([(fx, fy), (fx, fy + 40)], (70, 140, 70), 5)
            p.circ(fx, fy, 16, rnd.choice([(240, 90, 110), (250, 210, 70), (250, 250, 250), (190, 120, 230)]), 4); p.circ(fx, fy, 6, (250, 200, 60), 0)
        p.d.rectangle([0, GY, SW, SH], fill=(120, 188, 96))
        for _ in range(60):
            gx, gy = rnd.uniform(0, SW), rnd.uniform(GY + 20, SH)
            p.line([(gx, gy), (gx - 6, gy - 22)], (96, 164, 80), 4); p.line([(gx, gy), (gx + 6, gy - 20)], (96, 164, 80), 4)
        p.line([(0, GY), (SW, GY)], INK, OW)
    elif kind == "ship":
        sky(p, SW, int(SH * 0.50))
        p.d.rectangle([0, int(SH * 0.50), SW, GY], fill=(64, 140, 206))
        p.d.chord([int(SW * 0.55), int(SH * 0.47), int(SW * 0.95), int(SH * 0.53)], 180, 360, fill=(120, 180, 110))
        for _ in range(26):
            wx, wy = rnd.uniform(0, SW), rnd.uniform(int(SH * 0.52), GY - 40)
            p.d.arc([wx - 30, wy - 10, wx + 30, wy + 14], 200, 340, fill=(220, 240, 252), width=5)
        p.rect([int(SW * 0.86), int(SH * 0.05), int(SW * 0.90), GY], (150, 104, 66), 6)
        p.poly([(int(SW * 0.86), int(SH * 0.08)), (int(SW * 0.86), int(SH * 0.40)), (int(SW * 0.50), int(SH * 0.40))], (252, 252, 246), 6)
        p.rect([-10, int(SH * 0.60), SW + 10, int(SH * 0.635)], (250, 250, 250), 6)
        for x in range(0, SW, 130): p.rect([x, int(SH * 0.635), x + 18, GY], (250, 250, 250), 4)
        p.circ(int(SW * 0.14), int(SH * 0.68), 70, (240, 90, 80), 7); p.circ(int(SW * 0.14), int(SH * 0.68), 34, (196, 150, 100), 6)
        p.wood_floor(GY, SW, SH, (200, 154, 104))
    else:
        return bg_image("living", seed, SW, SH)
    return grain(im, seed)
