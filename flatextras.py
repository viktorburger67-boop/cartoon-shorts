"""flatextras.py - original flat-style animals and props for flat.py.

animal(kind, step, scale, flip) -> (RGBA sprite, (foot_x, foot_y))  kinds: pig, dog, cat, chicken, crow, duck, cow, sheep
prop(kind, scale, text) -> (RGBA sprite, (base_x, base_y))          kinds: sign, fence, sack, crate, table, bush, cake, trophy
"""
import math
from PIL import Image, ImageDraw, ImageFont

INK = (22, 22, 26)
K = 2
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"


class C:
    def __init__(self, w, h, s, ox, oy):
        self.s = s * K
        self.im = Image.new("RGBA", (int(w * self.s), int(h * self.s)), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.ox, self.oy = ox * self.s, oy * self.s
        self.w = max(2, int(8 * self.s))

    def P(self, x, y): return (self.ox + x * self.s, self.oy + y * self.s)

    def ell(self, cx, cy, rx, ry, fill, w=None):
        self.d.ellipse([self.P(cx - rx, cy - ry), self.P(cx + rx, cy + ry)], fill=fill, outline=INK, width=self.w if w is None else int(w * self.s))

    def rect(self, x0, y0, x1, y1, fill, r=0, w=None):
        b = [self.P(x0, y0), self.P(x1, y1)]
        ww = self.w if w is None else int(w * self.s)
        if r: self.d.rounded_rectangle(b, radius=int(r * self.s), fill=fill, outline=INK, width=ww)
        else: self.d.rectangle(b, fill=fill, outline=INK, width=ww)

    def poly(self, pts, fill, w=None):
        self.d.polygon([self.P(*p) for p in pts], fill=fill, outline=INK, width=self.w if w is None else int(w * self.s))

    def line(self, pts, col=INK, w=10):
        pp = [self.P(*p) for p in pts]
        self.d.line(pp, fill=col, width=int(w * self.s), joint="curve")
        for p in (pp[0], pp[-1]):
            r = w * self.s / 2; self.d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)

    def eye(self, x, y, r=14):
        self.ell(x, y, r, r, (255, 255, 255), 5); self.ell(x + r * 0.2, y + r * 0.1, r * 0.45, r * 0.45, INK, 1)

    def done(self, flip):
        im = self.im
        if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT); fx = im.width - self.ox
        else: fx = self.ox
        return im.resize((im.width // K, im.height // K), Image.LANCZOS), (fx / K, self.oy / K)


def _legs(c, xs, top, length, step, col=INK, w=12):
    for i, x in enumerate(xs):
        sw = (14 if (i + step) % 2 == 0 else -14) if step else 0
        c.line([(x, top), (x + sw, top + length)], col, w)


def animal(kind, step=0, scale=1.0, flip=False):
    """facing right unless flip; feet origin at bottom-centre"""
    if kind == "pig":
        c = C(360, 260, scale, 180, 230); pink = (246, 170, 186)
        _legs(c, (-80, -40, 40, 80), -70, 60, step, (220, 130, 150), 20)
        c.ell(0, -120, 120, 75, pink)
        c.ell(105, -140, 58, 52, pink)
        c.ell(150, -132, 22, 18, (236, 140, 160), 5); c.ell(145, -134, 4, 5, INK, 1); c.ell(156, -134, 4, 5, INK, 1)
        c.poly([(80, -182), (100, -215), (118, -180)], pink, 6)
        c.eye(112, -158, 10)
        c.line([(-120, -140), (-140, -160), (-128, -172)], (220, 130, 150), 6)
    elif kind == "dog":
        c = C(340, 300, scale, 170, 270); fur = (196, 140, 86)
        _legs(c, (-70, -40, 40, 70), -80, 75, step, INK, 12)
        c.ell(0, -120, 100, 55, fur)
        c.line([(-95, -135), (-135, -190)], fur, 18); c.line([(-95, -135), (-135, -190)], INK, 4)
        c.ell(95, -175, 55, 50, fur)
        c.ell(70, -195, 22, 40, (150, 100, 60))
        c.ell(140, -165, 14, 12, INK, 1)
        c.eye(105, -190, 11)
        c.d.arc([c.P(105, -168), c.P(140, -145)], 20, 160, fill=INK, width=int(5 * c.s))
    elif kind == "cat":
        c = C(300, 280, scale, 150, 250); fur = (120, 120, 132)
        _legs(c, (-55, -30, 35, 60), -70, 65, step, INK, 10)
        c.ell(0, -105, 85, 45, fur)
        c.line([(-80, -115), (-120, -170), (-95, -210)], fur, 16); c.line([(-80, -115), (-120, -170), (-95, -210)], INK, 3)
        c.ell(80, -160, 48, 44, fur)
        c.poly([(48, -190), (55, -235), (78, -200)], fur, 6); c.poly([(90, -200), (112, -232), (118, -188)], fur, 6)
        c.eye(70, -165, 10); c.eye(100, -165, 10)
        c.poly([(84, -150), (94, -150), (89, -143)], (240, 140, 160), 3)
        for dy in (-148, -140): c.line([(105, dy), (135, dy - 4)], INK, 3)
    elif kind in ("chicken", "duck", "goldduck"):
        c = C(240, 300, scale, 120, 280)
        body = (250, 250, 250) if kind == "chicken" else ((236, 172, 24) if kind == "goldduck" else (250, 214, 80))
        _legs(c, (-15, 15), -70, 62, step, (240, 160, 50), 8)
        c.ell(0, -110, 70, 52, body)
        c.ell(55, -175, 36, 36, body)
        if kind == "chicken":
            c.ell(50, -214, 12, 12, (230, 60, 60), 4); c.ell(64, -210, 10, 10, (230, 60, 60), 4)
            c.poly([(88, -178), (115, -170), (88, -162)], (246, 170, 50), 4)
            c.ell(86, -152, 7, 10, (230, 60, 60), 3)
        else:
            c.rect(84, -180, 122, -164, (246, 150, 40), 8, 4)
        c.eye(60, -182, 9)
        c.d.arc([c.P(-50, -140), c.P(30, -80)], 200, 340, fill=INK, width=int(5 * c.s))
        if kind == "goldduck":    # the hidden golden duck: shine, tiny crown and sparkles
            c.d.arc([c.P(-40, -150), c.P(20, -110)], 200, 290, fill=(255, 240, 170), width=int(8 * c.s))
            c.poly([(38, -206), (44, -236), (55, -214), (66, -238), (72, -206)], (255, 214, 60), 3)
            for sx_, sy_, r_ in ((-80, -200, 16), (100, -240, 12), (-60, -40, 10), (110, -120, 9)):
                c.poly([(sx_, sy_ - r_ * 1.8), (sx_ + r_ * 0.4, sy_ - r_ * 0.4), (sx_ + r_ * 1.8, sy_), (sx_ + r_ * 0.4, sy_ + r_ * 0.4),
                        (sx_, sy_ + r_ * 1.8), (sx_ - r_ * 0.4, sy_ + r_ * 0.4), (sx_ - r_ * 1.8, sy_), (sx_ - r_ * 0.4, sy_ - r_ * 0.4)], (255, 250, 210), 2)
    elif kind == "crow":
        c = C(240, 230, scale, 120, 210); blk = (40, 42, 52)
        _legs(c, (-10, 15), -55, 50, step, INK, 6)
        c.ell(0, -95, 65, 42, blk)
        c.ell(52, -140, 32, 30, blk)
        c.poly([(80, -146), (118, -138), (80, -128)], (90, 90, 100), 4)
        c.eye(58, -146, 8)
        c.poly([(-50, -100), (-110, -120), (-60, -80)], blk, 5)
    elif kind == "cow":
        c = C(420, 330, scale, 210, 300); body = (250, 250, 248)
        _legs(c, (-110, -70, 70, 110), -95, 90, step, (60, 60, 64), 18)
        c.rect(-150, -210, 150, -90, body, 50)
        c.ell(-60, -170, 40, 28, INK, 1); c.ell(60, -130, 30, 22, INK, 1)
        c.ell(165, -215, 60, 55, body)
        c.ell(190, -185, 40, 26, (244, 180, 190), 5)
        c.poly([(130, -265), (120, -300), (150, -268)], (230, 210, 170), 5); c.poly([(195, -265), (215, -298), (210, -262)], (230, 210, 170), 5)
        c.eye(170, -230, 11)
        c.line([(-150, -190), (-175, -120)], INK, 6)
    elif kind == "sheep":
        c = C(340, 290, scale, 170, 260)
        _legs(c, (-60, -30, 35, 65), -70, 65, step, INK, 12)
        for dx, dy, r in ((-60, -130, 45), (-10, -150, 50), (45, -130, 45), (0, -105, 55), (-50, -100, 40), (50, -100, 40)):
            c.ell(dx, dy, r, r, (250, 250, 250), 6)
        c.ell(100, -150, 38, 45, (60, 60, 66))
        c.eye(110, -160, 10)
    elif kind == "camel":
        c = C(580, 520, scale, 270, 490); fur = (214, 168, 108); dk = (186, 138, 84)
        _legs(c, (-110, -70, 60, 100), -190, 182, step, dk, 24)
        c.line([(-150, -270), (-178, -180)], dk, 10)
        c.ell(0, -255, 160, 82, fur)
        c.ell(-20, -330, 78, 66, fur); c.ell(-20, -285, 100, 50, fur, 0)
        c.line([(130, -270), (190, -300), (186, -410)], INK, 74); c.line([(130, -270), (190, -300), (186, -410)], fur, 58)
        c.poly([(150, -440), (156, -478), (178, -450)], fur, 6)
        c.ell(206, -420, 58, 42, fur); c.ell(246, -404, 30, 26, (232, 196, 146), 6)
        c.eye(206, -434, 12); c.line([(190, -454), (222, -450)], INK, 6)
        c.line([(232, -394), (262, -396)], INK, 5); c.ell(258, -412, 3, 4, INK, 1)
        c.poly([(-92, -330), (52, -330), (66, -240), (-106, -240)], (196, 56, 62), 6); c.line([(-98, -262), (60, -262)], (250, 208, 80), 8)
    else:
        return animal("dog", step, scale, flip)
    return c.done(flip)


def prop(kind, scale=1.0, text=""):
    if kind == "sign":
        f = ImageFont.truetype(FONT, 64)
        lines = []
        for part in text.upper().split("|"):
            lines.append(part.strip())
        tw = max([f.getlength(l) for l in lines] + [200]) + 80
        th = len(lines) * 78 + 50
        c = C(tw + 60, th + 320, scale, (tw + 60) / 2, th + 300)
        c.rect(-14, -300, 14, 0, (150, 104, 66))
        c.rect(-tw / 2, -300 - th, tw / 2, -280, (240, 222, 180), 10)
        for i, l in enumerate(lines):
            x0, y0 = c.P(-f.getlength(l) / 2, -300 - th + 20 + i * 78)
            fs = ImageFont.truetype(FONT, int(64 * c.s))
            c.d.text((x0, y0), l, font=fs, fill=(150, 40, 40) if i == 0 else INK)
    elif kind == "fence":
        c = C(900, 300, scale, 450, 280); wood = (226, 190, 140)
        c.rect(-450, -190, 450, -165, (206, 170, 120), 0, 5); c.rect(-450, -90, 450, -65, (206, 170, 120), 0, 5)
        for x in range(-440, 450, 70):
            c.poly([(x, 0), (x, -220), (x + 25, -250), (x + 50, -220), (x + 50, 0)], wood, 5)
    elif kind == "sack":
        c = C(220, 260, scale, 110, 240); col = (200, 168, 120)
        c.poly([(-70, 0), (70, 0), (85, -120), (40, -190), (-40, -190), (-85, -120)], col)
        c.line([(-40, -170), (40, -170)], (130, 100, 70), 8)
    elif kind == "crate":
        c = C(240, 220, scale, 120, 200); col = (190, 140, 90)
        c.rect(-100, -180, 100, 0, col)
        c.line([(-100, -180), (100, 0)], (140, 96, 60), 8); c.line([(-100, -90), (100, -90)], (140, 96, 60), 8)
    elif kind == "table":
        c = C(560, 280, scale, 280, 260); col = (186, 132, 84)
        c.rect(-260, -200, 260, -170, col)
        for x in (-230, 210): c.rect(x, -170, x + 20, 0, (150, 104, 66))
        for k in range(5): c.ell(-150 + k * 70, -222, 32, 22, (210, 170, 110), 5)
    elif kind == "bush":
        c = C(420, 260, scale, 210, 240); g = (96, 168, 84)
        for dx, dy, r in ((-120, -70, 80), (0, -110, 105), (120, -70, 80), (-60, -50, 70), (60, -50, 70)):
            c.ell(dx, dy, r, r, g, 6)
        for dx, dy in ((-80, -120), (40, -160), (110, -90)):
            c.ell(dx, dy, 14, 14, (240, 90, 110), 4)
    elif kind == "cake":
        c = C(260, 260, scale, 130, 240)
        c.rect(-100, -120, 100, 0, (250, 220, 230), 20); c.rect(-100, -120, 100, -80, (240, 120, 160), 20)
        c.rect(-6, -175, 6, -120, (120, 180, 240), 0, 4); c.ell(0, -188, 9, 14, (250, 200, 60), 3)
    elif kind == "trophy":
        c = C(240, 300, scale, 120, 280); g = (250, 200, 60)
        c.rect(-60, -40, 60, 0, (150, 104, 66)); c.rect(-12, -110, 12, -40, g)
        c.d.chord([c.P(-80, -260), c.P(80, -100)], 0, 180, fill=g, outline=INK, width=c.w)
        c.rect(-80, -182, 80, -176, g, 0, 0)
    elif kind == "tower":        # a white marble bell tower that leans; text = number of floors (default 8)
        floors = int(text) if str(text).isdigit() else 8
        fh = 120; w = 260; H = floors * fh + 80
        c = C(900, H + 160, scale, 300, H + 140)
        ang = math.radians(float(5.5))
        def T(x, y): return (x * math.cos(ang) - y * math.sin(ang), x * math.sin(ang) + y * math.cos(ang))
        c.poly([T(-w / 2 - 20, 0), T(w / 2 + 20, 0), T(w / 2 + 20, -40), T(-w / 2 - 20, -40)], (226, 222, 210))
        for f in range(floors):
            y0 = -40 - f * fh; y1 = y0 - fh; ww = w if f < floors - 1 else w * 0.78
            body = (246, 242, 230) if f % 2 == 0 else (238, 234, 222)
            c.poly([T(-ww / 2, y0), T(ww / 2, y0), T(ww / 2, y1), T(-ww / 2, y1)], body, 5)
            c.poly([T(ww * 0.18, y0), T(ww / 2, y0), T(ww / 2, y1), T(ww * 0.18, y1)], (214, 210, 198), 0)
            c.poly([T(-ww / 2 - 10, y1 + 10), T(ww / 2 + 10, y1 + 10), T(ww / 2 + 10, y1), T(-ww / 2 - 10, y1)], (226, 222, 210), 4)
            n = 5 if f < floors - 1 else 4
            for k in range(n):
                ax = -ww / 2 + ww * (k + 0.5) / n; aw = ww / n * 0.30
                c.poly([T(ax - aw, y0 - 14), T(ax + aw, y0 - 14), T(ax + aw, y1 + 40), T(ax, y1 + 22), T(ax - aw, y1 + 40)], (120, 116, 110), 0)
        if floors >= 6:
            yb = -40 - floors * fh
            c.poly([T(-w * 0.30, yb), T(w * 0.30, yb), T(w * 0.30, yb - 60), T(-w * 0.30, yb - 60)], (240, 236, 226), 5)
    elif kind == "anvil":
        c = C(420, 300, scale, 210, 280); m = (70, 74, 86)
        c.rect(-60, -110, 60, 0, (110, 80, 54), 8)
        c.poly([(-170, -200), (120, -200), (170, -170), (60, -150), (60, -110), (-60, -110), (-60, -150), (-120, -170)], m)
        c.line([(-150, -192), (100, -192)], (150, 156, 170), 6)
    elif kind == "banner":       # text = colour name
        col = {"red": (200, 52, 52), "blue": (52, 96, 200), "teal": (34, 140, 140), "green": (52, 150, 90), "gold": (220, 170, 40),
               "purple": (120, 64, 170)}.get(text or "red", (200, 52, 52))
        c = C(260, 900, scale, 60, 880)
        c.rect(-10, -860, 10, 0, (130, 92, 60), 0, 5)
        c.poly([(10, -840), (190, -840), (190, -520), (100, -580), (10, -520)], col)
        c.ell(100, -720, 44, 44, (250, 240, 210), 5)
    elif kind == "target":       # archery target on a wooden stand; centre is 760 units above the ground
        c = C(560, 1040, scale, 280, 1010)
        c.line([(-60, -700), (-170, 0)], INK, 40); c.line([(-60, -700), (-170, 0)], (150, 104, 66), 24)
        c.line([(60, -700), (170, 0)], INK, 40); c.line([(60, -700), (170, 0)], (150, 104, 66), 24)
        for r, col in ((215, (250, 250, 248)), (172, (44, 44, 50)), (130, (70, 150, 226)), (88, (226, 56, 56)), (44, (255, 214, 50))):
            c.ell(0, -760, r, r, col, 8 if r == 215 else 5)
    elif kind == "arrow":        # flies to the right, origin = the tip
        c = C(400, 100, scale, 385, 50)
        c.line([(-350, 0), (-30, 0)], INK, 18); c.line([(-350, 0), (-30, 0)], (200, 150, 96), 8)
        for sy in (-1, 1): c.poly([(-362, 0), (-330, sy * 30), (-262, sy * 30), (-290, 0)], (226, 56, 56), 5)
        c.poly([(0, 0), (-52, -24), (-40, 0), (-52, 24)], (176, 184, 198), 6)
    elif kind in ("bow", "bowdrawn"):    # origin = the grip (hand), faces right
        c = C(480, 780, scale, 400, 390); wood = (150, 92, 48)
        pts = []
        for k in range(25):
            u = -1 + k / 12; pts.append((-118 * u * u * (1.25 if kind == "bowdrawn" else 1.0), 330 * u))
        c.line(pts, INK, 34); c.line(pts, wood, 18)
        a, b = pts[0], pts[-1]
        if kind == "bowdrawn": c.line([a, (-330, 0), b], (245, 240, 225), 7)
        else: c.line([a, b], (245, 240, 225), 7)
        c.line([(0, -38), (0, 38)], (90, 54, 30), 30)
    elif kind == "phone":        # text "crack" = broken screen; origin = centre
        c = C(160, 260, scale, 80, 130)
        c.rect(-62, -112, 62, 112, (34, 36, 46), 22)
        c.rect(-50, -98, 50, 98, (110, 206, 250), 12, 3)
        for k in range(6): c.rect(-38 + (k % 3) * 28, -78 + (k // 3) * 32, -18 + (k % 3) * 28, -56 + (k // 3) * 32, ((255, 110, 110), (255, 214, 80), (120, 220, 130))[k % 3], 5, 2)
        if text == "crack":
            for q in ([(-50, -60), (-6, -10), (50, -44)], [(-6, -10), (-20, 60), (10, 98)], [(-6, -10), (50, 50)], [(-20, 60), (-50, 30)]): c.line(q, (255, 255, 255), 8); c.line(q, INK, 3)
    elif kind == "teacup":       # origin = the handle side (hand)
        c = C(230, 260, scale, 115, 190)
        for dx in (-24, 14): c.line([(dx, -84), (dx + 14, -112), (dx, -138), (dx + 14, -164)], (255, 255, 255), 9)
        c.ell(66, -18, 28, 26, None, 12)
        c.d.chord([c.P(-64, -126), c.P(64, 54)], 0, 180, fill=(250, 250, 246), outline=INK, width=c.w)
        c.ell(0, -38, 64, 14, (190, 110, 50), 6); c.rect(-30, 46, 30, 58, (250, 250, 246), 4, 5)
        c.line([(-46, 2), (46, 2)], (70, 150, 226), 8)
    elif kind == "feathers":
        c = C(420, 420, scale, 210, 210)
        for x, y, a in ((-130, -60, 0.6), (-60, -150, -0.5), (40, -120, 0.9), (130, -50, -0.8), (-100, 70, -0.2), (90, 80, 0.4), (0, 130, 1.2)):
            vx, vy = math.cos(a) * 44, math.sin(a) * 44; nx, ny = -vy * 0.36, vx * 0.36
            c.poly([(x - vx, y - vy), (x + nx, y + ny), (x + vx, y + vy), (x - nx, y - ny)], (255, 255, 255), 5); c.line([(x - vx, y - vy), (x + vx * 0.6, y + vy * 0.6)], (180, 180, 190), 3)
    elif kind in ("candle", "candle_out"):      # origin = the bottom of the holder
        c = C(220, 420, scale, 110, 390)
        if kind == "candle":
            for r, a in ((100, 40), (74, 60), (50, 90)):
                g = Image.new("RGBA", c.im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([c.P(-r, -270 - r), c.P(r, -270 + r)], fill=(255, 220, 110, a)); c.im.alpha_composite(g)
            c.d = ImageDraw.Draw(c.im)
        c.rect(-32, -210, 32, -22, (252, 244, 220), 10); c.ell(-32, -150, 10, 26, (252, 244, 220), 5)
        c.line([(0, -212), (0, -236)], INK, 7)
        if kind == "candle":
            c.poly([(0, -330), (30, -268), (18, -230), (-18, -230), (-30, -268)], (255, 160, 40), 6); c.poly([(0, -296), (14, -260), (0, -238), (-14, -260)], (255, 236, 130), 0)
        else:
            c.line([(0, -246), (18, -276), (-8, -306), (14, -340), (0, -370)], (235, 235, 240), 12)
        c.ell(0, -14, 84, 20, (220, 170, 60), 7)
    elif kind == "soup":         # origin = bottom
        c = C(260, 260, scale, 130, 240)
        if text != "cold":
            for dx in (-34, 12): c.line([(dx, -130), (dx + 16, -160), (dx, -186), (dx + 16, -212)], (255, 255, 255), 10)
        c.d.chord([c.P(-100, -210), c.P(100, 0)], 0, 180, fill=(190, 90, 60), outline=INK, width=c.w)
        c.ell(0, -105, 100, 24, (246, 190, 80) if text != "cold" else (150, 190, 220), 7)
    elif kind == "tent":         # caravan inn tent; text = colour name
        col = {"red": (206, 70, 60), "blue": (64, 120, 196), "teal": (40, 150, 150), "gold": (226, 170, 60)}.get(text or "red", (206, 70, 60))
        c = C(1000, 900, scale, 500, 870); cr = (250, 236, 206)
        c.line([(0, -780), (0, -860)], INK, 12); c.poly([(6, -860), (110, -832), (6, -800)], (255, 214, 60), 6)
        for k in range(6):
            x0, x1 = -300 + k * 100, -200 + k * 100; b0, b1 = -420 + k * 140, -280 + k * 140
            c.poly([(0, -790), (x0 * 1.25, -420), (x1 * 1.25, -420)], col if k % 2 == 0 else cr, 5)
            c.poly([(x0 * 1.25, -420), (x1 * 1.25, -420), (b1, 0), (b0, 0)], cr if k % 2 == 0 else col, 5)
        c.poly([(0, -400), (130, 0), (-130, 0)], (70, 44, 40))
        for k in range(8):
            x = -375 + k * 94; c.d.chord([c.P(x, -452), c.P(x + 94, -368)], 0, 180, fill=(255, 214, 60) if k % 2 else cr, outline=INK, width=int(5 * c.s))
    elif kind == "bed":          # text "lumpy" = a sad bed
        c = C(720, 360, scale, 360, 340); lum = text == "lumpy"
        c.rect(-330, -270, -296, 0, (150, 104, 66)); c.rect(296, -190, 330, 0, (150, 104, 66))
        c.rect(-310, -110, 310, -50, (186, 132, 84))
        if lum:
            for k in range(6): c.ell(-250 + k * 100, -128, 66, 30 + (k % 2) * 26, (170, 160, 140), 6)
            c.rect(-310, -128, 310, -84, (170, 160, 140), 0, 0)
        else:
            c.rect(-310, -190, 310, -90, (250, 250, 250), 40); c.rect(-120, -200, 314, -90, (96, 160, 230), 40); c.ell(-230, -206, 78, 36, (255, 255, 255), 6)
    else:
        return prop("crate", scale, text)
    return c.done(False)
