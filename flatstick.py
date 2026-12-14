"""flatstick.py - our stickman cast (story.json: "chars": "stick"), drawn to the user's reference (Dec 14):

perfectly round white head with a clean black outline, a few hair strands (or a simple hair shape),
black oval eyes, thin expressive brows, a small smirk; thin WHITE outlined neck, arms and legs;
real clothes with fold lines (baggy tee with sleeves, cuffed denim shorts, trousers, dresses, suits...)
and chunky white sneakers with laces, plus a soft ground shadow. Costumes for historical stories
(king, queen, knight, soldier, smith, peasant, merchant, wizard, captain) via cast "outfit" / "team".
Same geometry, faces, poses and walking steps as the classic style.
"""
import math
from PIL import Image, ImageDraw

K = 2
R = 190
LEG, TH, TW = 230, 270, 232
HEADY = -LEG - TH - R * 0.80
TOPY = HEADY - R
INK = (24, 22, 26)
WHITE = (252, 252, 250)
GOLD = (240, 196, 60)
DENIM = (74, 118, 168)

DEFAULT = {
    "max": ("tee", "shorts"), "leo": ("tee", "shorts"), "mia": ("tee", "skirt"), "zoe": ("hoodie", "pants"), "nia": ("tee", "shorts"),
    "teach": ("shirt", "pants"), "dad": ("tee", "pants"), "mom": ("dress", None), "gramps": ("cardigan", "pants"), "boss": ("suit", "pants"),
    "doc": ("labcoat", "pants"), "ned": ("apron", "pants"), "gus": ("tee", "pants"), "lou": ("suit", "pants"), "ivy": ("cardigan", "skirt"),
    "mae": ("dress", None), "tim": ("hoodie", "shorts"), "pip": ("shirt", "shorts"), "capt": ("captain", "pants"),
}
FACIAL = {"dad": "stache", "ned": "stache", "lou": "stache", "gramps": "stache", "capt": "beard"}
TEAM = {"red": (200, 52, 52), "blue": (52, 96, 200), "green": (52, 150, 90), "teal": (34, 140, 140), "purple": (120, 64, 170),
        "gold": (210, 160, 40), "orange": (230, 120, 40), "black": (36, 36, 40)}
TOPS = {"max": (30, 30, 34), "leo": (236, 196, 60), "tim": (226, 110, 50), "gus": (90, 140, 90), "dad": (70, 130, 90)}
COSTUMES = ("king", "queen", "knight", "soldier", "smith", "peasant", "merchant", "wizard", "captain")


def _dk(c, k=0.78): return tuple(int(v * k) for v in c[:3])
def _lt(c, k=0.25): return tuple(int(v + (255 - v) * k) for v in c[:3])


