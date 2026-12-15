"""flatstick.py - the stickman cast (story.json: "chars": "stick"), built on the user's approved reference (Dec 14):
small round white head with 3 curvy hair strands (or a hair shape), big black oval eyes, a worried left brow,
an arched right brow and a sideways smirk; thin white neck, arms and long legs with black outlines; an
oversized tee with wide short sleeves, knee-length cuffed denim shorts with fly and pockets, chunky white
sneakers with laces and a soft ground shadow. Other outfits and historical costumes via cast "outfit"/"team".
Units: feet at y = 0, about 1180 tall. flat.py switches its geometry to these constants.
"""
import math
from PIL import Image, ImageDraw

K = 2
R = 134                         # head radius
LEG, TH, TW = 520, 365, 210     # hip height, torso height (hip -> shoulders), shoulder width
HEADY = -1045                   # head centre
TOPY = HEADY - R                # top of head
INK = (20, 20, 22)
WHITE = (252, 252, 250)
GOLD = (240, 196, 60)
DENIM, DENIM_L, DENIM_D = (74, 116, 160), (96, 140, 182), (52, 86, 124)

DEFAULT = {   # cast id -> (top garment, bottoms)
    "max": ("tee", "shorts"), "leo": ("tee", "shorts"), "mia": ("tee", "skirt"), "zoe": ("hoodie", "pants"), "nia": ("tee", "shorts"),
    "teach": ("shirt", "pants"), "dad": ("tee", "pants"), "mom": ("dress", None), "gramps": ("cardigan", "pants"), "boss": ("suit", "pants"),
    "doc": ("labcoat", "pants"), "ned": ("apron", "pants"), "gus": ("tee", "pants"), "lou": ("suit", "pants"), "ivy": ("cardigan", "skirt"),
    "mae": ("dress", None), "tim": ("hoodie", "shorts"), "pip": ("shirt", "shorts"), "capt": ("captain", "pants"),
}
TOPS = {"max": (24, 24, 26), "leo": (236, 196, 60), "tim": (226, 110, 50), "gus": (90, 140, 90), "dad": (70, 130, 90), "nia": (40, 160, 150)}
STRANDS = {"max", "leo", "pip", "teach", "tim"}
FACIAL = {"dad": "stache", "ned": "stache", "lou": "stache", "gramps": "stache", "capt": "beard"}
TEAM = {"red": (200, 52, 52), "blue": (52, 96, 200), "green": (52, 150, 90), "teal": (34, 140, 140), "purple": (120, 64, 170),
        "gold": (210, 160, 40), "orange": (230, 120, 40), "black": (36, 36, 40)}
COSTUMES = ("king", "queen", "knight", "soldier", "smith", "peasant", "merchant", "wizard", "captain")


def _dk(c, k=0.78): return tuple(int(v * k) for v in c[:3])
def _lt(c, k=0.25): return tuple(int(v + (255 - v) * k) for v in c[:3])


def _bez(pts, n=28):
    out = []
    for i in range(n + 1):
        t = i / n; q = list(pts)
        while len(q) > 1: q = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(q, q[1:])]
        out.append(q[0])
    return out


