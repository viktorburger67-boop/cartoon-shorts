#!/usr/bin/env python3
"""flat.py - clean flat-vector cartoon Shorts renderer (original characters).

Look: flat bright backgrounds with a light paper grain, simple round-head characters with
thick outlines and stick limbs, hard cuts between wide / medium / close shots, a very slow
zoom, blinks and lip flaps only, word-synced big yellow captions, speech/thought bubbles.
Audio: the narration only (no whooshes, no swipe sounds).

usage: python3 flat.py story.json words.json voice.mp3 out.mp4
  words.json = [{"text","start","end"}, ...] matching voice.mp3 (already speed-corrected)
"""
import json, math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
SS = 1.08                      # scene is drawn bigger, the camera crops into it (slow zoom)
SW, SH = int(W * SS), int(H * SS)
K = 2                          # supersampling for smooth sprite edges
INK = (22, 22, 26)
OL = 9                         # outline width (final px at scale 1)
GF = "/usr/share/fonts/truetype/google-fonts/ofl/"
CAPFONT = GF + "anton/Anton-Regular.ttf"
BUBFONT = next((os.path.join(GF, "comicrelief", f) for f in sorted(os.listdir(GF + "comicrelief"))
                if f.lower().endswith(".ttf") and "bold" in f.lower()), None) if os.path.isdir(GF + "comicrelief") else None
if not BUBFONT:
    BUBFONT = next((os.path.join(GF, "comicrelief", f) for f in os.listdir(GF + "comicrelief") if f.endswith(".ttf")), CAPFONT)

# ---------------------------------------------------------------- characters (all original)
# hair: bowl|cap|flat|long|bob|bun|pony|puffs|tophat|flatcap|captain|bald
CAST = {
    # toon cast (school / family / work)
    "max":    dict(hair="bowl", hc=(112, 70, 38), top=(70, 150, 232)),
    "leo":    dict(hair="cap", hc=(220, 50, 50), top=(246, 196, 48)),
    "mia":    dict(hair="pony", hc=(222, 116, 40), top=(152, 102, 212)),
    "zoe":    dict(hair="long", hc=(34, 28, 32), top=(238, 112, 160), skirt=(120, 70, 160)),
    "nia":    dict(hair="puffs", hc=(44, 30, 30), top=(60, 186, 176)),
    "teach":  dict(hair="bowl", hc=(120, 74, 40), top=(226, 212, 170), tie=INK, pants=(70, 66, 60), glasses=True),
    "dad":    dict(hair="bald", top=(84, 160, 96), pants=(196, 170, 120), stache=(98, 62, 36)),
    "mom":    dict(hair="bob", hc=(104, 58, 36), top=(236, 120, 156), skirt=(70, 90, 150)),
    "gramps": dict(hair="bowl", hc=(214, 214, 218), top=(150, 104, 68), pants=(80, 80, 90), glasses=True, stache=(220, 220, 224)),
    "boss":   dict(hair="flat", hc=(28, 26, 30), top=(52, 56, 72), tie=(214, 40, 48), pants=(44, 46, 58), collar=True),
    "doc":    dict(hair="bowl", hc=(150, 150, 156), top=(250, 250, 250), coat=True, pants=(60, 80, 130), glasses=True),
    # story-people cast
    "ned":    dict(hair="bald", top=(238, 122, 52), pants=(40, 44, 70), stache=(98, 62, 36)),
    "gus":    dict(hair="flatcap", hc=(120, 124, 130), top=(86, 150, 90), pants=(90, 74, 60)),
    "lou":    dict(hair="tophat", hc=(30, 28, 34), top=(126, 70, 160), pants=(40, 40, 50), stache=(70, 46, 30), tie=(214, 40, 48), collar=True),
    "ivy":    dict(hair="bun", hc=(170, 170, 178), top=(170, 140, 210), skirt=(110, 90, 150)),
    "mae":    dict(hair="bob", hc=(36, 30, 34), top=(226, 70, 70), skirt=(60, 60, 80)),
    "tim":    dict(hair="cap", hc=(50, 110, 220), top=(244, 150, 50)),
    "pip":    dict(hair="bowl", hc=(226, 190, 90), top=(250, 250, 250), bow=(214, 40, 48), pants=(50, 60, 90)),
    "capt":   dict(hair="captain", hc=(250, 250, 250), top=(40, 56, 100), pants=(40, 56, 100), stache=(90, 90, 96)),
}
R = 190                        # head radius at scale 1
LEG, TH, TW = 230, 270, 232    # leg length, torso height/width
HEADY = -LEG - TH - R * 0.80   # head centre (feet at y=0)
TOPY = HEADY - R               # top of head


