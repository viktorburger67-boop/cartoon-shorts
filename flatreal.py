"""flatreal.py - more realistic character style for flat.py (story.json: "chars": "real").

Same cast ids, faces, poses and walking steps as the classic stick-figure style, but with human
proportions (head about 1/4 of the height), skin tones, ears, necks, noses, coloured irises, shaped
brows, lips, hands, sleeves, trousers, shoes, hair volumes and soft cel shading. All original designs.
"""
import math
from PIL import Image, ImageDraw

INK = (34, 30, 36)
K = 2
R = 118                         # head radius (x); the head is a slightly tall oval
LEG, TH, TW = 330, 300, 214     # hip height, torso height, shoulder width
NECK = 44
HEADY = -LEG - TH - NECK - R * 0.98     # head centre (feet at y = 0)
TOPY = HEADY - R * 1.12                 # top of head (without hats)

SKIN = {"max": (247, 214, 186), "leo": (198, 140, 98), "mia": (250, 222, 200), "zoe": (236, 198, 160), "nia": (124, 82, 58),
        "teach": (242, 206, 176), "dad": (222, 172, 132), "mom": (248, 216, 190), "gramps": (240, 204, 180), "boss": (206, 160, 120),
        "doc": (110, 74, 54), "ned": (240, 190, 160), "gus": (214, 166, 122), "lou": (246, 214, 190), "ivy": (244, 214, 196),
        "mae": (238, 206, 170), "tim": (150, 100, 70), "pip": (250, 224, 204), "capt": (220, 170, 130)}
IRIS = {"max": (92, 140, 200), "mia": (80, 150, 110), "zoe": (90, 60, 40), "nia": (70, 44, 30), "leo": (80, 52, 34), "pip": (90, 150, 210),
        "lou": (60, 110, 80), "ivy": (100, 130, 170), "mom": (110, 80, 50)}
SIDE_HAIR = {"dad": (92, 62, 40), "ned": (120, 84, 56)}


def _dk(c, k=0.80): return tuple(int(v * k) for v in c[:3])
def _lt(c, k=0.22): return tuple(int(v + (255 - v) * k) for v in c[:3])