def draw_char(who, face="idle", pose="idle", blink=False, mouth=None, scale=1.0, flip=False, step=0, cast=None, outfit=None, team=None):
    sp = (cast or {}).get(who, {})
    out, bottom = DEFAULT.get(who, ("tee", "pants"))
    if outfit:
        out = outfit
        bottom = None if outfit in ("dress", "queen", "king", "wizard") else ("pants" if outfit != "tee" else bottom or "pants")
    top = TEAM.get(team) if team else TOPS.get(who, sp.get("top", (40, 40, 44)))
    s = scale * K
    cw, ch = int(900 * s), int(1560 * s)
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    st = {"d": ImageDraw.Draw(im)}
    ox, oy = cw / 2, 1440 * s
    P = lambda x, y: (ox + x * s, oy + y * s)

    def D(): return st["d"]
    def rf(): st["d"] = ImageDraw.Draw(im)

    def stroke(pts, w=7, col=INK):
        pp = [P(*q) for q in pts]
        D().line(pp, fill=col, width=max(1, int(w * s)), joint="curve")
        for q in (pp[0], pp[-1]):
            r = w * s / 2; D().ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col)

    def shape(pts, fill, w=7):
        D().polygon([P(*q) for q in pts], fill=fill)
        if w: D().line([P(*q) for q in pts] + [P(*pts[0])], fill=INK, width=max(1, int(w * s)), joint="curve")

    def path(segs):
        pts = []
        for sg in segs: pts += _bez(sg)[(1 if pts else 0):]
        return pts

    def limb(pts, wd=20):
        stroke(pts, wd + 12, INK); stroke(pts, wd, WHITE)

    def ell(cx, cy, rx, ry, fill, w=7):
        D().ellipse([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], fill=fill, outline=INK if w else None, width=max(1, int(w * s)) if w else 0)

    # ---------- ground shadow
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([P(-200, -30), P(210, 24)], fill=(0, 0, 0, 40)); im.alpha_composite(sh); rf()
    yS = -LEG - TH                       # shoulder line (-885)
    # ---------- cape behind (king / queen)
    if out in ("king", "queen"):
        cc = TEAM.get(team, (176, 30, 40) if out == "king" else (120, 60, 170))
        shape([(-110, yS + 30), (110, yS + 30), (190, -40), (-190, -40)], cc)
    # ---------- legs + sneakers
    feet = []
    for sx in (-1, 1):
        fwd = 0 if not step else (60 if (sx < 0) == (step == 1) else -50)
        lift = 0 if not step else (-16 if fwd > 0 else 0)
        hx, fx = sx * 66, sx * 72 + fwd
        limb(_bez([(hx, -LEG + 60), ((hx + fx) / 2, -LEG / 2), (fx, -95 + lift)]), 20)
        feet.append((fx, lift, sx))
    for fx, lift, sx in feet:
        b = lift; tdir = sx if not step else 1
        cx = fx
        wb, wt = (62, 88) if tdir < 0 else (34, 86)
        sole = path([[(cx - tdir * wb, b - 8), (cx - tdir * wb, b + 6), (cx, b + 6)],
                     [(cx, b + 6), (cx + tdir * wt, b + 6), (cx + tdir * wt, b - 20)],
                     [(cx + tdir * wt, b - 20), (cx + tdir * wt * 0.95, b - 58), (cx + tdir * wt * 0.45, b - 62)],
                     [(cx + tdir * wt * 0.45, b - 62), (cx + tdir * 10, b - 86), (cx - tdir * 18, b - 96)],
                     [(cx - tdir * 18, b - 96), (cx - tdir * wb * 0.9, b - 92), (cx - tdir * wb, b - 8)]])
        boot = WHITE if out not in ("knight", "soldier", "smith", "peasant", "king", "wizard", "captain") else (96, 66, 44)
        if out == "knight": boot = (170, 176, 186)
        shape(sole, boot, 6)
        stroke([(cx - tdir * wb + tdir * 4, b - 14), (cx + tdir * wt - tdir * 4, b - 14)], 5)
        if boot == WHITE:
            stroke(_bez([(cx + tdir * wt * 0.62, b - 14), (cx + tdir * wt * 0.66, b - 52), (cx + tdir * wt * 0.35, b - 58)]), 4)
            for k in range(3):
                x = cx + tdir * (6 + k * 15); y = b - 80 + k * 9
                stroke([(x - 12, y), (x + 12, y - 4)], 4)
    # ---------- bottoms
    yW = -LEG                            # waist (-520)
    if bottom == "shorts":
        for fx, lift, sx in feet:
            kx = sx * 66 + (fx - sx * 72) * 0.45
            leg = path([[(sx * 6, yW - 4), (sx * 70, yW - 10), (sx * 118, yW - 2)], [(sx * 118, yW - 2), (kx + sx * 62, yW + 120), (kx + sx * 64, -282)],
                        [(kx + sx * 64, -282), (kx, -276), (kx - sx * 58, -280)], [(kx - sx * 58, -280), (sx * 8, yW + 160), (sx * 6, yW - 4)]])
            shape(leg, DENIM)
            shape([(kx - sx * 60, -310), (kx + sx * 64, -314), (kx + sx * 66, -280), (kx - sx * 60, -276)], DENIM_L, 6)     # rolled cuff
            stroke(_bez([(kx - sx * 58, -300), (kx, -303), (kx + sx * 64, -305)]), 3, DENIM_D)
        shape([(-118, yW - 6), (118, yW - 14), (112, yW + 100), (2, yW + 130), (-112, yW + 106)], DENIM, 0)     # seat joins the legs
        stroke(_bez([(-118, yW - 6), (-116, yW + 60), (-112, yW + 106)]), 7); stroke(_bez([(118, yW - 14), (116, yW + 50), (112, yW + 100)]), 7)
        stroke(_bez([(-30, yW + 10), (-27, yW + 40), (-24, yW + 66)]), 4); stroke(_bez([(-38, yW + 14), (-35, yW + 44), (-34, yW + 64)]), 3, DENIM_D)
        stroke(_bez([(30, yW + 4), (56, yW + 30), (64, yW + 76)]), 4)
    elif bottom == "pants":
        pc = sp.get("pants", (54, 62, 84)) if out not in COSTUMES else ((110, 80, 54) if out in ("smith", "peasant") else (60, 60, 70))
        for fx, lift, sx in feet:
            leg = path([[(sx * 6, yW - 4), (sx * 70, yW - 10), (sx * 116, yW - 2)], [(sx * 116, yW - 2), (fx + sx * 50, -300), (fx + sx * 44, -100 + lift)],
                        [(fx + sx * 44, -100 + lift), (fx, -96 + lift), (fx - sx * 40, -100 + lift)], [(fx - sx * 40, -100 + lift), (sx * 10, -330), (sx * 6, yW - 4)]])
            shape(leg, pc)
            stroke(_bez([(sx * 60, yW + 120), (fx + sx * 6, -300), (fx + sx * 4, -160 + lift)]), 3, _dk(pc, 0.7))
        shape([(-116, yW - 6), (116, yW - 12), (110, yW + 90), (0, yW + 120), (-110, yW + 96)], pc, 0)
    elif bottom == "skirt":
        sc_ = sp.get("skirt", (90, 90, 150))
        shape(path([[(-112, yW - 6), (0, yW - 16), (112, yW - 6)], [(112, yW - 6), (150, -380), (170, -300)], [(170, -300), (0, -284), (-170, -300)], [(-170, -300), (-150, -380), (-112, yW - 6)]]), sc_)
        for k in (-70, 0, 70): stroke([(k * 0.6, yW + 20), (k, -300)], 3, _dk(sc_, 0.7))
    # ---------- garment
    long_garment = out in ("dress", "queen", "king", "wizard", "labcoat")
    hemY = -505 if not long_garment else (-200 if out != "labcoat" else -330)
    if out == "knight": col = (186, 192, 204)
    elif out == "smith": col = (222, 204, 176)
    elif out == "peasant": col = (160, 128, 86) if not team else top
    elif out == "captain": col = (36, 52, 96)
    elif out == "shirt": col = sp.get("top", (232, 232, 238))
    elif out == "labcoat": col = WHITE
    elif out == "wizard": col = (60, 70, 150)
    elif out == "king": col = TEAM.get(team, (200, 40, 48))
    elif out == "queen": col = TEAM.get(team, (150, 90, 200))
    else: col = top
    flare = 30 if not long_garment else 90
    body = path([[(-72, yS + 12), (-30, yS - 2), (0, yS - 4)], [(0, yS - 4), (40, yS + 4), (80, yS + 4)],
                 [(80, yS + 4), (96, yS + 30), (100, yS + 60)], [(100, yS + 60), (98, (yS + hemY) / 2), (100 + flare, hemY - 10)],
                 [(100 + flare, hemY - 10), (50, hemY + 20), (0, hemY + 18)], [(0, hemY + 18), (-60, hemY + 22), (-96 - flare, hemY + 6)],
                 [(-96 - flare, hemY + 6), (-108, (yS + hemY) / 2 + 40), (-100, yS + 90)], [(-100, yS + 90), (-92, yS + 40), (-72, yS + 12)]])
    shape(body, col)
    fc = (70, 70, 74) if sum(col) < 150 else _dk(col, 0.72)
    for seg in ([(-52, yS + 90), (-42, yS + 190), (-54, yS + 290)], [(58, yS + 60), (73, yS + 150), (68, yS + 230)], [(-22, hemY - 60), (8, hemY - 30), (48, hemY - 40)]):
        stroke(_bez(seg), 3, fc)
    if out == "king":
        shape([(-26, yS), (26, yS), (22, hemY), (-22, hemY)], WHITE, 3)
        for k in range(8): ell(0, yS + 50 + k * 60, 5, 8, INK, 0)
        D().rectangle([P(-110, -560), P(110, -536)], fill=GOLD, outline=INK, width=int(3 * s))
    if out == "labcoat":
        stroke([(0, yS + 40), (0, hemY)], 3, (170, 170, 180)); D().rectangle([P(36, yS + 90), P(78, yS + 140)], outline=(150, 150, 160), width=int(4 * s))
    if out == "wizard":
        for k in range(6): ell(-60 + k * 24, yS + 160 + (k % 2) * 120, 8, 8, (250, 220, 90), 0)
    if out == "hoodie":
        D().chord([P(-80, yS - 50), P(80, yS + 60)], 180, 360, fill=_dk(col, 0.85), outline=INK, width=int(4 * s))
        shape([(-62, yS + 220), (62, yS + 220), (74, yS + 290), (-74, yS + 290)], _dk(col, 0.9), 4)
        stroke([(-16, yS + 14), (-20, yS + 90)], 5, WHITE); stroke([(16, yS + 14), (20, yS + 90)], 5, WHITE)
    if out == "shirt":
        shape([(-32, yS - 4), (0, yS + 34), (-14, yS + 46)], WHITE, 3); shape([(32, yS - 4), (0, yS + 34), (14, yS + 46)], WHITE, 3)
        for k in range(5): ell(0, yS + 80 + k * 56, 6, 6, _dk(col, 0.6), 0)
    if out == "suit":
        shape([(-36, yS), (36, yS), (0, yS + 110)], WHITE, 3)
        shape([(-8, yS + 20), (8, yS + 20), (14, yS + 180), (0, yS + 204), (-14, yS + 180)], (200, 40, 50), 3)
        stroke([(-38, yS), (-6, yS + 160)], 5, _dk(col, 0.55)); stroke([(38, yS), (6, yS + 160)], 5, _dk(col, 0.55))
    if out == "cardigan":
        shape([(-28, yS), (28, yS), (16, hemY), (-16, hemY)], (250, 246, 236), 3)
        for k in range(5): ell(24, yS + 60 + k * 60, 7, 7, _dk(col, 0.6), 0)
    if out in ("apron", "smith"):
        ac = WHITE if out == "apron" else (120, 76, 44)
        shape([(-66, yS + 60), (66, yS + 60), (90, hemY + 40), (-90, hemY + 40)], ac, 4)
        stroke([(-66, yS + 60), (-22, yS)], 8, ac); stroke([(66, yS + 60), (22, yS)], 8, ac)
    if out == "peasant": stroke([(-104, -560), (104, -560)], 10, (210, 180, 120))
    if out == "knight":
        for yy in (yS + 90, yS + 170, yS + 250): stroke([(-90, yy), (90, yy)], 4, (140, 146, 160))
        shape([(-66, yS + 24), (66, yS + 24), (0, yS + 130)], TEAM.get(team, (200, 52, 52)), 3)
    if out == "soldier": D().rectangle([P(-104, -580), P(104, -556)], fill=(110, 76, 44), outline=INK, width=int(3 * s))
    if out == "captain":
        for k in range(5): ell(0, yS + 60 + k * 56, 8, 8, GOLD, 2)
    if out == "merchant":
        shape([(-100, yS + 60), (-20, yS + 10), (-22, hemY), (-110, hemY)], (120, 40, 50), 3)
        shape([(100, yS + 60), (20, yS + 10), (22, hemY), (110, hemY)], (120, 40, 50), 3)
    stroke(_bez([(-28, yS + 2), (4, yS + 26), (40, yS + 4)]), 5)          # collar
    # ---------- arms (in front of the body edge) + sleeves
    long_sleeve = out in ("hoodie", "suit", "cardigan", "labcoat", "knight", "king", "queen", "wizard", "captain", "shirt", "merchant")
    poses = {"idle": ("pocket", "pocket"), "point": ("pocket", "out"), "armsup": ("up", "up"), "cheer": ("up", "up"),
             "hips": ("hip", "hip"), "shrug": ("shrug", "shrug"), "wave": ("down", "up"), "hold": ("front", "front"),
             "think": ("down", "front"),
             "aim": ("draw", "out"), "sip": ("down", "mouth")}
    arms = poses.get(pose, ("down", "down"))
    if pose == "idle" and (bottom not in ("shorts", "pants") or long_garment): arms = ("down", "down")
    for sx, kind in zip((-1, 1), arms):
        S = (sx * 92, yS + 44)
        E, Hn = {"pocket": ((sx * 116, -690), (sx * 108, -500)), "down": ((sx * 118, -690), (sx * 124, -535)),
                 "out": ((sx * 225, -815), (sx * 345, -840)), "up": ((sx * 160, -985), (sx * 192, -1135)),
                 "hip": ((sx * 205, -705), (sx * 108, -600)), "shrug": ((sx * 175, -700), (sx * 265, -820)),
                 "front": ((sx * 132, -690), (-sx * 26, -660)),
                 "draw": ((-250, -830), (10, -838)), "mouth": ((185, -760), (74, -920))}[kind]
        pts = _bez([S, E, Hn], 16) if kind not in ("pocket", "down") else _bez([S, E, Hn], 16)
        if long_sleeve:
            stroke(pts, 54, INK); stroke(pts, 41, col)
        else:
            limb(pts, 18)
            # wide, flared short sleeve hanging from the shoulder along the upper arm (oversized tee)
            a = (S[0] - sx * 10, S[1] - 40); fr_ = 0.80 if kind in ("pocket", "down") else 0.55
            m_ = (S[0] + (E[0] - S[0]) * fr_, S[1] + (E[1] - S[1]) * fr_)
            ang = math.atan2(m_[1] - a[1], m_[0] - a[0]); nx, ny = -math.sin(ang), math.cos(ang)
            sl = [(a[0] + nx * 30, a[1] + ny * 30), (a[0] - nx * 30, a[1] - ny * 30),
                  (m_[0] - nx * 44, m_[1] - ny * 44), (m_[0] + nx * 44, m_[1] + ny * 44)]
            shape(sl, col, 0)
            D().line([P(*sl[1]), P(*sl[2])], fill=INK, width=int(6 * s)); D().line([P(*sl[3]), P(*sl[0])], fill=INK, width=int(6 * s))
            stroke([sl[2], sl[3]], 5, (90, 90, 96) if sum(col) < 150 else _dk(col, 0.6))
        if kind != "pocket":
            ell(Hn[0], Hn[1], 17, 17, WHITE, 5)
    # ---------- neck + head
    limb(_bez([(4, HEADY + R - 4), (8, HEADY + R + 14), (10, yS + 8)]), 16)
    hy = HEADY; rr = R
    hair, hc = sp.get("hair", "bald"), sp.get("hc", INK)
    hat = {"king": "crown", "queen": "tiara", "knight": "helmet", "soldier": "helm", "wizard": "wizhat", "captain": "capthat",
           "smith": "bandana", "merchant": "beret"}.get(out)
    if hair == "captain" and not hat: hat = "capthat"
    if hair == "long" and hat not in ("helmet", "helm"):
        D().rounded_rectangle([P(-rr * 1.10, hy - rr * 0.55), P(rr * 1.10, hy + rr * 1.05)], radius=int(rr * 0.45 * s), fill=hc, outline=INK, width=int(7 * s))
    if hair == "pony" and not hat: ell(rr * 1.04, hy - rr * 0.05, rr * 0.26, rr * 0.48, hc)
    if hair == "bun" and not hat: ell(0, hy - rr * 1.12, rr * 0.32, rr * 0.26, hc)
    if hair == "puffs" and not hat:
        for sx in (-1, 1): ell(sx * rr * 0.96, hy - rr * 0.62, rr * 0.36, rr * 0.36, hc)
    if not hat and (who in STRANDS or (hair == "bald" and who in ("dad", "ned"))):
        hcol = INK if who != "pip" else (190, 150, 60)
        n_ = 3 if who in STRANDS else 2
        strands = [[(-30, -127), (-42, -159), (-70, -167)], [(-15, -131), (-22, -175), (-38, -203)], [(2, -131), (12, -159), (10, -183)]]
        for sgm in strands[:n_] if n_ == 3 else strands[1:]:
            stroke(_bez([(x, hy + y + R - 134 + 0) for x, y in sgm]), 6, hcol)
    ell(0, hy, rr, rr, WHITE, 7)
    if not hat:
        if hair in ("bowl", "bob", "long", "pony", "bun", "puffs", "flat") and who not in STRANDS:
            frac = {"bowl": 0.42, "bob": 0.40, "long": 0.46, "pony": 0.52, "bun": 0.58, "puffs": 0.52, "flat": 0.58}[hair]
            mm = Image.new("L", im.size, 0); dd = ImageDraw.Draw(mm)
            dd.ellipse([P(-rr, hy - rr), P(rr, hy + rr)], fill=255)
            dd.rectangle([0, P(0, hy - rr * frac)[1], im.width, im.height], fill=0)
            dd.polygon([P(-rr * 0.1, hy - rr * frac), P(rr, hy - rr * frac), P(rr, hy - rr * (frac + 0.26))], fill=0)
            im.paste(Image.new("RGBA", im.size, tuple(hc[:3]) + (255,)), (0, 0), mm); rf()
            ell(0, hy, rr, rr, None, 7)
            if hair == "bob":
                for sx in (-1, 1):
                    D().rounded_rectangle([P(sx * rr * 0.86 - rr * 0.2, hy - rr * 0.48), P(sx * rr * 0.86 + rr * 0.2, hy + rr * 0.45)],
                                          radius=int(rr * 0.16 * s), fill=hc, outline=INK, width=int(7 * s))
        elif hair == "cap":
            D().chord([P(-rr * 1.02, hy - rr * 1.06), P(rr * 1.02, hy + rr * 0.4)], 180, 360, fill=hc, outline=INK, width=int(7 * s))
            D().rounded_rectangle([P(-rr * 0.1, hy - rr * 0.40), P(rr * 1.5, hy - rr * 0.27)], radius=int(12 * s), fill=_dk(hc, 0.85), outline=INK, width=int(7 * s))
        elif hair == "flatcap":
            D().chord([P(-rr * 1.05, hy - rr * 1.04), P(rr * 1.05, hy + rr * 0.2)], 180, 360, fill=hc, outline=INK, width=int(7 * s))
            D().rounded_rectangle([P(-rr * 1.1, hy - rr * 0.48), P(rr * 1.3, hy - rr * 0.36)], radius=int(10 * s), fill=_dk(hc), outline=INK, width=int(7 * s))
        elif hair == "tophat":
            D().rounded_rectangle([P(-rr * 0.6, hy - rr * 1.95), P(rr * 0.6, hy - rr * 0.84)], radius=int(8 * s), fill=hc, outline=INK, width=int(7 * s))
            D().rectangle([P(-rr * 0.6, hy - rr * 1.08), P(rr * 0.6, hy - rr * 0.94)], fill=(200, 40, 50))
            D().rounded_rectangle([P(-rr * 1.0, hy - rr * 0.94), P(rr * 1.0, hy - rr * 0.80)], radius=int(10 * s), fill=hc, outline=INK, width=int(7 * s))
    if hat == "crown":
        pts = [(-rr * 0.62, hy - rr * 0.80)]
        for k in range(5):
            x0 = -rr * 0.62 + k * rr * 0.31
            pts += [(x0 + rr * 0.155, hy - rr * 1.34), (x0 + rr * 0.31, hy - rr * 1.02 if k < 4 else hy - rr * 0.80)]
        pts += [(rr * 0.62, hy - rr * 0.72), (-rr * 0.62, hy - rr * 0.72)]
        shape(pts, GOLD, 5)
        for k in range(3): ell(-rr * 0.3 + k * rr * 0.3, hy - rr * 0.86, 9, 9, (200, 40, 60) if k != 1 else (60, 120, 220), 3)
    elif hat == "tiara":
        shape([(-rr * 0.5, hy - rr * 0.88), (-rr * 0.25, hy - rr * 1.08), (0, hy - rr * 1.22), (rr * 0.25, hy - rr * 1.08), (rr * 0.5, hy - rr * 0.88)], GOLD, 5)
    elif hat in ("helmet", "helm"):
        hcol = (180, 186, 198)
        D().chord([P(-rr * 1.06, hy - rr * 1.12), P(rr * 1.06, hy + rr * 0.6)], 180, 360, fill=hcol, outline=INK, width=int(7 * s))
        D().rectangle([P(-rr * 1.06, hy - rr * 0.30), P(rr * 1.06, hy - rr * 0.18)], fill=_dk(hcol, 0.8), outline=INK, width=int(4 * s))
        if hat == "helmet":
            D().rectangle([P(-9, hy - rr * 0.3), P(9, hy + rr * 0.15)], fill=hcol, outline=INK, width=int(4 * s))
            ell(0, hy - rr * 1.22, rr * 0.16, rr * 0.22, TEAM.get(team, (200, 52, 52)), 4)
    elif hat == "wizhat":
        shape([(-rr * 1.1, hy - rr * 0.72), (rr * 1.1, hy - rr * 0.72), (rr * 0.2, hy - rr * 2.3)], (60, 70, 150), 6)
        ell(rr * 0.2, hy - rr * 2.3, 11, 11, GOLD, 3)
    elif hat == "capthat":
        D().rounded_rectangle([P(-rr * 0.95, hy - rr * 1.3), P(rr * 0.95, hy - rr * 0.72)], radius=int(30 * s), fill=WHITE, outline=INK, width=int(7 * s))
        D().rectangle([P(-rr * 0.95, hy - rr * 0.9), P(rr * 0.95, hy - rr * 0.72)], fill=(30, 40, 80))
        D().chord([P(-rr * 0.9, hy - rr * 0.84), P(rr * 0.9, hy - rr * 0.46)], 0, 180, fill=INK)
    elif hat == "bandana":
        D().chord([P(-rr * 1.02, hy - rr * 1.04), P(rr * 1.02, hy + rr * 0.1)], 180, 360, fill=(190, 50, 50), outline=INK, width=int(7 * s))
    elif hat == "beret":
        ell(-rr * 0.1, hy - rr * 0.92, rr * 0.85, rr * 0.30, (90, 40, 60))
    # ---------- face (offsets from the reference, the face looks a little to the right)
    fxo = 0
    EL, ER = (-49 + fxo, 1), (43 + fxo, -11)       # eye centres relative to head centre
    erx, ery = 17, 28
    closed = blink or face in ("sleepy",)
    happy_closed = face in ("laugh", "content")
    eye_k = {"surprised": 1.25, "scared": 0.75}.get(face, 1.0)
    gaze = 5 if face == "curious" else 0
    for (ex_, ey_) in (EL, ER):
        cx, cy = ex_, hy + ey_
        if closed: stroke([(cx - 20, cy + 6), (cx + 20, cy + 6)], 7); continue
        if happy_closed: stroke(_bez([(cx - 22, cy + 10), (cx, cy - 14), (cx + 22, cy + 10)]), 7); continue
        if face in ("surprised", "scared"): ell(cx, cy, erx * 2.0, ery * 1.45, WHITE, 5)
        ell(cx + gaze, cy, erx * eye_k, ery * eye_k, INK, 0)
        if face in ("smug", "angry"):
            ly = cy - ery * (0.15 if face == "smug" else 0.35)
            D().rectangle([P(cx - erx * 1.5, min(ly - 1, max(cy - ery * 1.4, hy - rr * (0.14 if hat else 0.25)) if hat in ("helmet", "helm") or (hair == "cap" and not hat) else cy - ery * 1.4)), P(cx + erx * 1.5, ly)], fill=WHITE)
            stroke([(cx - erx * 1.4, ly), (cx + erx * 1.4, ly)], 6)
        if sp.get("glasses"):
            ell(cx, cy, 36, 36, None, 5)
    if sp.get("glasses"): stroke([(EL[0] + 36, hy + EL[1]), (ER[0] - 36, hy + ER[1])], 5)
    # brows
    BL = {"idle": [(-90, -17), (-68, -41), (-26, -43)], "worry": [(-92, -30), (-62, -52), (-26, -48)], "flat": [(-88, -50), (-60, -58), (-28, -54)],
          "angry": [(-90, -70), (-58, -60), (-22, -40)], "up": [(-90, -70), (-60, -92), (-28, -82)]}
    BR = {"idle": [(16, -50), (38, -67), (66, -57)], "worry": [(12, -62), (40, -66), (68, -44)], "flat": [(14, -66), (40, -72), (68, -66)],
          "angry": [(10, -52), (40, -70), (70, -82)], "up": [(14, -88), (40, -106), (68, -96)]}
    bset = {"idle": ("idle", "idle"), "happy": ("up", "idle"), "laugh": ("up", "up"), "content": ("flat", "idle"), "smug": ("flat", "up"),
            "curious": ("flat", "up"), "surprised": ("up", "up"), "scared": ("worry", "worry"), "nervous": ("worry", "worry"),
            "sad": ("worry", "worry"), "angry": ("angry", "angry"), "sleepy": ("flat", "flat")}.get(face, ("idle", "idle"))
    stroke(_bez([(x, hy + y) for x, y in BL[bset[0]]]), 6); stroke(_bez([(x, hy + y) for x, y in BR[bset[1]]]), 6)
    # facial hair
    fh = FACIAL.get(who)
    if out == "wizard": fh = "beard"
    if out == "king": fh = "goatee"
    if fh == "stache":
        c = sp.get("stache", (90, 60, 40)); my_ = hy + 52
        if who == "ned" and out == "knight":    # the General: a huge curled moustache
            shape([(-112, my_ - 34), (-84, my_ - 8), (-40, my_ - 26), (2, my_ - 14), (44, my_ - 26), (88, my_ - 8), (116, my_ - 34), (104, my_ + 14), (48, my_ + 22), (2, my_ + 6), (-44, my_ + 22), (-100, my_ + 14)], c, 5)
        else:
            shape([(-46, my_), (-26, my_ - 18), (2, my_ - 12), (30, my_ - 18), (50, my_), (24, my_ - 4), (2, my_ - 2), (-22, my_ - 4)], c, 4)
    if fh == "goatee": shape([(0, hy + 104), (28, hy + 104), (14, hy + 140)], (90, 60, 40), 4)
    if fh == "beard":
        c = (232, 232, 234) if out == "wizard" or who in ("gramps", "capt") else (90, 60, 40)
        shape([(-90, hy + 40), (92, hy + 40), (60, hy + 120), (2, hy + (200 if out == "wizard" else 160)), (-56, hy + 120)], c, 4)
    # mouth
    mm_ = mouth or {"idle": "smirk", "happy": "smile", "laugh": "open", "sad": "frown", "angry": "teeth", "surprised": "o",
                    "scared": "teeth", "nervous": "wavy", "smug": "smirk", "curious": "small", "sleepy": "small", "content": "smile"}.get(face, "smirk")
    my = hy + (86 if fh != "stache" else 92)
    if mm_ == "smirk":
        stroke(_bez([(-12, hy + 81), (32, hy + 85), (68, hy + 43)]), 6); stroke([(64, hy + 41), (74, hy + 35)], 5)
    elif mm_ == "small": stroke([(4, my - 8), (34, my - 8)], 6)
    elif mm_ == "smile": stroke(_bez([(-30, my - 26), (10, my + 10), (56, my - 30)]), 6)
    elif mm_ == "frown": stroke(_bez([(-20, my), (12, my - 26), (46, my)]), 6)
    elif mm_ == "wavy": stroke([(-24 + i * 8, my - 10 + (5 if i % 2 else -5)) for i in range(9)], 4)
    elif mm_ == "open":
        shape(path([[(-34, my - 30), (12, my - 26), (60, my - 34)], [(60, my - 34), (52, my + 26), (12, my + 30)], [(12, my + 30), (-28, my + 24), (-34, my - 30)]]), (60, 24, 32), 6)
        D().rectangle([P(-26, my - 26), P(52, my - 16)], fill=WHITE)
        D().chord([P(-12, my), P(40, my + 30)], 180, 360, fill=(226, 100, 116))
    elif mm_ in ("talk", "o"):
        w_, h_ = (16, 13) if mm_ == "talk" else (12, 18)
        ell(14, my - 6, w_, h_, (60, 24, 32), 5)
    elif mm_ == "teeth":
        D().rounded_rectangle([P(-26, my - 24), P(56, my + 6)], radius=int(8 * s), fill=WHITE, outline=INK, width=int(5 * s))
        stroke([(-24, my - 9), (54, my - 9)], 3, (150, 150, 160))
        for k in range(1, 5): stroke([(-26 + k * 16, my - 22), (-26 + k * 16, my + 4)], 3, (150, 150, 160))
    if face in ("scared", "nervous"):
        for k in range(2 if face == "nervous" else 4):
            a = -0.9 + k * 0.45
            x, y = math.cos(a) * rr * 1.05, hy - rr * 0.3 + math.sin(a) * rr * 0.8
            ell(x, y + 10, 10, 12, (120, 190, 250), 3)
            D().polygon([P(x - 9, y + 6), P(x, y - 18), P(x + 9, y + 6)], fill=(120, 190, 250))
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((im.width // K, im.height // K), Image.LANCZOS)
    bb = im.getbbox() or (0, 0, im.width, im.height)
    im = im.crop(bb)
    return im, (ox / K - bb[0], oy / K - bb[1])
