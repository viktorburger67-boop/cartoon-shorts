"""flattoon.py - "toon 3D" character style for flat.py (story.json: "chars": "toon").

Chunky, funny, glossy cartoon people that look almost 3D: big round heads with real skin tones and
soft sphere shading, huge shiny eyes, rubbery exaggerated expressions (tongues, teeth, flying brows),
bean bodies, round mitten hands, chunky sneakers and a contact shadow. Same geometry, cast ids, faces,
poses and walking steps as the classic style, so every framing and camera move still fits.
All original designs.
"""
import math
import numpy as np
from PIL import Image, ImageDraw

K = 2
R = 190
LEG, TH, TW = 230, 270, 232
HEADY = -LEG - TH - R * 0.80
TOPY = HEADY - R
LIGHT = (-0.42, -0.58)

SKIN = {"max": (250, 212, 180), "leo": (200, 138, 94), "mia": (252, 220, 196), "zoe": (238, 196, 156), "nia": (128, 84, 58),
        "teach": (244, 204, 172), "dad": (226, 170, 128), "mom": (250, 214, 186), "gramps": (242, 204, 178), "boss": (208, 158, 116),
        "doc": (112, 74, 52), "ned": (244, 188, 156), "gus": (216, 164, 118), "lou": (248, 212, 186), "ivy": (246, 212, 192),
        "mae": (240, 204, 166), "tim": (152, 100, 68), "pip": (252, 222, 200), "capt": (222, 168, 126)}
IRIS = {"max": (70, 130, 210), "mia": (60, 160, 100), "pip": (70, 140, 220), "lou": (60, 120, 80), "ivy": (100, 130, 190),
        "zoe": (110, 70, 40), "mom": (120, 80, 46)}
SIDE_HAIR = {"dad": (96, 64, 42), "ned": (126, 86, 56)}


def _dk(c, k=0.78): return tuple(int(v * k) for v in c[:3])
def _lt(c, k=0.25): return tuple(int(v + (255 - v) * k) for v in c[:3])


