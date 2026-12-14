"""flategg.py - "deadpan egg" character style for flat.py (story.json: "chars": "egg").

Big white egg-shaped heads with soft shading, tiny dot eyes under flat lids (dry, deadpan humour),
very small mouths, solid hair shapes, detailed clothes (zips, stripes, straps, collars), thin dark
limbs and small shoes. Same geometry, cast ids, faces, poses and walking steps as the classic style.
Original designs (our own cast), inspired only by the general "minimal face, detailed world" look.
"""
import math
import numpy as np
from PIL import Image, ImageDraw

K = 2
R = 190
LEG, TH, TW = 230, 270, 232
HEADY = -LEG - TH - R * 0.80
TOPY = HEADY - R
INK = (30, 28, 34)


def _dk(c, k=0.78): return tuple(int(v * k) for v in c[:3])
def _lt(c, k=0.25): return tuple(int(v + (255 - v) * k) for v in c[:3])


# per-character outfit details (all original)
DETAIL = {"max": dict(zip=True, stripe=True), "leo": dict(hood=True), "mia": dict(strap=True), "zoe": dict(collar_c=(250, 250, 250)),
          "nia": dict(zip=True, strap=True), "dad": dict(pocket=True), "mom": dict(buttons=True), "gramps": dict(vest=(120, 80, 50), buttons=True),
          "ned": dict(apron=(240, 240, 236)), "gus": dict(strap=True, pocket=True), "tim": dict(zip=True, stripe=True), "ivy": dict(buttons=True),
          "mae": dict(collar_c=(250, 250, 250)), "pip": dict(), "teach": dict(pocket=True), "boss": dict(), "doc": dict(pocket=True), "lou": dict(),
          "capt": dict(buttons=True, gold=True)}