def _darker(c, k=0.78): return tuple(int(v * k) for v in c[:3])


def draw_char(who, face="idle", pose="idle", blink=False, mouth=None, scale=1.0, flip=False):
    """Return an RGBA sprite and the (x, y) of the feet inside it."""
    sp = CAST.get(who, CAST["max"])
    s = scale * K
    pad = 420
    cw, ch = int((2 * R + 2 * pad) * s), int((-TOPY + 260 + pad) * s)
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = cw / 2, (-TOPY + 190 + pad * 0.55) * s           # feet position in sprite
    P = lambda x, y: (ox + x * s, oy + y * s)
    w = max(2, int(OL * s))

    def ell(cx, cy, rx, ry, fill, ow=w):
        d.ellipse([P(cx - rx, cy - ry), P(cx + rx, cy + ry)], fill=fill, outline=INK, width=ow)

    def line(pts, col=INK, wd=13):
        pp = [P(*p) for p in pts]
        d.line(pp, fill=col, width=int(wd * s), joint="curve")
        for p in (pp[0], pp[-1]):
            r = wd * s / 2; d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)

    # ---- legs
    for sx in (-1, 1):
        if sp.get("pants"):
            d.rounded_rectangle([P(sx * 46 - 24, -LEG - 10), P(sx * 46 + 24, -20)], radius=int(10 * s), fill=sp["pants"], outline=INK, width=w)
        else:
            line([(sx * 44, -LEG), (sx * 46, -18)], wd=14)
        ell(sx * 46 + sx * 14, -12, 34, 17, INK, 1)
    # ---- arms (behind torso for idle-ish poses)
    sh_y = -LEG - TH + 52
    L_, Rr = -TW / 2 + 6, TW / 2 - 6

    def arm(side, kind):
        sx = -1 if side == "l" else 1
        x0 = L_ if side == "l" else Rr
        if kind == "down":   pts = [(x0, sh_y), (x0 + sx * 48, sh_y + 185)]
        elif kind == "out":  pts = [(x0, sh_y), (x0 + sx * 250, sh_y + 30)]
        elif kind == "up":   pts = [(x0, sh_y), (x0 + sx * 100, sh_y - 200)]
        elif kind == "hip":  pts = [(x0, sh_y), (x0 + sx * 80, sh_y + 95), (x0 - sx * 6, sh_y + 170)]
        elif kind == "shrug": pts = [(x0, sh_y), (x0 + sx * 70, sh_y + 110), (x0 + sx * 135, sh_y + 10)]
        elif kind == "front": pts = [(x0, sh_y), (x0 + sx * 40, sh_y + 120), (x0 - sx * 70, sh_y + 130)]
        else:                pts = [(x0, sh_y), (x0 + sx * 48, sh_y + 185)]
        line(pts, wd=13)
        hx, hy = pts[-1]; ell(hx, hy, 20, 20, INK, 1)

    arms = {"idle": ("down", "down"), "point": ("down", "out"), "armsup": ("up", "up"), "cheer": ("up", "up"),
            "hips": ("hip", "hip"), "shrug": ("shrug", "shrug"), "wave": ("down", "up"), "hold": ("front", "front"),
            "think": ("down", "front")}.get(pose, ("down", "down"))
    # ---- torso
    top = sp["top"]
    tb = [P(-TW / 2, -LEG - TH), P(TW / 2, -LEG + 6)]
    if sp.get("skirt"):
        d.polygon([P(-TW / 2 + 6, -LEG - 70), P(TW / 2 - 6, -LEG - 70), P(TW / 2 + 22, -LEG + 40), P(-TW / 2 - 22, -LEG + 40)],
                  fill=sp["skirt"], outline=INK, width=w)
    d.rounded_rectangle(tb, radius=int(62 * s), fill=top, outline=INK, width=w)
    if sp.get("coat"):
        line([(-30, -LEG - TH + 6), (0, -LEG - TH + 90), (30, -LEG - TH + 6)], wd=8)
        line([(0, -LEG - TH + 90), (0, -LEG - 10)], wd=6)
    if sp.get("collar"):
        d.polygon([P(-42, -LEG - TH + 4), P(42, -LEG - TH + 4), P(0, -LEG - TH + 70)], fill=(250, 250, 250), outline=INK, width=int(5 * s))
    if sp.get("tie"):
        tc = sp["tie"]
        d.polygon([P(-16, -LEG - TH + 20), P(16, -LEG - TH + 20), P(10, -LEG - TH + 44), P(-10, -LEG - TH + 44)], fill=tc, outline=INK, width=int(4 * s))
        d.polygon([P(-10, -LEG - TH + 44), P(10, -LEG - TH + 44), P(22, -LEG - TH + 170), P(0, -LEG - TH + 200), P(-22, -LEG - TH + 170)],
                  fill=tc, outline=INK, width=int(4 * s))
    if sp.get("bow"):
        c = sp["bow"]; y = -LEG - TH + 22
        d.polygon([P(0, y), P(-40, y - 20), P(-40, y + 20)], fill=c, outline=INK, width=int(4 * s))
        d.polygon([P(0, y), P(40, y - 20), P(40, y + 20)], fill=c, outline=INK, width=int(4 * s))
    for side, kind in zip("lr", arms):
        arm(side, kind)
    # ---- head
    hx, hy = 0, HEADY
    hair, hc = sp.get("hair", "bald"), sp.get("hc", INK)
    if hair == "long":     # hair behind head
        d.rounded_rectangle([P(-R * 1.08, hy - R * 0.4), P(R * 1.08, hy + R * 1.05)], radius=int(R * 0.5 * s), fill=hc, outline=INK, width=w)
    if hair == "pony":
        ell(R * 1.02, hy - R * 0.15, R * 0.38, R * 0.62, hc)
    if hair == "bun":
        ell(0, hy - R * 1.12, R * 0.38, R * 0.30, hc)
    if hair == "puffs":
        ell(-R * 0.98, hy - R * 0.55, R * 0.40, R * 0.40, hc); ell(R * 0.98, hy - R * 0.55, R * 0.40, R * 0.40, hc)
    ell(hx, hy, R, R, (255, 255, 255))
    # hair / hats on top
    if hair in ("bowl", "bob", "long", "pony", "bun", "puffs"):
        bang = hy - R * (0.42 if hair == "bowl" else 0.36)
        box = [P(-R * 1.06, hy - R * 1.10), P(R * 1.06, hy + R * 0.95)]
        cap =Image.new("L", im.size, 0); cd = ImageDraw.Draw(cap)
        cd.ellipse(box, fill=255); cd.rectangle([0, P(0, bang)[1], im.width, im.height], fill=0)
        im.paste(Image.new("RGBA", im.size, hc + (255,)), (0, 0), cap)
        d = ImageDraw.Draw(im)
        yb = P(0, bang)[1]
        cx, cy, rx, ry = ox, (box[0][1] + box[1][1]) / 2, (box[1][0] - box[0][0]) / 2, (box[1][1] - box[0][1]) / 2
        dy = (yb - cy) / ry
        a = math.degrees(math.asin(max(-1, min(1, dy))))
        d.arc(box, 180 - a, 360 + a, fill=INK, width=w)
        half = rx * math.sqrt(max(0, 1 - dy * dy))
        d.line([(cx - half, yb), (cx + half, yb)], fill=INK, width=w)
        if hair in ("bob",):
            for sx in (-1, 1):
                d.rounded_rectangle([P(sx * R * 0.80 - R * 0.26, bang / 1.0 if False else hy - R * 0.45), P(sx * R * 0.80 + R * 0.26, hy + R * 0.55)],
                                    radius=int(R * 0.2 * s), fill=hc, outline=INK, width=w)
    elif hair == "cap":
        box = [P(-R * 1.03, hy - R * 1.08), P(R * 1.03, hy + R * 0.9)]
        d.chord(box, 180, 360, fill=hc, outline=INK, width=w)
        d.rounded_rectangle([P(-R * 0.2, hy - R * 0.2), P(R * 1.45, hy - R * 0.06)], radius=int(12 * s), fill=hc, outline=INK, width=w)
    elif hair == "flat":
        box = [P(-R * 1.03, hy - R * 1.06), P(R * 1.03, hy + R * 0.4)]
        d.chord(box, 180, 360, fill=hc, outline=INK, width=w)
    elif hair == "flatcap":
        box = [P(-R * 1.05, hy - R * 1.05), P(R * 1.05, hy + R * 0.5)]
        d.chord(box, 180, 360, fill=hc, outline=INK, width=w)
        d.rounded_rectangle([P(-R * 1.1, hy - R * 0.36), P(R * 1.25, hy - R * 0.22)], radius=int(10 * s), fill=_darker(hc), outline=INK, width=w)
    elif hair == "tophat":
        d.rounded_rectangle([P(-R * 0.62, hy - R * 1.95), P(R * 0.62, hy - R * 0.78)], radius=int(8 * s), fill=hc, outline=INK, width=w)
        d.rectangle([P(-R * 0.62, hy - R * 1.02), P(R * 0.62, hy - R * 0.86)], fill=(200, 40, 50), outline=INK, width=int(4 * s))
        d.rounded_rectangle([P(-R * 1.0, hy - R * 0.86), P(R * 1.0, hy - R * 0.72)], radius=int(10 * s), fill=hc, outline=INK, width=w)
    elif hair == "captain":
        d.rounded_rectangle([P(-R * 0.92, hy - R * 1.28), P(R * 0.92, hy - R * 0.68)], radius=int(40 * s), fill=hc, outline=INK, width=w)
        d.rectangle([P(-R * 0.92, hy - R * 0.86), P(R * 0.92, hy - R * 0.68)], fill=(30, 40, 80), outline=INK, width=int(4 * s))
        d.chord([P(-R * 0.9, hy - R * 0.8), P(R * 0.9, hy - R * 0.4)], 0, 180, fill=INK)
    # ---- face
    gaze = 0.06 * R
    ex, ey, er = 0.36 * R, hy - 0.02 * R, 0.21 * R
    closed = blink or face in ("sleepy", "content")
    for sx in (-1, 1):
        cx = sx * ex
        if closed:
            d.arc([P(cx - er, ey - er * 0.6), P(cx + er, ey + er * 0.9)], 200 if face != "content" else 200, 340, fill=INK, width=int(8 * s))
        else:
            big = 1.18 if face in ("surprised", "scared") else 1.0
            ell(cx, ey, er * big, er * big, (255, 255, 255), int(7 * s))
            pr = er * (0.42 if face not in ("surprised", "scared") else 0.34)
            pdx = gaze if face == "curious" else 0
            ell(cx + pdx, ey + er * 0.1, pr, pr, INK, 1)
            if face in ("smug", "angry", "nervous") or face == "tired":
                # heavy upper lid
                lid = Image.new("L", im.size, 0); ld = ImageDraw.Draw(lid)
                ld.ellipse([P(cx - er, ey - er), P(cx + er, ey + er)], fill=255)
                ld.rectangle([0, P(0, ey - er * (0.05 if face == "smug" else 0.35))[1], im.width, im.height], fill=0)
                im.paste(Image.new("RGBA", im.size, (255, 255, 255, 255)), (0, 0), lid)
                d = ImageDraw.Draw(im)
                ly = ey - er * (0.05 if face == "smug" else 0.35)
                d.line([P(cx - er * 0.95, ly), P(cx + er * 0.95, ly)], fill=INK, width=int(7 * s))
                d.ellipse([P(cx - er, ey - er), P(cx + er, ey + er)], outline=INK, width=int(7 * s))
        if sp.get("glasses"):
            gr = er * 1.45
            d.ellipse([P(cx - gr, ey - gr), P(cx + gr, ey + gr)], outline=INK, width=int(10 * s))
    if sp.get("glasses"):
        d.line([P(-ex + er * 1.45, ey), P(ex - er * 1.45, ey)], fill=INK, width=int(9 * s))
    # brows
    by = ey - er * (2.0 if face in ("surprised", "scared") else 1.55)
    bl = er * 1.0
    for sx in (-1, 1):
        cx = sx * ex
        if face == "angry":     a, b = (cx - sx * bl, by - 14), (cx + sx * bl * 0.3, by + 22)
        elif face in ("sad", "nervous", "scared"): a, b = (cx - sx * bl, by + 4), (cx + sx * bl * 0.2, by - 22)
        else:                  a, b = (cx - bl * 0.8, by), (cx + bl * 0.8, by)
        if face == "angry" or face in ("sad", "nervous", "scared"):
            # inner end is the one nearer the middle
            inner, outer = (cx - sx * bl * 0.15, by + (24 if face == "angry" else -22)), (cx + sx * bl * 0.9, by + (-12 if face == "angry" else 6))
            a, b = inner, outer
        line([a, b], wd=10)
    # mustache
    if sp.get("stache"):
        c = sp["stache"]; my = hy + R * 0.30
        pts = [(-R * 0.36, my + R * 0.08), (-R * 0.24, my - R * 0.03), (-R * 0.08, my - R * 0.02), (0, my + R * 0.02),
               (R * 0.08, my - R * 0.02), (R * 0.24, my - R * 0.03), (R * 0.36, my + R * 0.08)]
        line(pts, col=INK, wd=30); line(pts, col=c, wd=19)
    # mouth
    my = hy + R * (0.52 if sp.get("stache") else 0.45)
    m = mouth or {"idle": "flat", "happy": "smile", "laugh": "open", "sad": "frown", "angry": "frown", "surprised": "o",
                  "scared": "o", "nervous": "wavy", "smug": "smirk", "curious": "small", "sleepy": "flat", "content": "smile"}.get(face, "flat")
    mw = R * 0.30
    if m == "flat":   line([(-mw * 0.55, my), (mw * 0.55, my)], wd=8)
    elif m == "small": line([(-mw * 0.3, my), (mw * 0.3, my)], wd=8)
    elif m == "smile": d.arc([P(-mw, my - mw * 0.75), P(mw, my + mw * 0.45)], 25, 155, fill=INK, width=int(9 * s))
    elif m == "smirk": d.arc([P(-mw * 0.3, my - mw * 0.6), P(mw * 1.0, my + mw * 0.3)], 20, 140, fill=INK, width=int(9 * s))
    elif m == "frown": d.arc([P(-mw * 0.8, my - mw * 0.1), P(mw * 0.8, my + mw * 0.9)], 205, 335, fill=INK, width=int(9 * s))
    elif m == "o":    ell(0, my + 8, mw * 0.34, mw * 0.48, (150, 30, 40), int(7 * s))
    elif m == "open":
        d.chord([P(-mw * 0.9, my - mw * 0.55), P(mw * 0.9, my + mw * 0.75)], 0, 180, fill=(170, 34, 44), outline=INK, width=int(7 * s))
    elif m == "talk": ell(0, my + 4, mw * 0.40, mw * 0.30, (170, 34, 44), int(7 * s))
    elif m == "wavy":
        pts = [(-mw * 0.6 + i * mw * 0.15, my + (6 if i % 2 else -6)) for i in range(9)]
        line(pts, wd=6)
    if face in ("scared", "nervous"):    # sweat drop
        x, y = R * 0.78, hy - R * 0.55
        d.polygon([P(x, y - 40), P(x - 20, y + 8), P(x + 20, y + 8)], fill=(120, 190, 250))
        ell(x, y + 10, 20, 20, (120, 190, 250), int(5 * s))
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((im.width // K, im.height // K), Image.LANCZOS)
    return im, (ox / K, oy / K)


_SPR = {}
def sprite(*a):
    if a not in _SPR: _SPR[a] = draw_char(*a)
    return _SPR[a]

# ---------------------------------------------------------------- backgrounds (flat, original)
def grain(img, seed, amt=7):
    rng = np.random.default_rng(seed)
    a = np.asarray(img).astype(np.int16)
    n = rng.normal(0, amt, (a.shape[0] // 3 + 1, a.shape[1] // 3 + 1)).repeat(3, 0).repeat(3, 1)[:a.shape[0], :a.shape[1]]
    a[..., :3] += n[..., None].astype(np.int16)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


import flatbg


def bg_image(kind, seed=1):
    return flatbg.bg_image(kind, seed, SW, SH)


# ---------------------------------------------------------------- captions and bubbles
_FC = {}
def cfont(sz, path=CAPFONT):
    if (sz, path) not in _FC: _FC[(sz, path)] = ImageFont.truetype(path, sz)
    return _FC[(sz, path)]


def caption_img(text, hl=False):
    f = cfont(150)
    tw = int(f.getlength(text)) + 60; th = 220
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = (255, 214, 0) if not hl else (255, 255, 255)
    d.text((30 + 6, 20 + 8), text, font=f, fill=(0, 0, 0, 120), stroke_width=12, stroke_fill=(0, 0, 0, 120))
    d.text((30, 20), text, font=f, fill=col, stroke_width=12, stroke_fill=INK)
    return im


def label_img(text):
    f = cfont(112)
    lines = wrap(text.upper(), f, 940)
    lw = max(f.getlength(l) for l in lines); lh = 126
    bw, bh = int(lw + 64), int(len(lines) * lh + 30)
    im = Image.new("RGBA", (bw + 16, bh + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 12, bw + 8, bh + 12], radius=26, fill=(0, 0, 0, 90))
    d.rounded_rectangle([4, 4, bw + 4, bh + 4], radius=26, fill=(255, 255, 255), outline=INK, width=7)
    for i, l in enumerate(lines):
        d.text((4 + (bw - f.getlength(l)) / 2, 4 + 10 + i * lh), l, font=f, fill=INK)
    return im


def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if f.getlength(t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines


def bubble_img(text, kind="think"):
    f = cfont(58, BUBFONT)
    lines = wrap(text.upper(), f, 560)
    lw = max(f.getlength(l) for l in lines); lh = 70
    bw, bh = int(lw + 70), int(len(lines) * lh + 46)
    im = Image.new("RGBA", (bw + 20, bh + 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, bw + 6, bh + 6], radius=34, fill=(255, 255, 255), outline=INK, width=6)
    for i, l in enumerate(lines):
        d.text((6 + (bw - f.getlength(l)) / 2, 6 + 22 + i * lh), l, font=f, fill=INK)
    cx = bw / 2 + 6
    if kind == "think":
        for r, dy in ((14, 26), (9, 56)):
            d.ellipse([cx - r, bh + 6 + dy - r, cx + r, bh + 6 + dy + r], fill=(255, 255, 255), outline=INK, width=5)
    else:
        d.polygon([(cx - 26, bh + 3), (cx + 26, bh + 3), (cx - 4, bh + 70)], fill=(255, 255, 255))
        d.line([(cx - 26, bh + 6), (cx - 4, bh + 70), (cx + 26, bh + 6)], fill=INK, width=6)
    return im


FUNC = {"the", "a", "an", "of", "to", "in", "on", "my", "his", "her", "our", "your", "their", "and", "but", "or", "for", "at", "with", "i", "is", "was"}


def chunks(words):
    """group narration words into 1-2 word caption chunks (3 when a small word would dangle)"""
    out, cur = [], []
    for i, w_ in enumerate(words):
        cur.append(i)
        txt = " ".join(words[j]["text"] for j in cur)
        end_punct = w_["text"].rstrip('"').endswith((".", "!", "?", ",", ":"))
        nxt = words[i + 1]["text"] if i + 1 < len(words) else ""
        dangling = w_["text"].lower().strip('",.') in FUNC
        full = len(cur) >= 2 or len(txt) + len(nxt) + 1 > 12
        if end_punct or (full and not (dangling and len(cur) < 3 and len(txt) + len(nxt) < 16)):
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def clean(t):
    t = t.upper().replace("’", "'")
    return "".join(ch for ch in t if ch.isalnum() or ch in "'?!- $%").strip()

# ---------------------------------------------------------------- shots
FRAMING = {"wide": dict(scale=1.05, feet=0.85), "wide3": dict(scale=0.84, feet=0.85), "medium": dict(scale=1.45, head=0.50), "medium2": dict(scale=1.18, head=0.46), "close": dict(scale=1.95, head=0.47)}


def layout(shot):
    fr = shot.get("frame", "wide")
    cast = shot.get("cast", [])
    if fr == "wide" and len(cast) >= 3: fr = "wide3"
    n = len(cast)
    if fr in ("wide", "wide3"):
        xs = {1: [0.5], 2: [0.26, 0.76], 3: [0.17, 0.50, 0.83]}.get(n, [0.5])
    elif fr == "medium":
        xs = {1: [0.5], 2: [0.25, 0.77]}.get(n, [0.25, 0.77])
        if n >= 2: fr = "medium2"
    else:
        xs = [0.5]
    out = []
    for i, c in enumerate(cast[:len(xs)]):
        out.append(dict(c, _x=c.get("x", xs[i])))
    return fr, out


def render_shot(args):
    i, shot, t0, t1, caps, outp, seed = args
    nfr = max(1, int(round((t1 - t0) * FPS)))
    fr, cast = layout(shot)
    F = FRAMING[fr]
    bg = bg_image(shot.get("bg", "street"), seed=shot.get("seed", seed))
    zoom = shot.get("zoom", "in")
    rnd = random.Random(seed)
    blinks = {k: sorted(rnd.uniform(0.4, max(0.5, t1 - t0)) for _ in range(int((t1 - t0) / 2.6) + 1)) for k in range(len(cast))}
    bub = shot.get("bubble")
    bimg = bubble_img(bub["text"], bub.get("kind", "think")) if bub else None
    talk_idx = [k for k, c in enumerate(cast) if c.get("talk")]
    lab = shot.get("label")
    limg = label_img(lab) if lab else None
    proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", outp], stdin=subprocess.PIPE)
    sc = F["scale"] * SS
    for f in range(nfr):
        tl = f / FPS; t = t0 + tl
        frame = bg.copy()
        heads = []
        for k, c in enumerate(cast):
            blink = any(0 <= tl - b < 0.12 for b in blinks[k])
            mouth = None
            if k in talk_idx and int(t * 8) % 2 == 0 and any(cw0 <= t < cw1 for cw0, cw1, _ in caps): mouth = "talk"
            spr, (fx, fy) = sprite(c["who"], c.get("face", "idle"), c.get("pose", "idle"), blink, mouth, sc, bool(c.get("flip")))
            x = c["_x"] * SW
            if fr in ("wide", "wide3"): y = F["feet"] * SH
            else: y = F["head"] * SH - HEADY * sc
            frame.paste(spr, (int(x - fx), int(y - fy)), spr)
            heads.append((x, y + TOPY * sc))
        if bimg is not None:
            who = bub.get("who", 0); hx, hy = heads[min(who, len(heads) - 1)] if heads else (SW / 2, SH * 0.3)
            pop = min(1.0, tl / 0.14); s_ = 0.7 + 0.3 * pop
            bi = bimg.resize((max(1, int(bimg.width * s_)), max(1, int(bimg.height * s_))), Image.LANCZOS) if s_ < 1 else bimg
            bx = int(min(max(hx - bi.width / 2, 30), SW - bi.width - 30)); by = int(max(hy - bi.height - 10, SH * (0.20 if limg is not None else 0.045)))
            frame.paste(bi, (bx, by), bi)
        # camera: slow zoom
        p = tl / max(0.01, (t1 - t0))
        if zoom == "punch": z = 1.14 - 0.035 * (1 - (1 - p) ** 2)
        else: z = 1.0 + 0.055 * (p if zoom == "in" else (1 - p) if zoom == "out" else 0)
        cw, chh = SW / z, SH / z
        fx_ = shot.get("focus_x", 0.5)
        cx = min(max(fx_ * SW, cw / 2), SW - cw / 2); cy = SH / 2
        crop = frame.crop((int(cx - cw / 2), int(cy - chh / 2), int(cx + cw / 2), int(cy + chh / 2))).resize((W, H), Image.BILINEAR)
        if limg is not None:   # top label (mute-friendly hook / time jumps / counters)
            s_ = min(1.0, 0.6 + 0.4 * tl / 0.12)
            li = limg if s_ >= 1 else limg.resize((max(1, int(limg.width * s_)), max(1, int(limg.height * s_))), Image.BILINEAR)
            crop.paste(li, (int(W / 2 - li.width / 2), int(H * 0.135 - li.height / 2)), li)
        # caption
        for cw0, cw1, txt in caps:
            if cw0 <= t < cw1:
                ci = caption_img(txt)
                age = t - cw0
                s_ = 1.0 if age > 0.1 else 0.72 + 0.36 * (age / 0.1)
                if s_ != 1.0: ci = ci.resize((max(1, int(ci.width * s_)), max(1, int(ci.height * s_))), Image.BILINEAR)
                if ci.width > W - 40:
                    r_ = (W - 40) / ci.width; ci = ci.resize((int(ci.width * r_), int(ci.height * r_)), Image.BILINEAR)
                crop.paste(ci, (int(W / 2 - ci.width / 2), int(H * 0.715 - ci.height / 2)), ci)
                break
        proc.stdin.write(crop.convert("RGB").tobytes())
    proc.stdin.close(); proc.wait()
    return outp


def main():
    story = json.load(open(sys.argv[1])); words = json.load(open(sys.argv[2])); voice = sys.argv[3]; out = sys.argv[4]
    gap = float(story.get("gap", 0.0))
    speed = float(story.get("speed", 1.05))             # final narration speed vs the ElevenLabs original
    prespeed = float(os.environ.get("PRESPEED", "1.0"))  # if voice/words were already sped up
    maxpause = float(story.get("maxpause", 0.12))        # longest silence kept anywhere (seconds)
    wd = os.path.splitext(out)[0] + "_flat"; os.makedirs(wd, exist_ok=True)
    shots = story["shots"]
    counts = [len(s["text"].split()) for s in shots]
    assert sum(counts) == len(words), f"word count mismatch: story {sum(counts)} vs words {len(words)}"
    # 1) speed: atempo (pitch kept), word times scaled
    tempo = speed / prespeed
    raw = f"{wd}/voice_raw.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", voice, "-af", f"atempo={tempo:.5f}", "-ar", "44100", "-ac", "1", raw], check=True)
    words = [dict(w_, start=w_["start"] / tempo, end=w_["end"] / tempo) for w_ in words]
    # 2) shorten every pause to at most `maxpause`
    with wave.open(raw) as wf: sr = wf.getframerate(); x = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32)
    hop = int(sr * 0.01)
    rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)]) / 32768
    silent = rms < 10 ** (-40 / 20)
    cuts_ = []   # (start_s, end_s) to remove
    i = 0
    while i < len(silent):
        if silent[i]:
            j = i
            while j < len(silent) and silent[j]: j += 1
            a_, b_ = i * 0.01, j * 0.01
            keep = maxpause if i > 0 else 0.05
            if j >= len(silent): keep = 0.05
            if b_ - a_ > keep:
                ra = a_ + (keep / 2 if i > 0 else 0); rb = b_ - (keep / 2 if j < len(silent) else 0)
                if i == 0: rb = b_ - keep
                if j >= len(silent): ra = a_ + keep
                if rb > ra: cuts_.append((ra, rb))
            i = j
        else: i += 1
    parts, last = [], 0
    fade = int(sr * 0.004)
    for ra, rb in cuts_:
        seg = x[last:int(ra * sr)].copy()
        if len(seg) > 2 * fade: seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
        parts.append(seg); last = int(rb * sr)
    parts.append(x[last:])
    y = np.concatenate(parts)

    def tmap(t):
        r = 0.0
        for ra, rb in cuts_:
            if t >= rb: r += rb - ra
            elif t > ra: r += t - ra
        return t - r
    words = [dict(w_, start=tmap(w_["start"]), end=max(tmap(w_["end"]), tmap(w_["start"]) + 0.05)) for w_ in words]
    voice = f"{wd}/voice_tight.wav"
    with wave.open(voice, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(np.clip(y, -32768, 32767).astype(np.int16).tobytes())
    print(f"speed {speed}x, pauses <= {maxpause}s: {len(x) / sr:.1f}s -> {len(y) / sr:.1f}s", flush=True)
    # shot boundaries in the tightened audio
    idx = np.cumsum([0] + counts)
    cuts = [0.0] + [(words[idx[k] - 1]["end"] + words[idx[k]]["start"]) / 2 for k in range(1, len(shots))]
    dur = len(y) / sr
    cuts.append(dur + 0.5)
    # rebuild audio with optional pauses between shots; shift word times
    segs, shift, nwords = [], 0.0, []
    for k in range(len(shots)):
        a, b = cuts[k], min(cuts[k + 1], dur)
        p = f"{wd}/seg{k:02d}.wav"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", voice, "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-ar", "44100", "-ac", "1", p], check=True)
        segs.append(p)
        for j in range(idx[k], idx[k + 1]):
            nwords.append(dict(words[j], start=words[j]["start"] + shift, end=words[j]["end"] + shift))
        if k < len(shots) - 1 and gap > 0:
            sp_ = f"{wd}/gap{k:02d}.wav"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-t", f"{gap:.3f}", "-i", "anullsrc=r=44100:cl=mono", sp_], check=True)
            segs.append(sp_); shift += gap
    starts = [cuts[0]] + [cuts[k] + gap * k for k in range(1, len(shots))]
    ends = starts[1:] + [cuts[-1] + gap * (len(shots) - 1)]
    # captions
    caps = []
    ch = chunks(nwords)
    for n, c in enumerate(ch):
        a = nwords[c[0]]["start"]; b = nwords[ch[n + 1][0]]["start"] if n + 1 < len(ch) else ends[-1]
        caps.append((a, b, clean(" ".join(nwords[j]["text"] for j in c))))
    print("shots " + " ".join(f"{e - s:.1f}" for s, e in zip(starts, ends)), f"total {ends[-1]:.1f}s", flush=True)
    jobs = [(k, s, starts[k], ends[k], [c for c in caps if c[1] > starts[k] and c[0] < ends[k]], f"{wd}/v{k:02d}.mp4", 7 + k * 13)
            for k, s in enumerate(shots)]
    only = os.environ.get("ONLY")
    if only: jobs = [j for j in jobs if str(j[0]) in only.split(",")]
    from multiprocessing import Pool
    with Pool(min(8, os.cpu_count() or 2)) as pool: files = pool.map(render_shot, jobs)
    if only: return
    open(f"{wd}/list.txt", "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in files))
    open(f"{wd}/alist.txt", "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in segs))
    subprocess.run(f'ffmpeg -loglevel error -y -f concat -safe 0 -i "{wd}/list.txt" -c copy "{wd}/video.mp4"', shell=True, check=True)
    subprocess.run(f'ffmpeg -loglevel error -y -f concat -safe 0 -i "{wd}/alist.txt" -af "apad=pad_dur=0.6,loudnorm=I=-14:TP=-1.5" -ar 44100 -c:a aac -b:a 192k "{wd}/voice.m4a"', shell=True, check=True)
    subprocess.run(f'ffmpeg -loglevel error -y -i "{wd}/video.mp4" -i "{wd}/voice.m4a" -map 0:v -map 1:a -c:v copy -c:a copy -shortest -movflags +faststart "{out}"', shell=True, check=True)
    print("done", out, flush=True)


if __name__ == "__main__":
    main()