def draw_char(who, face="idle", pose="idle", blink=False, mouth=None, scale=1.0, flip=False, step=0, cast=None):
    sp = (cast or {}).get(who, {})
    skin = SKIN.get(who, (244, 206, 176))
    s = scale * K
    cw, ch = int(1000 * s), int(1300 * s)
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ox, oy = cw / 2, 1180 * s
    P = lambda x, y: (ox + x * s, oy + y * s)
    ow = max(2, int(7 * s))
    st = {"d": ImageDraw.Draw(im)}
    D = lambda: st["d"]

    def refresh(): st["d"] = ImageDraw.Draw(im)

    # ---------- shaded primitives (numpy, limited to the shape's box)
    def _patch(box):
        (x0, y0), (x1, y1) = P(box[0], box[1]), P(box[2], box[3])
        x0, y0, x1, y1 = int(x0), int(y0), int(math.ceil(x1)), int(math.ceil(y1))
        return x0, y0, max(1, x1 - x0), max(1, y1 - y0)

    def _paste(x0, y0, rgb, alpha):
        a = Image.fromarray(np.clip(alpha, 0, 255).astype(np.uint8), "L")
        pi = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB").convert("RGBA"); pi.putalpha(a)
        im.alpha_composite(pi, (x0, y0)); refresh()

    def sphere(box, color, spec=0.30, amb=0.80, dif=0.30, outline=True, cut_below=None, cut_above=None, rim=True):
        x0, y0, w, h = _patch(box)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nx = (xx + 0.5 - w / 2) / (w / 2); ny = (yy + 0.5 - h / 2) / (h / 2)
        r2 = nx * nx + ny * ny
        nz = np.sqrt(np.clip(1 - r2, 0, 1))
        lx, ly = LIGHT; lz = math.sqrt(max(0, 1 - lx * lx - ly * ly))
        dot = np.clip(nx * lx + ny * ly + nz * lz, 0, 1)
        shade = amb + dif * dot
        if rim: shade *= (0.86 + 0.14 * nz)
        rgb = np.array(color[:3], np.float32)[None, None, :] * shade[..., None]
        rgb += (255 * spec * dot ** 28)[..., None]
        alpha = np.clip((1 - r2) * w * 0.5, 0, 1) * 255
        if cut_below is not None: alpha[(yy + y0) > P(0, cut_below)[1]] = 0
        if cut_above is not None: alpha[(yy + y0) < P(0, cut_above)[1]] = 0
        _paste(x0, y0, rgb, alpha)
        if outline:
            if cut_below is None and cut_above is None:
                D().ellipse([P(box[0], box[1]), P(box[2], box[3])], outline=_dk(color, 0.45), width=ow)
            else:   # outline only the visible part
                m = Image.new("L", im.size, 0); md = ImageDraw.Draw(m)
                md.ellipse([P(box[0], box[1]), P(box[2], box[3])], outline=255, width=ow)
                if cut_below is not None: md.rectangle([0, P(0, cut_below)[1] + 1, im.width, im.height], fill=0)
                if cut_above is not None: md.rectangle([0, 0, im.width, P(0, cut_above)[1] - 1], fill=0)
                im.paste(Image.new("RGBA", im.size, _dk(color, 0.45) + (255,)), (0, 0), m); refresh()

    def capsule(box, color, radius, amb=0.74, dif=0.36):
        """rounded box with cylinder shading (bodies)"""
        x0, y0, w, h = _patch(box)
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=int(radius * s), fill=255)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nx = np.clip((xx + 0.5 - w / 2) / (w / 2), -1, 1); nz = np.sqrt(1 - nx * nx)
        lx, _ = LIGHT
        dot = np.clip(nx * lx + nz * 0.8, 0, 1)
        shade = amb + dif * dot - 0.10 * (yy / h)
        rgb = np.array(color[:3], np.float32)[None, None, :] * shade[..., None]
        _paste(x0, y0, rgb, np.asarray(m, np.float32))
        D().rounded_rectangle([P(box[0], box[1]), P(box[2], box[3])], radius=int(radius * s), outline=_dk(color, 0.45), width=ow)

    def tube(pts, color, wd):
        pp = [P(*p) for p in pts]
        oc = _dk(color, 0.45)
        for col, ww in ((oc, wd + 14), (_dk(color, 0.86), wd), (color, wd * 0.62), (_lt(color, 0.22), wd * 0.22)):
            off = (0, 0) if ww >= wd else (-wd * 0.14 * s, -wd * 0.10 * s)
            q = [(x + off[0], y + off[1]) for x, y in pp]
            D().line(q, fill=col, width=max(1, int(ww * s)), joint="curve")
            for x, y in q:
                r = ww * s / 2; D().ellipse([x - r, y - r, x + r, y + r], fill=col)

    def ell(cx, cy, rx, ry, fill, w=None, outline=None):
        D().ellipse([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], fill=fill, outline=outline, width=w or 0)

    def poly(pts, fill, outline=None, w=0):
        D().polygon([P(*p) for p in pts], fill=fill, outline=outline, width=w)

    top = sp.get("top", (80, 140, 230)); pants = sp.get("pants", (60, 78, 130))
    # ---------- contact shadow
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([P(-150, -18), P(150, 22)], fill=(0, 0, 0, 55))
    im.alpha_composite(sh); refresh()
    # ---------- legs + chunky sneakers
    for sx in (-1, 1):
        fwd = 0 if not step else (48 if (sx < 0) == (step == 1) else -36)
        lift = 0 if not step else (-12 if fwd > 0 else 0)
        hx, fx = sx * 50, (sx * 34 + fwd) if step else sx * 52
        legc = skin if sp.get("skirt") else pants
        tube([(hx, -LEG + 10), (fx, -46 + lift)], legc, 52)
        tx = fx + 22
        sphere((tx - 70, -62 + lift, tx + 70, 8 + lift), (250, 250, 252), spec=0.25)
        D().rounded_rectangle([P(tx - 72, -14 + lift), P(tx + 72, 8 + lift)], radius=int(10 * s), fill=_dk(top, 0.9), outline=_dk(top, 0.45), width=max(1, ow // 2))
    # ---------- arms behind? (drawn after the body so hands read clearly)
    sh_y = -LEG - TH + 60
    L_, Rr = -TW / 2 + 16, TW / 2 - 16

    def arm(side, kind):
        sx = -1 if side == "l" else 1
        x0 = L_ if side == "l" else Rr
        if kind == "down":    pts = [(x0, sh_y), (x0 + sx * 38, sh_y + 100), (x0 + sx * 44, sh_y + 190)]
        elif kind == "out":   pts = [(x0, sh_y), (x0 + sx * 130, sh_y + 10), (x0 + sx * 250, sh_y - 10)]
        elif kind == "up":    pts = [(x0, sh_y), (x0 + sx * 70, sh_y - 100), (x0 + sx * 96, sh_y - 210)]
        elif kind == "hip":   pts = [(x0, sh_y), (x0 + sx * 88, sh_y + 90), (x0 - sx * 4, sh_y + 168)]
        elif kind == "shrug": pts = [(x0, sh_y), (x0 + sx * 80, sh_y + 100), (x0 + sx * 150, sh_y + 10)]
        elif kind == "front": pts = [(x0, sh_y), (x0 + sx * 40, sh_y + 115), (x0 - sx * 64, sh_y + 128)]
        else:                 pts = [(x0, sh_y), (x0 + sx * 38, sh_y + 100), (x0 + sx * 44, sh_y + 190)]
        tube(pts, (250, 250, 250) if sp.get("coat") else top, 46)
        hx, hy = pts[-1]
        sphere((hx - 34, hy - 34, hx + 34, hy + 34), skin, spec=0.2)
        sphere((hx - sx * 30 - 13, hy - 36, hx - sx * 30 + 13, hy - 6), skin, spec=0.1)

    arms = {"idle": ("down", "down"), "point": ("down", "out"), "armsup": ("up", "up"), "cheer": ("up", "up"),
            "hips": ("hip", "hip"), "shrug": ("shrug", "shrug"), "wave": ("down", "up"), "hold": ("front", "front"),
            "think": ("down", "front")}.get(pose, ("down", "down"))
    # ---------- body (bean)
    if sp.get("skirt"):
        poly([(-TW / 2 + 10, -LEG - 60), (TW / 2 - 10, -LEG - 60), (TW / 2 + 34, -LEG + 54), (-TW / 2 - 34, -LEG + 54)], sp["skirt"], _dk(sp["skirt"], 0.45), ow)
    else:
        capsule((-TW / 2 + 8, -LEG - 60, TW / 2 - 8, -LEG + 40), pants, 40)
    capsule((-TW / 2, -LEG - TH, TW / 2, -LEG + 16), top, 92)
    yT = -LEG - TH
    if sp.get("coat"):
        poly([(-TW / 2 + 30, yT + 20), (-10, yT + 6), (-14, -LEG + 10), (-TW / 2 + 12, -LEG + 6)], (250, 250, 252), (150, 150, 160), int(4 * s))
        poly([(TW / 2 - 30, yT + 20), (10, yT + 6), (14, -LEG + 10), (TW / 2 - 12, -LEG + 6)], (236, 236, 242), (150, 150, 160), int(4 * s))
    if sp.get("collar") or sp.get("tie"):
        poly([(-46, yT + 4), (46, yT + 4), (0, yT + 74)], (250, 250, 252), (150, 150, 160), int(4 * s))
    if sp.get("tie"):
        tc = sp["tie"]
        poly([(-16, yT + 16), (16, yT + 16), (11, yT + 40), (-11, yT + 40)], tc, _dk(tc, 0.5), int(4 * s))
        poly([(-11, yT + 40), (11, yT + 40), (24, yT + 170), (0, yT + 200), (-24, yT + 170)], tc, _dk(tc, 0.5), int(4 * s))
    if sp.get("bow"):
        c = sp["bow"]; y = yT + 26
        poly([(0, y), (-46, y - 24), (-46, y + 24)], c, _dk(c, 0.5), int(4 * s)); poly([(0, y), (46, y - 24), (46, y + 24)], c, _dk(c, 0.5), int(4 * s))
    for side, kind in zip("lr", arms): arm(side, kind)
    # ---------- head
    hx, hy = 0, HEADY
    hair, hc = sp.get("hair", "bald"), sp.get("hc", (70, 50, 40))
    if hair == "long":
        sphere((-R * 1.14, hy - R * 1.0, R * 1.14, hy + R * 1.30), hc, spec=0.15)
    if hair == "pony":
        sphere((R * 0.70, hy - R * 0.75, R * 1.42, hy + R * 0.55), hc, spec=0.2)
    if hair == "bun":
        sphere((-R * 0.42, hy - R * 1.42, R * 0.42, hy - R * 0.78), hc, spec=0.25)
    if hair == "puffs":
        for sx in (-1, 1): sphere((sx * R * 0.98 - R * 0.46, hy - R * 1.12, sx * R * 0.98 + R * 0.46, hy - R * 0.20), hc, spec=0.18)
    for sx in (-1, 1):   # ears
        sphere((sx * R * 0.96 - R * 0.20, hy - R * 0.10, sx * R * 0.96 + R * 0.20, hy + R * 0.32), skin, spec=0.1)
    sphere((-R, hy - R, R, hy + R), skin, spec=0.22)
    if hair == "bald" and who in SIDE_HAIR:
        for sx in (-1, 1): sphere((sx * R * 0.86 - R * 0.16, hy - R * 0.40, sx * R * 0.86 + R * 0.16, hy + R * 0.05), SIDE_HAIR[who], spec=0.1)
    # hair cap (sphere-shaded, cut at the fringe) + tufts
    if hair in ("bowl", "bob", "long", "pony", "bun", "puffs", "flat"):
        cut = hy - R * {"bowl": 0.36, "bob": 0.34, "long": 0.42, "pony": 0.44, "bun": 0.52, "puffs": 0.46, "flat": 0.58}[hair]
        sphere((-R * 1.07, hy - R * 1.12, R * 1.07, hy + R * 1.0), hc, spec=0.25, cut_below=cut)
        D().line([P(-R * 0.98, cut), P(R * 0.98, cut)], fill=_dk(hc, 0.45), width=ow)
        if hair in ("bowl", "flat"):     # funny tufts on top
            for k, (dx, hgt) in enumerate(((-0.25, 0.30), (0.05, 0.40), (0.32, 0.26))):
                poly([(R * (dx - 0.16), hy - R * 1.02), (R * (dx + 0.04), hy - R * (1.02 + hgt)), (R * (dx + 0.16), hy - R * 0.98)],
                     hc, _dk(hc, 0.45), int(5 * s))
        if hair in ("bob", "long"):
            for sx in (-1, 1):
                capsule((sx * R * 0.86 - R * 0.26, hy - R * 0.50, sx * R * 0.86 + R * 0.26, hy + R * (0.62 if hair == "bob" else 0.95)), hc, 40)
        D().arc([P(-R * 0.70, hy - R * 1.0), P(R * 0.30, hy - R * 0.45)], 200, 280, fill=_lt(hc, 0.45), width=int(10 * s))
    elif hair == "cap":
        sphere((-R * 1.05, hy - R * 1.10, R * 1.05, hy + R * 0.95), hc, spec=0.3, cut_below=hy - R * 0.50)
        D().line([P(-R * 0.86, hy - R * 0.50), P(R * 0.86, hy - R * 0.50)], fill=_dk(hc, 0.45), width=ow)
        D().rounded_rectangle([P(-R * 0.10, hy - R * 0.58), P(R * 1.55, hy - R * 0.42)], radius=int(14 * s), fill=_dk(hc, 0.85), outline=_dk(hc, 0.45), width=ow)
        sphere((-16, hy - R * 1.16, 16, hy - R * 1.02), _dk(hc, 0.8), spec=0.2)
    elif hair == "flatcap":
        sphere((-R * 1.08, hy - R * 1.08, R * 1.08, hy + R * 0.6), hc, spec=0.2, cut_below=hy - R * 0.42)
        D().rounded_rectangle([P(-R * 1.12, hy - R * 0.48), P(R * 1.30, hy - R * 0.32)], radius=int(12 * s), fill=_dk(hc), outline=_dk(hc, 0.45), width=ow)
    elif hair == "tophat":
        capsule((-R * 0.64, hy - R * 1.98, R * 0.64, hy - R * 0.80), hc, 10)
        D().rectangle([P(-R * 0.64, hy - R * 1.04), P(R * 0.64, hy - R * 0.88)], fill=(210, 40, 52))
        D().rounded_rectangle([P(-R * 1.02, hy - R * 0.90), P(R * 1.02, hy - R * 0.74)], radius=int(12 * s), fill=hc, outline=(10, 10, 12), width=ow)
    elif hair == "captain":
        capsule((-R * 0.96, hy - R * 1.32, R * 0.96, hy - R * 0.72), hc, 50)
        D().rectangle([P(-R * 0.96, hy - R * 0.90), P(R * 0.96, hy - R * 0.72)], fill=(30, 40, 84))
        D().chord([P(-R * 0.92, hy - R * 0.84), P(R * 0.92, hy - R * 0.44)], 0, 180, fill=(20, 22, 30))
        sphere((-22, hy - R * 1.16, 22, hy - R * 0.94), (236, 196, 70), spec=0.4)
    # ---------- face
    iris = IRIS.get(who, (104, 68, 40))
    ex, ey = R * 0.38, hy + R * 0.02
    ew, eh = R * 0.25, R * 0.30
    closed = blink or face in ("sleepy",)
    happy_closed = face in ("laugh", "content")
    big = 1.15 if face in ("surprised", "scared") else 1.0
    pr = {"surprised": 0.34, "scared": 0.26}.get(face, 0.62)
    gaze = R * 0.07 if face == "curious" else (R * -0.05 if face == "nervous" else 0)
    for sx in (-1, 1):
        cx = sx * ex
        if closed:
            D().arc([P(cx - ew, ey - eh * 0.5), P(cx + ew, ey + eh * 0.9)], 200, 340, fill=(40, 30, 34), width=int(10 * s)); continue
        if happy_closed:
            D().arc([P(cx - ew, ey - eh * 0.4), P(cx + ew, ey + eh * 1.2)], 200, 340, fill=(40, 30, 34), width=int(12 * s)); continue
        # eye white with a soft top shadow
        ell(cx, ey, ew * big, eh * big, (255, 255, 255), int(6 * s), (60, 44, 46))
        sh2 = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh2)
        sd.chord([P(cx - ew * big * 0.96, ey - eh * big * 0.96), P(cx + ew * big * 0.96, ey + eh * big * 0.2)], 180, 360, fill=(120, 110, 150, 40))
        im.alpha_composite(sh2); refresh()
        irr = ew * big * pr
        sphere((cx + gaze - irr, ey + eh * 0.10 - irr, cx + gaze + irr, ey + eh * 0.10 + irr), iris, spec=0.0, amb=0.55, dif=0.6, outline=False)
        ell(cx + gaze, ey + eh * 0.10, irr * 0.52, irr * 0.52, (16, 12, 16))
        ell(cx + gaze - irr * 0.38, ey + eh * 0.10 - irr * 0.42, irr * 0.30, irr * 0.30, (255, 255, 255))
        ell(cx + gaze + irr * 0.36, ey + eh * 0.10 + irr * 0.34, irr * 0.13, irr * 0.13, (255, 255, 255))
        lid = {"smug": 0.42, "angry": 0.40, "nervous": 0.22, "sad": 0.30}.get(face)
        if lid:
            ly = ey - eh * big + 2 * eh * big * lid
            m = Image.new("L", im.size, 0); md = ImageDraw.Draw(m)
            md.ellipse([P(cx - ew * big - 3, ey - eh * big - 3), P(cx + ew * big + 3, ey + eh * big + 3)], fill=255)
            md.rectangle([0, P(0, ly)[1], im.width, im.height], fill=0)
            im.paste(Image.new("RGBA", im.size, _dk(skin, 0.9) + (255,)), (0, 0), m); refresh()
            D().line([P(cx - ew * big * 0.98, ly), P(cx + ew * big * 0.98, ly)], fill=(40, 30, 34), width=int(8 * s))
        if sp.get("glasses"):
            gr = ew * 1.32
            D().rounded_rectangle([P(cx - gr, ey - gr * 1.05), P(cx + gr, ey + gr * 1.05)], radius=int(gr * 0.5 * s), outline=(30, 26, 30), width=int(9 * s))
            gl = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(gl).line([P(cx - gr * 0.5, ey - gr * 0.6), P(cx - gr * 0.1, ey - gr * 0.9)], fill=(255, 255, 255, 150), width=int(8 * s))
            im.alpha_composite(gl); refresh()
    if sp.get("glasses"):
        D().line([P(-ex + ew * 1.32, ey - 6), P(ex - ew * 1.32, ey - 6)], fill=(30, 26, 30), width=int(8 * s))
    # brows - thick, rubbery, very expressive
    bcol = _dk(hc, 0.8) if hair != "bald" else SIDE_HAIR.get(who, (80, 60, 46))
    if who in ("gramps", "ivy", "doc", "capt"): bcol = (186, 186, 192)
    by = ey - eh * big * (1.55 if face in ("surprised", "scared") else 1.28)
    for sx in (-1, 1):
        cx = sx * ex
        if face == "angry":                       inner, mid, outer = (cx - sx * ew * 0.85, by + 34), (cx, by + 8), (cx + sx * ew * 1.0, by - 14)
        elif face in ("sad", "nervous", "scared"): inner, mid, outer = (cx - sx * ew * 0.85, by - 26), (cx, by - 14), (cx + sx * ew * 1.0, by + 10)
        elif face == "curious" and sx > 0:         inner, mid, outer = (cx - sx * ew * 0.85, by - 24), (cx, by - 40), (cx + sx * ew * 1.0, by - 26)
        elif face == "smug":                       inner, mid, outer = (cx - sx * ew * 0.85, by + 10), (cx, by - 4), (cx + sx * ew * 1.0, by - 8)
        else:                                      inner, mid, outer = (cx - sx * ew * 0.85, by + 2), (cx, by - 12), (cx + sx * ew * 1.0, by)
        D().line([P(*inner), P(*mid), P(*outer)], fill=_dk(bcol, 0.6), width=int(26 * s), joint="curve")
        D().line([P(*inner), P(*mid), P(*outer)], fill=bcol, width=int(17 * s), joint="curve")
    # nose: small shiny blob
    sphere((-R * 0.12, hy + R * 0.18, R * 0.12, hy + R * 0.36), _dk(skin, 0.95), spec=0.35, outline=False)
    # blush
    bl = Image.new("RGBA", im.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(bl)
    ba = 95 if face in ("happy", "laugh", "content", "smug", "nervous") else 45
    for sx in (-1, 1): bd.ellipse([P(sx * ex - R * 0.20, hy + R * 0.28), P(sx * ex + R * 0.20, hy + R * 0.46)], fill=(255, 100, 110, ba))
    im.alpha_composite(bl); refresh()
    if sp.get("stache"):
        c = sp["stache"]; my_ = hy + R * 0.42
        for sx in (-1, 1):
            sphere((min(0, sx * R * 0.40), my_ - R * 0.08, max(0, sx * R * 0.40), my_ + R * 0.12), c, spec=0.1)
    # mouth - big and rubbery
    my = hy + R * (0.60 if sp.get("stache") else 0.54)
    m = mouth or {"idle": "smile_s", "happy": "grin", "laugh": "open", "sad": "frown", "angry": "teeth", "surprised": "o",
                  "scared": "scream", "nervous": "teeth", "smug": "smirk", "curious": "small", "sleepy": "small", "content": "smile"}.get(face, "smile_s")
    mw = R * 0.34
    lipc = (90, 30, 40); dark = (110, 24, 40); tongue = (236, 104, 120)
    if m == "smile_s": D().arc([P(-mw * 0.55, my - mw * 0.45), P(mw * 0.55, my + mw * 0.25)], 25, 155, fill=lipc, width=int(10 * s))
    elif m == "small": ell(0, my + 4, mw * 0.20, mw * 0.14, dark, int(5 * s), lipc)
    elif m == "smile": D().arc([P(-mw * 0.8, my - mw * 0.7), P(mw * 0.8, my + mw * 0.35)], 20, 160, fill=lipc, width=int(11 * s))
    elif m == "smirk": D().arc([P(-mw * 0.25, my - mw * 0.65), P(mw * 0.95, my + mw * 0.2)], 10, 120, fill=lipc, width=int(11 * s))
    elif m == "frown": D().arc([P(-mw * 0.6, my), P(mw * 0.6, my + mw * 0.8)], 205, 335, fill=lipc, width=int(11 * s))
    elif m in ("grin", "open", "talk", "o", "scream"):
        if m == "grin":   box, ang = (-mw * 0.95, my - mw * 0.55, mw * 0.95, my + mw * 0.75), (0, 180)
        elif m == "open": box, ang = (-mw * 1.0, my - mw * 0.75, mw * 1.0, my + mw * 1.05), (0, 180)
        elif m == "talk": box, ang = (-mw * 0.42, my - mw * 0.25, mw * 0.42, my + mw * 0.45), None
        elif m == "o":    box, ang = (-mw * 0.34, my - mw * 0.30, mw * 0.34, my + mw * 0.62), None
        else:             box, ang = (-mw * 0.50, my - mw * 0.35, mw * 0.50, my + mw * 0.95), None
        mm = Image.new("L", im.size, 0); md = ImageDraw.Draw(mm)
        if ang: md.chord([P(box[0], box[1]), P(box[2], box[3])], ang[0], ang[1], fill=255)
        else:   md.ellipse([P(box[0], box[1]), P(box[2], box[3])], fill=255)
        inner = Image.new("RGBA", im.size, (0, 0, 0, 0)); idr = ImageDraw.Draw(inner)
        idr.rectangle([0, 0, im.width, im.height], fill=dark + (255,))
        cy_t = (box[1] + box[3]) / 2 if ang else box[1]
        idr.rectangle([P(box[0], cy_t - 40), P(box[2], cy_t + (box[3] - box[1]) * 0.16)], fill=(255, 255, 255, 255))   # top teeth
        idr.ellipse([P(box[0] * 0.6, box[3] - (box[3] - box[1]) * 0.42), P(box[2] * 0.6, box[3] + (box[3] - box[1]) * 0.25)], fill=tongue + (255,))
        im.paste(inner, (0, 0), mm); refresh()
        if ang: D().chord([P(box[0], box[1]), P(box[2], box[3])], ang[0], ang[1], outline=lipc, width=int(8 * s))
        else:   D().ellipse([P(box[0], box[1]), P(box[2], box[3])], outline=lipc, width=int(8 * s))
    elif m == "teeth":    # gritted teeth (angry / nervous "ehehe")
        D().rounded_rectangle([P(-mw * 0.75, my - mw * 0.18), P(mw * 0.75, my + mw * 0.32)], radius=int(16 * s), fill=(255, 255, 255), outline=lipc, width=int(8 * s))
        D().line([P(-mw * 0.72, my + mw * 0.07), P(mw * 0.72, my + mw * 0.07)], fill=(170, 160, 170), width=int(4 * s))
        for k in range(1, 5):
            x = -mw * 0.75 + k * mw * 0.30
            D().line([P(x, my - mw * 0.16), P(x, my + mw * 0.30)], fill=(170, 160, 170), width=int(4 * s))
    if face in ("scared", "nervous"):
        x, y = R * 0.80, hy - R * 0.52
        sphere((x - 22, y - 10, x + 22, y + 36), (140, 200, 255), spec=0.6, outline=False)
        poly([(x - 20, y + 8), (x, y - 40), (x + 20, y + 8)], (140, 200, 255))
    if face == "sad":
        for sx in (-1, 1):
            sphere((sx * ex - 14, ey + eh * 0.9, sx * ex + 14, ey + eh * 0.9 + 40), (150, 210, 255), spec=0.6, outline=False)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((im.width // K, im.height // K), Image.LANCZOS)
    bb = im.getbbox() or (0, 0, im.width, im.height)
    im = im.crop(bb)
    return im, (ox / K - bb[0], oy / K - bb[1])