def draw_char(who, face="idle", pose="idle", blink=False, mouth=None, scale=1.0, flip=False, step=0, cast=None, outfit=None, team=None):
    sp = (cast or {}).get(who, {})
    out, bottom = DEFAULT.get(who, ("tee", "pants"))
    if outfit:
        out = outfit
        bottom = "pants" if outfit not in ("dress", "queen", "king", "wizard") else None
    top = TEAM.get(team) if team else TOPS.get(who, sp.get("top", (40, 40, 44)))
    s = scale * K
    cw, ch = int(1000 * s), int(1450 * s)
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    st = {"d": ImageDraw.Draw(im)}
    ox, oy = cw / 2, 1290 * s
    P = lambda x, y: (ox + x * s, oy + y * s)
    ow = max(2, int(7 * s))

    def D(): return st["d"]
    def rf(): st["d"] = ImageDraw.Draw(im)

    def line(pts, col=INK, wd=12):
        pp = [P(*p) for p in pts]
        D().line(pp, fill=col, width=int(wd * s), joint="curve")
        for p in pp: r = wd * s / 2; D().ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)

    def limb(pts, wd=22):
        line(pts, INK, wd + 13); line(pts, WHITE, wd)

    def poly(pts, fill, w=None):
        D().polygon([P(*p) for p in pts], fill=fill, outline=INK if (w is None or w) else None, width=ow if w is None else w)

    def ell(cx, cy, rx, ry, fill, w=None):
        D().ellipse([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], fill=fill, outline=INK if (w is None or w) else None, width=ow if w is None else w)

    def fold(pts, col):
        D().line([P(*p) for p in pts], fill=col, width=max(1, int(4 * s)), joint="curve")

    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([P(-150, -14), P(150, 20)], fill=(0, 0, 0, 45)); im.alpha_composite(sh); rf()
    yT = -LEG - TH
    if out in ("king", "queen"):
        cc = TEAM.get(team, (176, 30, 40) if out == "king" else (120, 60, 170))
        poly([(-TW / 2 + 16, yT + 14), (TW / 2 - 16, yT + 14), (TW / 2 + 70, -12), (-TW / 2 - 70, -12)], cc)
    feet = []
    for sx in (-1, 1):
        fwd = 0 if not step else (44 if (sx < 0) == (step == 1) else -34)
        lift = 0 if not step else (-10 if fwd > 0 else 0)
        hx, fx = sx * 32, (sx * 26 + fwd) if step else sx * 38
        limb([(hx, -LEG + 6), (fx, -36 + lift)], 22)
        feet.append((fx, lift))
    hipY = -LEG - 12
    if bottom == "shorts":
        for sx in (-1, 1):
            fx = feet[0 if sx < 0 else 1][0]
            kx = (sx * 34 + fx) / 2
            poly([(sx * 4, hipY), (sx * 98, hipY), (kx + sx * 44, -LEG * 0.42), (kx - sx * 28, -LEG * 0.42)], DENIM)
            poly([(kx - sx * 28, -LEG * 0.42 - 26), (kx + sx * 44, -LEG * 0.42 - 26), (kx + sx * 46, -LEG * 0.42), (kx - sx * 30, -LEG * 0.42)], _lt(DENIM, 0.18), int(5 * s))
        poly([(-98, hipY - 30), (98, hipY - 30), (98, hipY + 6), (-98, hipY + 6)], DENIM)
        fold([(0, hipY - 26), (0, hipY + 30)], _dk(DENIM, 0.6)); fold([(30, hipY - 22), (64, hipY + 20)], _dk(DENIM, 0.6))
    elif bottom == "pants":
        pc = sp.get("pants", (54, 62, 84)) if out not in COSTUMES else ((110, 80, 54) if out in ("smith", "peasant") else (60, 60, 70))
        for sx in (-1, 1):
            fx, lift = feet[0 if sx < 0 else 1]
            poly([(sx * 4, hipY), (sx * 96, hipY), (fx + sx * 40, -44 + lift), (fx - sx * 34, -44 + lift)], pc)
            fold([(sx * 50, hipY + 60), (fx + sx * 6, -90 + lift)], _dk(pc, 0.7))
        poly([(-96, hipY - 30), (96, hipY - 30), (96, hipY + 6), (-96, hipY + 6)], pc)
    elif bottom == "skirt":
        sc_ = sp.get("skirt", (90, 90, 150))
        poly([(-90, hipY - 30), (90, hipY - 30), (130, -LEG * 0.45), (-130, -LEG * 0.45)], sc_)
        for k in (-60, 0, 60): fold([(k * 0.6, hipY), (k, -LEG * 0.48)], _dk(sc_, 0.7))
    for fx, lift in feet:
        bx = fx + 10
        D().rounded_rectangle([P(bx - 56, -46 + lift), P(bx + 64, 4 + lift)], radius=int(26 * s), fill=WHITE, outline=INK, width=ow)
        D().line([P(bx - 52, -12 + lift), P(bx + 60, -12 + lift)], fill=INK, width=int(4 * s))
        for k in range(3): D().line([P(bx - 26 + k * 16, -40 + lift), P(bx - 14 + k * 16, -30 + lift)], fill=INK, width=int(4 * s))
    tw, bw = TW / 2 - 4, TW / 2 + 12
    hem = hipY + 30
    col = top
    if out in ("dress", "queen", "king", "wizard", "labcoat"):
        col = {"dress": top, "queen": TEAM.get(team, (150, 90, 200)), "king": TEAM.get(team, (200, 40, 48)),
               "wizard": (60, 70, 150), "labcoat": WHITE}[out]
        hem = -60 if out != "labcoat" else -LEG * 0.40
        poly([(-tw + 28, yT), (tw - 28, yT), (tw + 6, yT + 52), (bw + 50, hem), (-bw - 50, hem), (-tw - 6, yT + 52)], col)
        fold([(-40, yT + 160), (-70, hem - 10)], _dk(col, 0.7)); fold([(50, yT + 180), (80, hem - 10)], _dk(col, 0.7))
        if out == "king":
            poly([(-28, yT), (28, yT), (22, hem), (-22, hem)], WHITE, int(3 * s))
            for k in range(8): ell(0, yT + 40 + k * 46, 5, 7, INK, 0)
            D().rectangle([P(-tw - 8, -LEG - 60), P(tw + 8, -LEG - 36)], fill=GOLD, outline=INK, width=int(3 * s))
        if out == "labcoat":
            fold([(0, yT + 40), (0, hem)], (170, 170, 180)); D().rectangle([P(40, yT + 70), P(84, yT + 112)], outline=(150, 150, 160), width=int(4 * s))
        if out == "wizard":
            for k in range(5): ell(-50 + k * 25, yT + 120 + (k % 2) * 90, 8, 8, (250, 220, 90), 0)
    else:
        if out == "knight": col = (186, 192, 204)
        if out == "smith": col = (222, 204, 176)
        if out == "peasant": col = (160, 128, 86) if not team else top
        if out == "captain": col = (36, 52, 96)
        if out == "shirt": col = sp.get("top", (230, 230, 236))
        poly([(-tw + 30, yT), (tw - 30, yT), (tw + 4, yT + 46), (bw, hem - 10), (bw - 10, hem + 6), (0, hem + 14), (-bw + 10, hem + 6), (-bw, hem - 10), (-tw - 4, yT + 46)], col)
        fc = _lt(col, 0.22) if sum(col) < 200 else _dk(col, 0.72)
        fold([(-60, yT + 120), (-40, hem - 20)], fc); fold([(52, yT + 150), (70, hem - 14)], fc); fold([(-10, hem - 50), (20, hem - 6)], fc)
        D().chord([P(-38, yT - 18), P(38, yT + 26)], 0, 180, fill=_dk(col, 0.82) if sum(col) > 200 else _lt(col, 0.15), outline=INK, width=int(4 * s))
        if out == "hoodie":
            D().chord([P(-tw + 8, yT - 44), P(tw - 8, yT + 60)], 180, 360, fill=_dk(col, 0.85), outline=INK, width=int(4 * s))
            poly([(-62, yT + 150), (62, yT + 150), (74, yT + 205), (-74, yT + 205)], _dk(col, 0.9), int(4 * s))
            line([(-16, yT + 12), (-20, yT + 74)], WHITE, 5); line([(16, yT + 12), (20, yT + 74)], WHITE, 5)
        if out == "shirt":
            poly([(-34, yT - 4), (0, yT + 34), (-14, yT + 46)], WHITE, int(3 * s)); poly([(34, yT - 4), (0, yT + 34), (14, yT + 46)], WHITE, int(3 * s))
            for k in range(4): ell(0, yT + 70 + k * 46, 6, 6, _dk(col, 0.6), 0)
        if out == "suit":
            poly([(-40, yT), (40, yT), (0, yT + 92)], WHITE, int(3 * s))
            poly([(-8, yT + 20), (8, yT + 20), (14, yT + 150), (0, yT + 170), (-14, yT + 150)], (200, 40, 50), int(3 * s))
            line([(-40, yT), (-6, yT + 132)], _dk(col, 0.55), 5); line([(40, yT), (6, yT + 132)], _dk(col, 0.55), 5)
        if out == "cardigan":
            poly([(-30, yT), (30, yT), (16, hem), (-16, hem)], (250, 246, 236), int(3 * s))
            for k in range(4): ell(26, yT + 52 + k * 50, 7, 7, _dk(col, 0.6), 0)
        if out in ("apron", "smith"):
            ac = WHITE if out == "apron" else (120, 76, 44)
            poly([(-tw + 34, yT + 44), (tw - 34, yT + 44), (tw - 12, hem + 20), (-tw + 12, hem + 20)], ac, int(4 * s))
            line([(-tw + 34, yT + 44), (-22, yT - 2)], ac, 8); line([(tw - 34, yT + 44), (22, yT - 2)], ac, 8)
        if out == "peasant": line([(-tw, -LEG - 46), (tw, -LEG - 46)], (210, 180, 120), 10)
        if out == "knight":
            for yy in (yT + 70, yT + 130, yT + 190): fold([(-tw + 10, yy), (tw - 10, yy)], (140, 146, 160))
            poly([(-70, yT + 20), (70, yT + 20), (0, yT + 110)], TEAM.get(team, (200, 52, 52)), int(3 * s))
        if out == "soldier": D().rectangle([P(-tw - 2, -LEG - 70), P(tw + 2, -LEG - 48)], fill=(110, 76, 44), outline=INK, width=int(3 * s))
        if out == "captain":
            for k in range(4): ell(0, yT + 50 + k * 48, 8, 8, GOLD, int(2 * s))
        if out == "merchant":
            poly([(-tw, yT + 46), (-20, yT + 10), (-22, hem), (-bw, hem)], (120, 40, 50), int(3 * s))
            poly([(tw, yT + 46), (20, yT + 10), (22, hem), (bw, hem)], (120, 40, 50), int(3 * s))
    sleeve_col = col
    long_sleeve = out in ("hoodie", "suit", "cardigan", "labcoat", "knight", "king", "queen", "wizard", "captain", "shirt", "merchant")
    sh_y = yT + 40
    L_, Rr = -tw + 6, tw - 6

    def arm(side, kind):
        sx = -1 if side == "l" else 1
        x0 = L_ if side == "l" else Rr
        if kind == "down":     pts = [(x0, sh_y), (x0 + sx * 30, sh_y + 115), (x0 + sx * 34, sh_y + 215)]
        elif kind == "pocket": pts = [(x0, sh_y), (x0 + sx * 26, sh_y + 120), (x0 + sx * 4, sh_y + 205)]
        elif kind == "out":    pts = [(x0, sh_y), (x0 + sx * 130, sh_y + 20), (x0 + sx * 245, sh_y + 6)]
        elif kind == "up":     pts = [(x0, sh_y), (x0 + sx * 70, sh_y - 100), (x0 + sx * 96, sh_y - 205)]
        elif kind == "hip":    pts = [(x0, sh_y), (x0 + sx * 84, sh_y + 92), (x0 - sx * 4, sh_y + 168)]
        elif kind == "shrug":  pts = [(x0, sh_y), (x0 + sx * 76, sh_y + 100), (x0 + sx * 150, sh_y + 10)]
        elif kind == "front":  pts = [(x0, sh_y), (x0 + sx * 36, sh_y + 114), (x0 - sx * 62, sh_y + 128)]
        else:                  pts = [(x0, sh_y), (x0 + sx * 30, sh_y + 115), (x0 + sx * 34, sh_y + 215)]
        limb(pts, 20)
        a, b = pts[0], pts[1]
        if long_sleeve:
            line(pts, INK, 50); line(pts, sleeve_col, 37)
            hx, hy = pts[-1]; ell(hx, hy, 19, 19, WHITE, int(5 * s))
        else:
            m_ = (a[0] + (b[0] - a[0]) * 0.55, a[1] + (b[1] - a[1]) * 0.55)
            ang = math.atan2(m_[1] - a[1], m_[0] - a[0]); nx, ny = -math.sin(ang), math.cos(ang)
            wdt = 40
            poly([(a[0] + nx * wdt, a[1] + ny * wdt), (a[0] - nx * wdt, a[1] - ny * wdt),
                  (m_[0] - nx * wdt * 0.85, m_[1] - ny * wdt * 0.85), (m_[0] + nx * wdt * 0.85, m_[1] + ny * wdt * 0.85)], sleeve_col)
            if kind != "pocket":
                hx, hy = pts[-1]; ell(hx, hy, 19, 19, WHITE, int(5 * s))

    arms = {"idle": ("pocket", "pocket"), "point": ("pocket", "out"), "armsup": ("up", "up"), "cheer": ("up", "up"),
            "hips": ("hip", "hip"), "shrug": ("shrug", "shrug"), "wave": ("down", "up"), "hold": ("front", "front"),
            "think": ("down", "front")}.get(pose, ("down", "down"))
    if pose == "idle" and (out in COSTUMES or long_sleeve or bottom not in ("shorts", "pants")): arms = ("down", "down")
    for side, kind in zip("lr", arms): arm(side, kind)
    limb([(0, yT + 6), (0, yT - 46)], 20)
    hy = HEADY + R * 0.10
    rr = R * 0.96
    hair, hc = sp.get("hair", "bald"), sp.get("hc", INK)
    hat = {"king": "crown", "queen": "tiara", "knight": "helmet", "soldier": "helm", "wizard": "wizhat", "captain": "capthat",
           "smith": "bandana", "merchant": "beret"}.get(out)
    if hair == "captain" and not hat: hat = "capthat"
    if hair == "long" and hat not in ("helmet", "helm"):
        D().rounded_rectangle([P(-rr * 1.08, hy - rr * 0.55), P(rr * 1.08, hy + rr * 0.95)], radius=int(R * 0.45 * s), fill=hc, outline=INK, width=ow)
    if hair == "pony" and not hat: ell(rr * 1.02, hy - rr * 0.05, R * 0.24, R * 0.46, hc)
    if hair == "bun" and not hat: ell(0, hy - rr * 1.12, R * 0.30, R * 0.24, hc)
    if hair == "puffs" and not hat:
        for sx in (-1, 1): ell(sx * rr * 0.96, hy - rr * 0.62, R * 0.34, R * 0.34, hc)
    ell(0, hy, rr, rr, WHITE, int(8 * s))
    if not hat:
        if hair == "bowl" and who in ("max", "pip", "teach"):
            for dx, h_, bend in ((-0.10, 0.30, -0.12), (0.02, 0.40, 0.02), (0.12, 0.30, 0.12)):
                x0 = dx * rr; y0 = hy - rr * 0.99
                D().line([P(x0, y0), P(x0 + bend * rr * 0.5, y0 - h_ * rr * 0.6), P(x0 + bend * rr, y0 - h_ * rr)],
                         fill=INK if who != "pip" else (190, 150, 60), width=int(9 * s), joint="curve")
        elif hair in ("bowl", "bob", "long", "pony", "bun", "puffs", "flat"):
            frac = {"bowl": 0.42, "bob": 0.40, "long": 0.46, "pony": 0.52, "bun": 0.58, "puffs": 0.52, "flat": 0.58}[hair]
            mm = Image.new("L", im.size, 0); dd = ImageDraw.Draw(mm)
            dd.ellipse([P(-rr, hy - rr), P(rr, hy + rr)], fill=255)
            dd.rectangle([0, P(0, hy - rr * frac)[1], im.width, im.height], fill=0)
            dd.polygon([P(-rr * 0.1, hy - rr * frac), P(rr, hy - rr * frac), P(rr, hy - rr * (frac + 0.26))], fill=0)
            im.paste(Image.new("RGBA", im.size, tuple(hc[:3]) + (255,)), (0, 0), mm); rf()
            ell(0, hy, rr, rr, None, int(8 * s))
            if hair == "bob":
                for sx in (-1, 1):
                    D().rounded_rectangle([P(sx * rr * 0.86 - R * 0.2, hy - rr * 0.48), P(sx * rr * 0.86 + R * 0.2, hy + rr * 0.45)],
                                          radius=int(R * 0.16 * s), fill=hc, outline=INK, width=ow)
        elif hair == "bald" and who in ("dad", "ned"):
            for dx in (-0.06, 0.06):
                D().line([P(dx * rr, hy - rr * 0.99), P(dx * rr + 10, hy - rr * 1.16)], fill=INK, width=int(7 * s))
        elif hair == "cap":
            D().chord([P(-rr * 1.02, hy - rr * 1.06), P(rr * 1.02, hy + rr * 0.4)], 180, 360, fill=hc, outline=INK, width=ow)
            D().rounded_rectangle([P(-rr * 0.1, hy - rr * 0.40), P(rr * 1.5, hy - rr * 0.27)], radius=int(12 * s), fill=_dk(hc, 0.85), outline=INK, width=ow)
        elif hair == "flatcap":
            D().chord([P(-rr * 1.05, hy - rr * 1.04), P(rr * 1.05, hy + rr * 0.2)], 180, 360, fill=hc, outline=INK, width=ow)
            D().rounded_rectangle([P(-rr * 1.1, hy - rr * 0.48), P(rr * 1.3, hy - rr * 0.36)], radius=int(10 * s), fill=_dk(hc), outline=INK, width=ow)
        elif hair == "tophat":
            D().rounded_rectangle([P(-R * 0.6, hy - rr * 1.95), P(R * 0.6, hy - rr * 0.84)], radius=int(8 * s), fill=hc, outline=INK, width=ow)
            D().rectangle([P(-R * 0.6, hy - rr * 1.08), P(R * 0.6, hy - rr * 0.94)], fill=(200, 40, 50))
            D().rounded_rectangle([P(-R * 1.0, hy - rr * 0.94), P(R * 1.0, hy - rr * 0.80)], radius=int(10 * s), fill=hc, outline=INK, width=ow)
    if hat == "crown":
        pts = [(-R * 0.6, hy - rr * 0.80)]
        for k in range(5):
            x0 = -R * 0.6 + k * R * 0.3
            pts += [(x0 + R * 0.15, hy - rr * 1.32), (x0 + R * 0.3, hy - rr * 1.02 if k < 4 else hy - rr * 0.80)]
        pts += [(R * 0.6, hy - rr * 0.72), (-R * 0.6, hy - rr * 0.72)]
        poly(pts, GOLD)
        for k in range(3): ell(-R * 0.3 + k * R * 0.3, hy - rr * 0.86, 12, 12, (200, 40, 60) if k != 1 else (60, 120, 220), int(3 * s))
    elif hat == "tiara":
        poly([(-R * 0.5, hy - rr * 0.88), (-R * 0.25, hy - rr * 1.08), (0, hy - rr * 1.22), (R * 0.25, hy - rr * 1.08), (R * 0.5, hy - rr * 0.88)], GOLD)
    elif hat in ("helmet", "helm"):
        hcol = (180, 186, 198)
        D().chord([P(-rr * 1.06, hy - rr * 1.12), P(rr * 1.06, hy + rr * 0.6)], 180, 360, fill=hcol, outline=INK, width=ow)
        D().rectangle([P(-rr * 1.06, hy - rr * 0.30), P(rr * 1.06, hy - rr * 0.18)], fill=_dk(hcol, 0.8), outline=INK, width=int(4 * s))
        if hat == "helmet":
            D().rectangle([P(-12, hy - rr * 0.3), P(12, hy + rr * 0.15)], fill=hcol, outline=INK, width=int(4 * s))
            ell(0, hy - rr * 1.22, R * 0.16, R * 0.22, TEAM.get(team, (200, 52, 52)), int(4 * s))
    elif hat == "wizhat":
        poly([(-R * 1.1, hy - rr * 0.72), (R * 1.1, hy - rr * 0.72), (R * 0.2, hy - rr * 2.3)], (60, 70, 150))
        ell(R * 0.2, hy - rr * 2.3, 14, 14, GOLD, int(3 * s))
    elif hat == "capthat":
        D().rounded_rectangle([P(-R * 0.95, hy - rr * 1.3), P(R * 0.95, hy - rr * 0.72)], radius=int(40 * s), fill=WHITE, outline=INK, width=ow)
        D().rectangle([P(-R * 0.95, hy - rr * 0.9), P(R * 0.95, hy - rr * 0.72)], fill=(30, 40, 80))
        D().chord([P(-R * 0.9, hy - rr * 0.84), P(R * 0.9, hy - rr * 0.46)], 0, 180, fill=INK)
    elif hat == "bandana":
        D().chord([P(-rr * 1.02, hy - rr * 1.04), P(rr * 1.02, hy + rr * 0.1)], 180, 360, fill=(190, 50, 50), outline=INK, width=ow)
    elif hat == "beret":
        ell(-R * 0.1, hy - rr * 0.92, R * 0.85, R * 0.30, (90, 40, 60))
    ex, ey = rr * 0.30, hy - rr * 0.05
    erx, ery = R * 0.065, R * 0.10
    closed = blink or face in ("sleepy",)
    happy_closed = face in ("laugh", "content")
    gaze = R * 0.03 if face == "curious" else 0
    for sx in (-1, 1):
        cx = sx * ex
        if closed: D().line([P(cx - erx * 1.5, ey + 4), P(cx + erx * 1.5, ey + 4)], fill=INK, width=int(8 * s)); continue
        if happy_closed: D().arc([P(cx - erx * 1.7, ey - ery * 0.6), P(cx + erx * 1.7, ey + ery * 1.3)], 200, 340, fill=INK, width=int(8 * s)); continue
        k_ = {"surprised": 1.35, "scared": 0.7}.get(face, 1.0)
        if face in ("surprised", "scared"):
            ell(cx, ey, erx * 2.2, ery * 1.7, WHITE, int(5 * s))
        ell(cx + gaze, ey, erx * k_, ery * k_, INK, 0)
        ell(cx + gaze - erx * 0.3, ey - ery * 0.35, erx * 0.30, erx * 0.30, WHITE, 0)
        if face in ("smug", "angry"):
            ly = ey - ery * (0.2 if face == "smug" else 0.4)
            D().rectangle([P(cx - erx * 1.5, ey - ery * 1.5), P(cx + erx * 1.5, ly)], fill=WHITE)
            D().line([P(cx - erx * 1.6, ly), P(cx + erx * 1.6, ly)], fill=INK, width=int(7 * s))
    by = ey - ery * (2.5 if face in ("surprised", "scared") else 1.9)
    for sx in (-1, 1):
        cx = sx * ex; bl = erx * 2.0
        if face == "angry":                          a, b = (cx - sx * bl, by + 24), (cx + sx * bl, by - 10)
        elif face in ("sad", "nervous", "scared"):   a, b = (cx - sx * bl, by - 18), (cx + sx * bl, by + 10)
        elif face in ("idle", "smug", "curious") and sx < 0: a, b = (cx - bl, by + 6), (cx + bl, by - 12)
        else:                                        a, b = (cx - bl, by), (cx + bl, by - 6)
        D().line([P(*a), P((a[0] + b[0]) / 2, min(a[1], b[1]) - 10), P(*b)], fill=INK, width=int(8 * s), joint="curve")
    fh = FACIAL.get(who)
    if out == "wizard": fh = "beard"
    if out == "king": fh = "goatee"
    my = hy + rr * 0.40
    if fh == "stache":
        c = sp.get("stache", (90, 60, 40))
        poly([(-R * 0.30, my - 4), (-R * 0.18, my - 24), (0, my - 16), (R * 0.18, my - 24), (R * 0.30, my - 4), (R * 0.12, my - 10), (0, my - 6), (-R * 0.12, my - 10)], c, int(4 * s))
    if fh == "goatee":
        poly([(-R * 0.12, hy + rr * 0.66), (R * 0.12, hy + rr * 0.66), (0, hy + rr * 0.98)], (90, 60, 40), int(4 * s))
    if fh == "beard":
        c = (232, 232, 234) if out == "wizard" or who in ("gramps", "capt") else (90, 60, 40)
        poly([(-rr * 0.62, hy + rr * 0.30), (rr * 0.62, hy + rr * 0.30), (rr * 0.38, hy + rr * 0.86), (0, hy + rr * (1.45 if out == "wizard" else 1.12)), (-rr * 0.38, hy + rr * 0.86)], c, int(4 * s))
    my = hy + rr * (0.52 if fh == "stache" else 0.42)
    mm_ = mouth or {"idle": "smirk", "happy": "smile", "laugh": "open", "sad": "frown", "angry": "teeth", "surprised": "o",
                    "scared": "teeth", "nervous": "wavy", "smug": "smirk", "curious": "small", "sleepy": "small", "content": "smile"}.get(face, "smirk")
    mw = R * 0.26
    if mm_ == "smirk":   D().arc([P(-mw * 0.5, my - mw * 0.6), P(mw * 0.8, my + mw * 0.15)], 25, 135, fill=INK, width=int(7 * s))
    elif mm_ == "small": D().line([P(-mw * 0.2, my), P(mw * 0.2, my)], fill=INK, width=int(7 * s))
    elif mm_ == "smile": D().arc([P(-mw * 0.7, my - mw * 0.6), P(mw * 0.7, my + mw * 0.3)], 20, 160, fill=INK, width=int(7 * s))
    elif mm_ == "frown": D().arc([P(-mw * 0.5, my), P(mw * 0.5, my + mw * 0.7)], 205, 335, fill=INK, width=int(7 * s))
    elif mm_ == "wavy":  D().line([P(-mw * 0.5 + i * mw * 0.125, my + (5 if i % 2 else -5)) for i in range(9)], fill=INK, width=int(5 * s))
    elif mm_ in ("open", "talk", "o"):
        box = {"open": (-mw * 0.8, my - mw * 0.4, mw * 0.8, my + mw * 0.8), "talk": (-mw * 0.32, my - mw * 0.18, mw * 0.32, my + mw * 0.34),
               "o": (-mw * 0.26, my - mw * 0.24, mw * 0.26, my + mw * 0.5)}[mm_]
        if mm_ == "open":
            D().chord([P(box[0], box[1]), P(box[2], box[3])], 0, 180, fill=(60, 24, 32), outline=INK, width=int(6 * s))
            yc = (box[1] + box[3]) / 2
            D().rectangle([P(box[0] + mw * 0.12, yc + 4), P(box[2] - mw * 0.12, yc + mw * 0.16)], fill=WHITE)
            D().chord([P(-mw * 0.4, my + mw * 0.3), P(mw * 0.4, my + mw * 0.85)], 180, 360, fill=(226, 100, 116))
        else:
            ell((box[0] + box[2]) / 2, (box[1] + box[3]) / 2, (box[2] - box[0]) / 2, (box[3] - box[1]) / 2, (60, 24, 32), int(6 * s))
    elif mm_ == "teeth":
        D().rounded_rectangle([P(-mw * 0.7, my - mw * 0.18), P(mw * 0.7, my + mw * 0.30)], radius=int(10 * s), fill=WHITE, outline=INK, width=int(6 * s))
        D().line([P(-mw * 0.68, my + mw * 0.06), P(mw * 0.68, my + mw * 0.06)], fill=(150, 150, 160), width=int(3 * s))
        for k in range(1, 5):
            x = -mw * 0.7 + k * mw * 0.28; D().line([P(x, my - mw * 0.16), P(x, my + mw * 0.28)], fill=(150, 150, 160), width=int(3 * s))
    if sp.get("glasses"):
        for sx in (-1, 1): ell(sx * ex, ey, erx * 2.5, erx * 2.5, None, int(6 * s))
        D().line([P(-ex + erx * 2.5, ey), P(ex - erx * 2.5, ey)], fill=INK, width=int(5 * s))
    if face in ("scared", "nervous"):
        for k in range(2 if face == "nervous" else 4):
            a = -0.9 + k * 0.45
            x, y = math.cos(a) * rr * 1.04, hy - rr * 0.3 + math.sin(a) * rr * 0.8
            ell(x, y + 12, 14, 16, (120, 190, 250), int(3 * s))
            poly([(x - 13, y + 8), (x, y - 24), (x + 13, y + 8)], (120, 190, 250), 0)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((im.width // K, im.height // K), Image.LANCZOS)
    bb = im.getbbox() or (0, 0, im.width, im.height)
    im = im.crop(bb)
    return im, (ox / K - bb[0], oy / K - bb[1])