def draw_char(who, face="idle", pose="idle", blink=False, mouth=None, scale=1.0, flip=False, step=0, cast=None):
    sp = (cast or {}).get(who, {})
    skin = SKIN.get(who, (240, 205, 175)); skin_d = _dk(skin, 0.84)
    s = scale * K
    cw, ch = int(1150 * s), int(1420 * s)
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = cw / 2, 1230 * s
    P = lambda x, y: (ox + x * s, oy + y * s)
    w = max(2, int(6.5 * s))

    def ell(cx, cy, rx, ry, fill, ow=w, outline=INK):
        d.ellipse([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], fill=fill, outline=outline if ow else None, width=ow)

    def poly(pts, fill, ow=w):
        d.polygon([P(*p) for p in pts], fill=fill, outline=INK if ow else None, width=ow)

    def limb(pts, col, wd, ow=True):
        pp = [P(*p) for p in pts]
        if ow:
            d.line(pp, fill=INK, width=int((wd + 13) * s), joint="curve")
            for p in pp: r = (wd + 13) * s / 2; d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=INK)
        d.line(pp, fill=col, width=int(wd * s), joint="curve")
        for p in pp: r = wd * s / 2; d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)

    def clip_paste(shape_fn, color, cut_fn=None):
        nonlocal d
        m = Image.new("L", im.size, 0); md = ImageDraw.Draw(m); shape_fn(md)
        if cut_fn: cut_fn(md)
        im.paste(Image.new("RGBA", im.size, tuple(color[:3]) + (255,)), (0, 0), m)
        d = ImageDraw.Draw(im)

    top = sp.get("top", (90, 140, 220)); pants = sp.get("pants", (58, 74, 120))
    shoe = (52, 44, 44)
    # ---------------- legs
    hip_y = -LEG
    for sx in (-1, 1):
        fwd = 0 if not step else (52 if (sx < 0) == (step == 1) else -40)
        lift = 0 if not step else (-14 if fwd > 0 else 0)
        hx, fx = sx * 46, (sx * 34 + fwd) if step else sx * 50
        kx = (hx + fx) / 2 + (8 if step and fwd > 0 else 0)
        if sp.get("skirt"):
            limb([(hx * 0.8, hip_y + 60), (kx, -LEG / 2), (fx, -30 + lift)], skin, 34)
        else:
            limb([(hx, hip_y), (kx, -LEG / 2), (fx, -34 + lift)], pants, 64)
        # shoe
        tx = fx + (30 if not flip else 30) * (1 if step or sx > 0 else 1)
        d.rounded_rectangle([P(fx - 34, -40 + lift), P(fx + 50, 4 + lift)], radius=int(20 * s), fill=shoe, outline=INK, width=w)
        d.line([P(fx - 26, -8 + lift), P(fx + 42, -8 + lift)], fill=_lt(shoe, 0.25), width=int(5 * s))
    # ---------------- torso
    sh_y = -LEG - TH
    tw2, ww2 = TW / 2, TW / 2 - 22
    torso = [(-tw2, sh_y + 26), (-tw2 + 26, sh_y), (tw2 - 26, sh_y), (tw2, sh_y + 26), (ww2 + 4, hip_y + 16), (-ww2 - 4, hip_y + 16)]
    if sp.get("skirt"):
        poly([(-ww2, hip_y - 30), (ww2, hip_y - 30), (ww2 + 46, hip_y + 110), (-ww2 - 46, hip_y + 110)], sp["skirt"])
    elif True:
        poly([(-ww2 - 4, hip_y - 20), (ww2 + 4, hip_y - 20), (ww2 + 10, hip_y + 30), (-ww2 - 10, hip_y + 30)], pants)
    poly(torso, top)
    # cel shading on the right side of the shirt
    poly([(tw2 * 0.35, sh_y + 4), (tw2 - 26, sh_y + 2), (tw2 - 2, sh_y + 28), (ww2 + 2, hip_y + 14), (ww2 * 0.45, hip_y + 14)], _dk(top, 0.86), 0)
    if not sp.get("skirt"):
        d.line([P(-ww2 - 2, hip_y + 4), P(ww2 + 2, hip_y + 4)], fill=INK, width=int(5 * s))
    # neck
    d.rectangle([P(-26, sh_y - NECK - 6), P(26, sh_y + 8)], fill=skin_d, outline=INK, width=w)
    # collar / neckline
    if sp.get("coat"):
        poly([(-tw2 + 26, sh_y), (-14, sh_y), (-ww2 + 40, hip_y + 16), (-ww2 - 4, hip_y + 16), (-tw2, sh_y + 26)], (250, 250, 250))
        poly([(tw2 - 26, sh_y), (14, sh_y), (ww2 - 40, hip_y + 16), (ww2 + 4, hip_y + 16), (tw2, sh_y + 26)], (236, 236, 240))
    if sp.get("collar") or sp.get("tie"):
        poly([(-30, sh_y - 2), (30, sh_y - 2), (0, sh_y + 46)], (250, 250, 250), int(4 * s))
    else:
        d.chord([P(-34, sh_y - 22), P(34, sh_y + 26)], 0, 180, fill=skin_d, outline=INK, width=int(5 * s))
    if sp.get("tie"):
        tc = sp["tie"]
        poly([(-12, sh_y + 4), (12, sh_y + 4), (8, sh_y + 24), (-8, sh_y + 24)], tc, int(4 * s))
        poly([(-8, sh_y + 24), (8, sh_y + 24), (18, sh_y + 160), (0, sh_y + 186), (-18, sh_y + 160)], tc, int(4 * s))
    if sp.get("bow"):
        c = sp["bow"]; y = sh_y + 10
        poly([(0, y), (-36, y - 18), (-36, y + 18)], c, int(4 * s)); poly([(0, y), (36, y - 18), (36, y + 18)], c, int(4 * s))
    # ---------------- arms
    a_y = sh_y + 30

    def arm(side, kind):
        sx = -1 if side == "l" else 1
        x0 = sx * (tw2 - 14)
        if kind == "down":   pts = [(x0, a_y), (x0 + sx * 30, a_y + 130), (x0 + sx * 34, a_y + 250)]
        elif kind == "out":  pts = [(x0, a_y), (x0 + sx * 130, a_y + 20), (x0 + sx * 250, a_y + 10)]
        elif kind == "up":   pts = [(x0, a_y), (x0 + sx * 80, a_y - 110), (x0 + sx * 110, a_y - 235)]
        elif kind == "hip":  pts = [(x0, a_y), (x0 + sx * 90, a_y + 110), (x0 - sx * 18, hip_y - 20)]
        elif kind == "shrug": pts = [(x0, a_y), (x0 + sx * 80, a_y + 110), (x0 + sx * 160, a_y + 20)]
        elif kind == "front": pts = [(x0, a_y), (x0 + sx * 34, a_y + 130), (x0 - sx * 70, a_y + 150)]
        else:                pts = [(x0, a_y), (x0 + sx * 30, a_y + 130), (x0 + sx * 34, a_y + 250)]
        col = (250, 250, 250) if sp.get("coat") else top
        limb(pts, col, 44)
        hx, hy = pts[-1]
        ell(hx, hy, 25, 28, skin, int(5 * s))
        ell(hx - sx * 16, hy - 12, 10, 14, skin, int(4 * s))     # thumb

    arms = {"idle": ("down", "down"), "point": ("down", "out"), "armsup": ("up", "up"), "cheer": ("up", "up"),
            "hips": ("hip", "hip"), "shrug": ("shrug", "shrug"), "wave": ("down", "up"), "hold": ("front", "front"),
            "think": ("down", "front")}.get(pose, ("down", "down"))
    for side, kind in zip("lr", arms): arm(side, kind)
    # ---------------- head
    hy = HEADY; rx, ry = R * 0.92, R * 1.08
    hair, hc = sp.get("hair", "bald"), sp.get("hc", (60, 44, 36))
    if hair == "long":
        d.rounded_rectangle([P(-rx * 1.18, hy - ry * 0.7), P(rx * 1.18, hy + ry * 1.25)], radius=int(R * 0.55 * s), fill=hc, outline=INK, width=w)
    if hair == "pony":
        ell(rx * 1.05, hy + ry * 0.15, R * 0.30, R * 0.62, hc)
    if hair == "bun":
        ell(0, hy - ry * 1.08, R * 0.40, R * 0.32, hc)
    if hair == "puffs":
        for sx in (-1, 1): ell(sx * rx * 1.0, hy - ry * 0.70, R * 0.46, R * 0.46, hc)
    for sx in (-1, 1):                     # ears
        ell(sx * rx * 0.98, hy + ry * 0.08, R * 0.16, R * 0.24, skin, int(5 * s))
        ell(sx * rx * 0.98, hy + ry * 0.08, R * 0.07, R * 0.12, skin_d, 0)
    ell(0, hy, rx, ry, skin)
    # cel shade (right side of the face)
    clip_paste(lambda md: md.ellipse([P(-rx + 4, hy - ry + 4), P(rx - 4, hy + ry - 4)], fill=255), _dk(skin, 0.91),
               lambda md: md.ellipse([P(-rx - 30, hy - ry - 10), P(rx - 34, hy + ry + 10)], fill=0))
    if hair == "bald" and who in SIDE_HAIR:     # a little hair above the ears
        for sx in (-1, 1):
            d.rounded_rectangle([P(sx * rx * 0.90 - R * 0.10, hy - ry * 0.42), P(sx * rx * 0.90 + R * 0.10, hy - ry * 0.02)],
                                radius=int(R * 0.08 * s), fill=SIDE_HAIR[who], outline=INK, width=int(4 * s))
    if hair in ("bowl", "pony", "bun", "puffs", "flat", "cap", "flatcap"):     # sideburns
        fr_ = {"bowl": 0.38, "pony": 0.50, "bun": 0.58, "puffs": 0.52, "flat": 0.62, "cap": 0.30, "flatcap": 0.48}[hair]
        for sx in (-1, 1):
            d.rounded_rectangle([P(sx * rx * 0.86 - R * 0.13, hy - ry * (fr_ + 0.25)), P(sx * rx * 0.86 + R * 0.13, hy - ry * 0.02)],
                                radius=int(R * 0.1 * s), fill=hc, outline=INK, width=int(5 * s))
    # ---------------- hair on top / hats
    def cap_shape(bottom_frac, extra=1.06):
        top_box = [P(-rx * extra, hy - ry * 1.12), P(rx * extra, hy + ry * 0.95)]
        yb = P(0, hy - ry * bottom_frac)[1]
        clip_paste(lambda md: md.ellipse(top_box, fill=255), hc, lambda md: md.rectangle([0, yb, im.width, im.height], fill=0))
        dd = ImageDraw.Draw(im)
        cx_, cy_ = ox, (top_box[0][1] + top_box[1][1]) / 2; rxx, ryy = (top_box[1][0] - top_box[0][0]) / 2, (top_box[1][1] - top_box[0][1]) / 2
        dy = max(-1, min(1, (yb - cy_) / ryy)); a = math.degrees(math.asin(dy))
        dd.arc(top_box, 180 - a, 360 + a, fill=INK, width=w)
        half = rxx * math.sqrt(max(0, 1 - dy * dy))
        return dd, yb, half

    if hair in ("bowl", "bob", "long", "pony", "bun", "puffs", "flat"):
        frac = {"bowl": 0.38, "bob": 0.42, "long": 0.46, "pony": 0.50, "bun": 0.58, "puffs": 0.52, "flat": 0.62}[hair]
        d, yb, half = cap_shape(frac)
        # fringe: a soft zig-zag edge for bowl/bob, a side part for the others
        if hair in ("bowl", "bob"):
            n = 7; pts = []
            for k in range(n + 1):
                xx = ox - half + 2 * half * k / n
                pts.append((xx, yb + (16 * s if k % 2 else 0)))
            d.polygon([(ox - half, yb - 2)] + pts + [(ox + half, yb - 2)], fill=hc)
            d.line(pts, fill=INK, width=int(5 * s))
        else:
            d.line([(ox - half, yb), (ox + half, yb)], fill=INK, width=w)
            d.line([P(-rx * 0.25, hy - ry * 1.08), P(-rx * 0.38, hy - ry * frac)], fill=_dk(hc, 0.7), width=int(5 * s))
        d.arc([P(-rx * 0.75, hy - ry * 1.02), P(rx * 0.35, hy - ry * 0.40)], 200, 290, fill=_lt(hc, 0.35), width=int(9 * s))
        if hair in ("bob",):
            for sx in (-1, 1):
                d.rounded_rectangle([P(sx * rx * 0.86 - R * 0.24, hy - ry * 0.5), P(sx * rx * 0.86 + R * 0.24, hy + ry * 0.62)],
                                    radius=int(R * 0.2 * s), fill=hc, outline=INK, width=w)
        if hair in ("long",):
            for sx in (-1, 1):
                d.rounded_rectangle([P(sx * rx * 0.92 - R * 0.20, hy - ry * 0.55), P(sx * rx * 0.92 + R * 0.20, hy + ry * 0.70)],
                                    radius=int(R * 0.2 * s), fill=hc, outline=INK, width=w)
    elif hair == "cap":
        d, yb, half = cap_shape(0.30, 1.08)
        d.rounded_rectangle([P(-rx * 0.15, hy - ry * 0.36), P(rx * 1.55, hy - ry * 0.22)], radius=int(12 * s), fill=_dk(hc, 0.85), outline=INK, width=w)
        ell(0, hy - ry * 1.06, 12, 8, _dk(hc, 0.7), int(3 * s))
    elif hair == "flatcap":
        d, yb, half = cap_shape(0.48, 1.10)
        d.rounded_rectangle([P(-rx * 1.12, hy - ry * 0.56), P(rx * 1.30, hy - ry * 0.42)], radius=int(10 * s), fill=_dk(hc), outline=INK, width=w)
    elif hair == "tophat":
        d.rounded_rectangle([P(-R * 0.66, hy - ry * 2.05), P(R * 0.66, hy - ry * 0.84)], radius=int(8 * s), fill=hc, outline=INK, width=w)
        d.rectangle([P(-R * 0.66, hy - ry * 1.10), P(R * 0.66, hy - ry * 0.94)], fill=(200, 40, 50), outline=INK, width=int(4 * s))
        d.rounded_rectangle([P(-R * 1.08, hy - ry * 0.94), P(R * 1.08, hy - ry * 0.80)], radius=int(10 * s), fill=hc, outline=INK, width=w)
    elif hair == "captain":
        d.rounded_rectangle([P(-R * 0.98, hy - ry * 1.36), P(R * 0.98, hy - ry * 0.74)], radius=int(40 * s), fill=hc, outline=INK, width=w)
        d.rectangle([P(-R * 0.98, hy - ry * 0.92), P(R * 0.98, hy - ry * 0.74)], fill=(30, 40, 80), outline=INK, width=int(4 * s))
        d.chord([P(-R * 0.95, hy - ry * 0.86), P(R * 0.95, hy - ry * 0.46)], 0, 180, fill=INK)
        ell(0, hy - ry * 1.08, 16, 16, (230, 190, 60), int(3 * s))
    # ---------------- face
    ex, ey = rx * 0.40, hy + ry * 0.02
    ew, eh = R * 0.19, R * 0.14
    iris = IRIS.get(who, (96, 66, 44))
    closed = blink or face in ("sleepy", "content")
    gaze = R * 0.05 if face == "curious" else 0
    for sx in (-1, 1):
        cx = sx * ex
        if closed:
            d.arc([P(cx - ew, ey - eh), P(cx + ew, ey + eh * 1.1)], 200, 340, fill=INK, width=int(6 * s))
            continue
        big = 1.22 if face in ("surprised", "scared") else 1.0
        ell(cx, ey, ew * big, eh * big * 1.05, (255, 255, 255), int(5 * s))
        ir = eh * (0.78 if big == 1 else 0.62)
        ell(cx + gaze, ey + eh * 0.05, ir, ir, iris, 0)
        ell(cx + gaze, ey + eh * 0.05, ir * 0.48, ir * 0.48, (20, 16, 20), 0)
        ell(cx + gaze - ir * 0.35, ey - ir * 0.35, ir * 0.22, ir * 0.22, (255, 255, 255), 0)
        lid_drop = {"smug": 0.10, "angry": 0.35, "nervous": 0.30, "sad": 0.25}.get(face)
        if lid_drop is not None:
            ly = ey - eh * big + 2 * eh * big * lid_drop
            clip_paste(lambda md, cx=cx: md.ellipse([P(cx - ew * big - 2, ey - eh * big * 1.05 - 2), P(cx + ew * big + 2, ey + eh * big * 1.05 + 2)], fill=255),
                       skin, lambda md, ly=ly: md.rectangle([0, P(0, ly)[1], im.width, im.height], fill=0))
            d.line([P(cx - ew * big, ly), P(cx + ew * big, ly)], fill=INK, width=int(6 * s))
        else:
            d.arc([P(cx - ew * big, ey - eh * big * 1.05), P(cx + ew * big, ey + eh * big * 1.05)], 200, 340, fill=INK, width=int(8 * s))
        if sp.get("glasses"):
            gr = ew * 1.35
            d.rounded_rectangle([P(cx - gr, ey - gr * 0.85), P(cx + gr, ey + gr * 0.85)], radius=int(gr * 0.4 * s), outline=INK, width=int(7 * s))
    if sp.get("glasses"):
        d.line([P(-ex + ew * 1.35, ey - 4), P(ex - ew * 1.35, ey - 4)], fill=INK, width=int(6 * s))
    # brows (hair coloured, shaped)
    bcol = _dk(hc, 0.85) if hair not in ("bald",) else SIDE_HAIR.get(who, (90, 66, 50))
    if who in ("gramps", "ivy", "doc", "capt"): bcol = (180, 180, 186)
    by = ey - eh * (2.3 if face in ("surprised", "scared") else 1.85)
    for sx in (-1, 1):
        cx = sx * ex
        if face == "angry":   inner, outer = (cx - sx * ew * 0.9, by + 16), (cx + sx * ew * 1.1, by - 10)
        elif face in ("sad", "nervous", "scared"): inner, outer = (cx - sx * ew * 0.9, by - 14), (cx + sx * ew * 1.1, by + 6)
        else:                 inner, outer = (cx - sx * ew * 0.9, by - 5), (cx + sx * ew * 1.1, by + 1)
        poly([inner, outer, (outer[0], outer[1] + 8), (inner[0], inner[1] + 11)], bcol, int(3 * s))
    # nose
    ny = hy + ry * 0.28
    d.line([P(4, ey + eh * 0.9), P(-10, ny), P(6, ny + 6)], fill=_dk(skin, 0.62), width=int(6 * s), joint="curve")
    # cheeks
    if face in ("happy", "laugh", "content", "smug"):
        for sx in (-1, 1):
            blush = Image.new("RGBA", im.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(blush)
            bd.ellipse([P(sx * ex - R * 0.16, ey + eh * 1.6), P(sx * ex + R * 0.16, ey + eh * 2.6)], fill=(240, 110, 110, 70))
            im.alpha_composite(blush); d = ImageDraw.Draw(im)
    # mustache
    if sp.get("stache"):
        c = sp["stache"]; my_ = hy + ry * 0.42
        poly([(-R * 0.34, my_ + 12), (-R * 0.22, my_ - 12), (0, my_ - 6), (R * 0.22, my_ - 12), (R * 0.34, my_ + 12), (R * 0.12, my_ + 6), (0, my_ + 12), (-R * 0.12, my_ + 6)], c, int(4 * s))
    # mouth
    my = hy + ry * (0.60 if sp.get("stache") else 0.55)
    m = mouth or {"idle": "flat", "happy": "smile", "laugh": "open", "sad": "frown", "angry": "frown", "surprised": "o",
                  "scared": "o", "nervous": "wavy", "smug": "smirk", "curious": "small", "sleepy": "flat", "content": "smile"}.get(face, "flat")
    mw = R * 0.28; lip = _dk(skin, 0.55)
    if m == "flat":   d.line([P(-mw * 0.5, my), P(mw * 0.5, my)], fill=lip, width=int(6 * s))
    elif m == "small": d.line([P(-mw * 0.28, my), P(mw * 0.28, my)], fill=lip, width=int(6 * s))
    elif m == "smile": d.arc([P(-mw, my - mw * 0.7), P(mw, my + mw * 0.4)], 20, 160, fill=lip, width=int(7 * s))
    elif m == "smirk": d.arc([P(-mw * 0.4, my - mw * 0.6), P(mw * 0.9, my + mw * 0.25)], 15, 140, fill=lip, width=int(7 * s))
    elif m == "frown": d.arc([P(-mw * 0.7, my - mw * 0.05), P(mw * 0.7, my + mw * 0.8)], 205, 335, fill=lip, width=int(7 * s))
    elif m in ("o", "talk", "open"):
        if m == "o":    box = (-mw * 0.32, my - mw * 0.30, mw * 0.32, my + mw * 0.50)
        elif m == "talk": box = (-mw * 0.45, my - mw * 0.18, mw * 0.45, my + mw * 0.36)
        else:           box = (-mw * 0.85, my - mw * 0.40, mw * 0.85, my + mw * 0.70)
        if m == "open":
            d.chord([P(box[0], box[1] - mw * 0.6), P(box[2], box[3])], 0, 180, fill=(120, 30, 40), outline=INK, width=int(5 * s))
            yc = (box[1] - mw * 0.6 + box[3]) / 2
            d.rectangle([P(box[0] + mw * 0.22, yc + mw * 0.03), P(box[2] - mw * 0.22, yc + mw * 0.17)], fill=(255, 255, 255))
            d.chord([P(-mw * 0.4, my + mw * 0.15), P(mw * 0.4, my + mw * 0.75)], 180, 360, fill=(220, 100, 110))
        else:
            d.ellipse([P(box[0], box[1]), P(box[2], box[3])], fill=(120, 30, 40), outline=INK, width=int(5 * s))
            d.chord([P(box[0] + mw * 0.08, box[1] + (box[3] - box[1]) * 0.45), P(box[2] - mw * 0.08, box[3] + (box[3] - box[1]) * 0.2)], 180, 360, fill=(220, 100, 110))
    elif m == "wavy":
        pts = [P(-mw * 0.55 + i * mw * 0.14, my + (5 if i % 2 else -5)) for i in range(9)]
        d.line(pts, fill=lip, width=int(5 * s))
    if face in ("scared", "nervous"):
        x, y = rx * 0.82, hy - ry * 0.50
        d.polygon([P(x, y - 36), P(x - 17, y + 6), P(x + 17, y + 6)], fill=(130, 196, 250))
        ell(x, y + 8, 17, 17, (130, 196, 250), int(4 * s))
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((im.width // K, im.height // K), Image.LANCZOS)
    bb = im.getbbox() or (0, 0, im.width, im.height)
    im = im.crop(bb)
    return im, (ox / K - bb[0], oy / K - bb[1])