def draw_char(who, face="idle", pose="idle", blink=False, mouth=None, scale=1.0, flip=False, step=0, cast=None):
    sp = (cast or {}).get(who, {}); dt = DETAIL.get(who, {})
    s = scale * K
    cw, ch = int(1000 * s), int(1300 * s)
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = cw / 2, 1180 * s
    P = lambda x, y: (ox + x * s, oy + y * s)
    ow = max(2, int(7 * s))

    def line(pts, col=INK, wd=12):
        pp = [P(*p) for p in pts]
        d.line(pp, fill=col, width=int(wd * s), joint="curve")
        for p in pp: r = wd * s / 2; d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)

    def poly(pts, fill, w=ow, outline=INK):
        d.polygon([P(*p) for p in pts], fill=fill, outline=outline if w else None, width=w)

    top = sp.get("top", (60, 150, 150)); pants = sp.get("pants", (44, 50, 64))
    # contact shadow
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([P(-120, -14), P(120, 16)], fill=(0, 0, 0, 60))
    im.alpha_composite(sh); d = ImageDraw.Draw(im)
    # ---------- legs: slim trousers + small dark shoes
    for sx in (-1, 1):
        fwd = 0 if not step else (44 if (sx < 0) == (step == 1) else -34)
        lift = 0 if not step else (-10 if fwd > 0 else 0)
        hx, fx = sx * 34, (sx * 26 + fwd) if step else sx * 36
        col = pants if not sp.get("skirt") else (50, 46, 56)
        line([(hx, -LEG + 4), (fx, -22 + lift)], INK, 34)
        line([(hx, -LEG + 4), (fx, -22 + lift)], col, 22)
        d.rounded_rectangle([P(fx - 22, -30 + lift), P(fx + 40, 2 + lift)], radius=int(14 * s), fill=(40, 36, 40), outline=INK, width=int(4 * s))
    # ---------- torso (tapered jacket)
    yT = -LEG - TH
    tw, bw = TW / 2 - 6, TW / 2 + 6
    body = [(-tw + 30, yT), (tw - 30, yT), (tw, yT + 40), (bw, -LEG + 10), (-bw, -LEG + 10), (-tw, yT + 40)]
    if sp.get("skirt"):
        poly([(-bw + 4, -LEG - 40), (bw - 4, -LEG - 40), (bw + 30, -LEG + 60), (-bw - 30, -LEG + 60)], sp["skirt"])
    poly(body, top)
    # soft shading on the right
    poly([(tw * 0.35, yT + 2), (tw - 30, yT + 2), (tw - 2, yT + 40), (bw - 4, -LEG + 8), (bw * 0.40, -LEG + 8)], _dk(top, 0.88), 0)
    if dt.get("stripe"):
        for yy in (yT + 150, yT + 180):
            poly([(-tw - 2, yy), (tw + 2, yy), (tw + 4, yy + 14), (-tw - 4, yy + 14)], _lt(top, 0.55), 0)
    if dt.get("vest"):
        poly([(-tw + 40, yT + 10), (-8, yT + 120), (-10, -LEG + 6), (-bw + 6, -LEG + 6), (-tw + 2, yT + 44)], dt["vest"], int(4 * s))
        poly([(tw - 40, yT + 10), (8, yT + 120), (10, -LEG + 6), (bw - 6, -LEG + 6), (tw - 2, yT + 44)], dt["vest"], int(4 * s))
    if dt.get("apron"):
        poly([(-70, yT + 60), (70, yT + 60), (90, -LEG + 40), (-90, -LEG + 40)], dt["apron"], int(4 * s))
    if dt.get("zip"):
        line([(0, yT + 20), (0, -LEG + 6)], _dk(top, 0.55), 5)
        d.rectangle([P(-6, yT + 60), P(6, yT + 84)], fill=(200, 200, 205))
    if dt.get("buttons") or dt.get("gold"):
        for k in range(4): d.ellipse([P(-9, yT + 60 + k * 50 - 9), P(9, yT + 60 + k * 50 + 9)], fill=(230, 190, 70) if dt.get("gold") else _dk(top, 0.55))
    if dt.get("pocket"):
        d.rectangle([P(30, yT + 70), P(80, yT + 115)], outline=_dk(top, 0.55), width=int(4 * s))
        d.line([P(44, yT + 62), P(44, yT + 86)], fill=(60, 90, 200), width=int(6 * s))
    if dt.get("strap"):
        poly([(tw - 30, yT - 2), (tw - 6, yT + 8), (-bw + 30, -LEG - 40), (-bw + 10, -LEG - 60)], (120, 84, 52), int(4 * s))
    if dt.get("hood"):
        d.chord([P(-tw + 10, yT - 40), P(tw - 10, yT + 60)], 180, 360, fill=_dk(top, 0.8), outline=INK, width=int(5 * s))
    if sp.get("coat"):
        poly([(-tw + 26, yT + 2), (-12, yT + 2), (-14, -LEG + 10), (-bw + 2, -LEG + 10), (-tw, yT + 40)], (250, 250, 252), int(4 * s))
        poly([(tw - 26, yT + 2), (12, yT + 2), (14, -LEG + 10), (bw - 2, -LEG + 10), (tw, yT + 40)], (238, 238, 244), int(4 * s))
    if sp.get("collar") or sp.get("tie") or dt.get("collar_c"):
        c = dt.get("collar_c", (250, 250, 252))
        poly([(-44, yT - 2), (-4, yT + 30), (-30, yT + 46)], c, int(4 * s)); poly([(44, yT - 2), (4, yT + 30), (30, yT + 46)], c, int(4 * s))
    if sp.get("tie"):
        tc = sp["tie"]
        poly([(-10, yT + 26), (10, yT + 26), (16, yT + 160), (0, yT + 186), (-16, yT + 160)], tc, int(4 * s))
    if sp.get("bow"):
        c = sp["bow"]; y = yT + 18
        poly([(0, y), (-36, y - 18), (-36, y + 18)], c, int(4 * s)); poly([(0, y), (36, y - 18), (36, y + 18)], c, int(4 * s))
    # ---------- arms: thin dark lines with sleeve cuffs and small round hands
    sh_y = yT + 44
    L_, Rr = -tw + 4, tw - 4

    def arm(side, kind):
        sx = -1 if side == "l" else 1
        x0 = L_ if side == "l" else Rr
        if kind == "down":    pts = [(x0, sh_y), (x0 + sx * 34, sh_y + 110), (x0 + sx * 40, sh_y + 200)]
        elif kind == "out":   pts = [(x0, sh_y), (x0 + sx * 130, sh_y + 20), (x0 + sx * 240, sh_y + 10)]
        elif kind == "up":    pts = [(x0, sh_y), (x0 + sx * 70, sh_y - 100), (x0 + sx * 96, sh_y - 200)]
        elif kind == "hip":   pts = [(x0, sh_y), (x0 + sx * 84, sh_y + 92), (x0 - sx * 4, sh_y + 166)]
        elif kind == "shrug": pts = [(x0, sh_y), (x0 + sx * 76, sh_y + 102), (x0 + sx * 146, sh_y + 14)]
        elif kind == "front": pts = [(x0, sh_y), (x0 + sx * 36, sh_y + 114), (x0 - sx * 62, sh_y + 128)]
        else:                 pts = [(x0, sh_y), (x0 + sx * 34, sh_y + 110), (x0 + sx * 40, sh_y + 200)]
        sl = (250, 250, 252) if sp.get("coat") else top
        line(pts[:2], INK, 34); line(pts[:2], sl, 22)          # sleeve (upper arm)
        line(pts[1:], INK, 14)                                  # thin forearm
        hx, hy = pts[-1]
        d.ellipse([P(hx - 19, hy - 19), P(hx + 19, hy + 19)], fill=(252, 252, 252), outline=INK, width=int(5 * s))

    arms = {"idle": ("down", "down"), "point": ("down", "out"), "armsup": ("up", "up"), "cheer": ("up", "up"),
            "hips": ("hip", "hip"), "shrug": ("shrug", "shrug"), "wave": ("down", "up"), "hold": ("front", "front"),
            "think": ("down", "front")}.get(pose, ("down", "down"))
    for side, kind in zip("lr", arms): arm(side, kind)
    # neck
    line([(0, yT - 6), (0, yT - 40)], INK, 16)
    # ---------- head: white egg (wider at the top), soft shading
    hy = HEADY + R * 0.04
    rx, ry = R * 0.86, R * 1.04
    pts = []
    for k in range(120):
        t = 2 * math.pi * k / 120
        x = math.cos(t) * rx * (1 + 0.07 * (-math.sin(t)))       # a little wider at the top
        y = math.sin(t) * ry
        pts.append(P(x, hy + y))
    hair, hc = sp.get("hair", "bald"), sp.get("hc", INK)
    # hair behind
    if hair == "long":
        d.rounded_rectangle([P(-rx * 1.12, hy - ry * 0.6), P(rx * 1.12, hy + ry * 0.95)], radius=int(R * 0.45 * s), fill=hc, outline=INK, width=ow)
    if hair == "pony": d.ellipse([P(rx * 0.75, hy - ry * 0.45), P(rx * 1.35, hy + ry * 0.35)], fill=hc, outline=INK, width=ow)
    if hair == "bun":  d.ellipse([P(-R * 0.36, hy - ry * 1.36), P(R * 0.36, hy - ry * 0.82)], fill=hc, outline=INK, width=ow)
    if hair == "puffs":
        for sx in (-1, 1): d.ellipse([P(sx * rx - R * 0.40, hy - ry * 1.0), P(sx * rx + R * 0.40, hy - ry * 0.2)], fill=hc, outline=INK, width=ow)
    d.polygon(pts, fill=(252, 252, 250))
    # shading: grey crescent lower right
    m = Image.new("L", im.size, 0); md = ImageDraw.Draw(m); md.polygon(pts, fill=255)
    cut = Image.new("L", im.size, 0); cd = ImageDraw.Draw(cut)
    cd.ellipse([P(-rx * 1.12, hy - ry * 1.10), P(rx * 0.82, hy + ry * 0.86)], fill=255)
    m = Image.fromarray((np.asarray(m, np.int16) - np.asarray(cut, np.int16)).clip(0, 255).astype(np.uint8))
    im.paste(Image.new("RGBA", im.size, (214, 218, 226, 255)), (0, 0), m); d = ImageDraw.Draw(im)
    d.line(pts + [pts[0]], fill=INK, width=ow)
    # ---------- hair / hats (solid shapes)
    def cap(frac, side_part=True):
        mm = Image.new("L", im.size, 0); dd = ImageDraw.Draw(mm); dd.polygon(pts, fill=255)
        dd.rectangle([0, P(0, hy - ry * frac)[1], im.width, im.height], fill=0)
        if side_part:      # a swoosh fringe cut
            dd.polygon([P(-rx * 0.2, hy - ry * frac), P(rx * 0.9, hy - ry * frac), P(rx * 0.9, hy - ry * (frac + 0.22))], fill=0)
        im.paste(Image.new("RGBA", im.size, tuple(hc[:3]) + (255,)), (0, 0), mm)
        dd2 = ImageDraw.Draw(im); dd2.line(pts + [pts[0]], fill=INK, width=ow)
        return dd2
    if hair in ("bowl", "bob", "long", "pony", "bun", "puffs", "flat"):
        frac = {"bowl": 0.42, "bob": 0.40, "long": 0.46, "pony": 0.50, "bun": 0.58, "puffs": 0.50, "flat": 0.56}[hair]
        d = cap(frac, hair in ("bowl", "flat", "long", "bob"))
        d.line([P(-rx * 0.35, hy - ry * 0.92), P(rx * 0.10, hy - ry * 0.80)], fill=_lt(hc, 0.30), width=int(7 * s))   # shine
        if hair == "bob":
            for sx in (-1, 1):
                d.rounded_rectangle([P(sx * rx * 0.86 - R * 0.22, hy - ry * 0.50), P(sx * rx * 0.86 + R * 0.22, hy + ry * 0.50)],
                                    radius=int(R * 0.18 * s), fill=hc, outline=INK, width=ow)
        if hair == "bowl":      # little hair clip for fun
            pass
    elif hair == "cap":
        d = cap(0.34, False)
        d.rounded_rectangle([P(-rx * 0.1, hy - ry * 0.40), P(rx * 1.5, hy - ry * 0.27)], radius=int(12 * s), fill=_dk(hc, 0.85), outline=INK, width=ow)
    elif hair == "flatcap":
        d = cap(0.46, False)
        d.rounded_rectangle([P(-rx * 1.1, hy - ry * 0.52), P(rx * 1.3, hy - ry * 0.38)], radius=int(10 * s), fill=_dk(hc), outline=INK, width=ow)
    elif hair == "tophat":
        d.rounded_rectangle([P(-R * 0.6, hy - ry * 1.95), P(R * 0.6, hy - ry * 0.84)], radius=int(8 * s), fill=hc, outline=INK, width=ow)
        d.rectangle([P(-R * 0.6, hy - ry * 1.08), P(R * 0.6, hy - ry * 0.94)], fill=(200, 40, 50))
        d.rounded_rectangle([P(-R * 1.0, hy - ry * 0.94), P(R * 1.0, hy - ry * 0.80)], radius=int(10 * s), fill=hc, outline=INK, width=ow)
    elif hair == "captain":
        d.rounded_rectangle([P(-R * 0.94, hy - ry * 1.30), P(R * 0.94, hy - ry * 0.74)], radius=int(40 * s), fill=hc, outline=INK, width=ow)
        d.rectangle([P(-R * 0.94, hy - ry * 0.92), P(R * 0.94, hy - ry * 0.74)], fill=(30, 40, 80))
        d.chord([P(-R * 0.9, hy - ry * 0.84), P(R * 0.9, hy - ry * 0.46)], 0, 180, fill=INK)
    if sp.get("stache"):
        c = sp["stache"]; y = hy + ry * 0.34
        d.polygon([P(-R * 0.30, y + 14), P(-R * 0.18, y - 10), (ox, P(0, y - 4)[1]), P(R * 0.18, y - 10), P(R * 0.30, y + 14), P(0, y + 8)], fill=c, outline=INK)
    # ---------- face: tiny dot eyes, flat lids, small mouth (deadpan by default)
    ex, ey = rx * 0.34, hy + ry * 0.02
    er = R * 0.085
    closed = blink or face in ("sleepy", "content", "laugh")
    big = {"surprised": 1.6, "scared": 1.25}.get(face, 1.0)
    for sx in (-1, 1):
        cx = sx * ex
        if closed:
            if face in ("laugh", "content"): d.arc([P(cx - er * 1.6, ey - er * 0.6), P(cx + er * 1.6, ey + er * 2.4)], 200, 340, fill=INK, width=int(8 * s))
            else: d.line([P(cx - er * 1.4, ey + 2), P(cx + er * 1.4, ey + 2)], fill=INK, width=int(8 * s))
            continue
        r_ = er * big
        if face in ("surprised", "scared"):
            d.ellipse([P(cx - r_ * 1.7, ey - r_ * 1.7), P(cx + r_ * 1.7, ey + r_ * 1.7)], fill=(255, 255, 255), outline=INK, width=int(5 * s))
            r_ *= 0.55
        d.ellipse([P(cx - r_, ey - r_), P(cx + r_, ey + r_)], fill=INK)
        d.ellipse([P(cx - r_ * 0.45, ey - r_ * 0.6), P(cx - r_ * 0.05, ey - r_ * 0.2)], fill=(255, 255, 255))
        # flat "unimpressed" lid line over the dot (the deadpan look)
        lid = {"idle": 0.0, "smug": 0.15, "nervous": 0.0, "sad": 0.0, "curious": None, "happy": None, "angry": 0.0}.get(face, None)
        if lid is not None:
            if face == "angry":   a, b = (cx - sx * er * 2.2, ey - er * 1.9), (cx + sx * er * 2.0, ey - er * 0.6)
            elif face == "sad":   a, b = (cx - sx * er * 2.0, ey - er * 2.2), (cx + sx * er * 2.0, ey - er * 0.8)
            elif face == "nervous": a, b = (cx - sx * er * 2.0, ey - er * 1.5), (cx + sx * er * 2.0, ey - er * 0.9)
            else:                a, b = (cx - er * 2.0, ey - er * (0.35 + lid)), (cx + er * 2.0, ey - er * (0.35 + lid))
            # cover the top of the dot with skin, then the lid line
            d.polygon([P(a[0], a[1] - er * 3), P(b[0], b[1] - er * 3), P(*b), P(*a)], fill=(252, 252, 250))
            d.line([P(*a), P(*b)], fill=INK, width=int(8 * s))
        if sp.get("glasses"):
            gr = er * 2.6
            d.ellipse([P(cx - gr, ey - gr), P(cx + gr, ey + gr)], outline=INK, width=int(7 * s))
    if sp.get("glasses"):
        d.line([P(-ex + er * 2.6, ey), P(ex - er * 2.6, ey)], fill=INK, width=int(6 * s))
    if face in ("surprised", "curious", "happy", "scared"):     # raised brows only when it means something
        for sx in (-1, 1):
            if face == "curious" and sx < 0: continue
            cx = sx * ex
            d.arc([P(cx - er * 2.2, ey - er * 5.2), P(cx + er * 2.2, ey - er * 2.4)], 200, 340, fill=INK, width=int(7 * s))
    # mouth
    my = hy + ry * (0.50 if sp.get("stache") else 0.42)
    m = mouth or {"idle": "flat", "happy": "smile", "laugh": "open", "sad": "frown", "angry": "flat", "surprised": "o",
                  "scared": "wavy", "nervous": "wavy", "smug": "smirk", "curious": "small", "sleepy": "small", "content": "smile"}.get(face, "flat")
    mw = R * 0.18
    if m == "flat":    d.line([P(-mw * 0.6, my), P(mw * 0.6, my)], fill=INK, width=int(7 * s))
    elif m == "small": d.line([P(-mw * 0.3, my), P(mw * 0.3, my)], fill=INK, width=int(7 * s))
    elif m == "smile": d.arc([P(-mw, my - mw * 0.8), P(mw, my + mw * 0.5)], 25, 155, fill=INK, width=int(7 * s))
    elif m == "smirk": d.arc([P(-mw * 0.2, my - mw * 0.7), P(mw * 1.1, my + mw * 0.3)], 20, 130, fill=INK, width=int(7 * s))
    elif m == "frown": d.arc([P(-mw * 0.8, my), P(mw * 0.8, my + mw * 0.9)], 205, 335, fill=INK, width=int(7 * s))
    elif m == "o":     d.ellipse([P(-mw * 0.32, my - mw * 0.2), P(mw * 0.32, my + mw * 0.55)], fill=(60, 30, 40), outline=INK, width=int(5 * s))
    elif m == "talk":  d.ellipse([P(-mw * 0.38, my - mw * 0.12), P(mw * 0.38, my + mw * 0.38)], fill=(60, 30, 40), outline=INK, width=int(5 * s))
    elif m == "open":  d.chord([P(-mw * 0.9, my - mw * 0.5), P(mw * 0.9, my + mw * 0.9)], 0, 180, fill=(60, 30, 40), outline=INK, width=int(5 * s))
    elif m == "wavy":
        d.line([P(-mw * 0.6 + i * mw * 0.15, my + (4 if i % 2 else -4)) for i in range(9)], fill=INK, width=int(5 * s))
    # sweat drops (lots of them when nervous / scared - a big visual joke)
    if face in ("scared", "nervous"):
        n = 3 if face == "nervous" else 6
        for k in range(n):
            a = -0.9 + k * 0.45
            x, y = math.cos(a) * rx * 1.02, hy - ry * 0.2 + math.sin(a) * ry * 0.9
            d.ellipse([P(x - 14, y - 4), P(x + 14, y + 26)], fill=(110, 180, 245), outline=INK, width=int(3 * s))
            d.polygon([P(x - 13, y + 6), P(x, y - 26), P(x + 13, y + 6)], fill=(110, 180, 245))
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((im.width // K, im.height // K), Image.LANCZOS)
    bb = im.getbbox() or (0, 0, im.width, im.height)
    im = im.crop(bb)
    return im, (ox / K - bb[0], oy / K - bb[1])
