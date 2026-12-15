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
SS = 1.5                       # scene is drawn bigger: a virtual 2D camera travels, tilts and zooms inside it
BUB = SS / 1.08                # bubbles were designed for the old 1.08 stage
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


def draw_char(who, face="idle", pose="idle", blink=False, mouth=None, scale=1.0, flip=False, step=0):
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

    # ---- legs (step 1/2 = walking stride, facing right)
    for sx in (-1, 1):
        fwd = 0 if not step else (44 if (sx < 0) == (step == 1) else -34)
        lift = 0 if not step else (-10 if fwd > 0 else 0)
        hx_, fx_ = sx * 44, (sx * 30 + fwd) if step else sx * 46
        if sp.get("pants"):
            line([(hx_, -LEG - 4), (fx_, -22 + lift)], col=INK, wd=50); line([(hx_, -LEG - 4), (fx_, -22 + lift)], col=sp["pants"], wd=38)
        else:
            line([(hx_, -LEG), (fx_, -18 + lift)], wd=14)
        ell(fx_ + (16 if step else sx * 14), -12 + lift, 34, 17, INK, 1)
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
import flatextras
import flathype
RANDOM_ANIMALS = True
HYPE = False
STICK = False


def bg_image(kind, seed=1):
    import flatpaint
    if kind in flatpaint.KINDS: return flatpaint.bg_image(kind, seed, SW, SH)
    return flatbg.bg_image(kind, seed, SW, SH)


def light_grade(img, light):
    """per-shot "light": sunset | dusk | night - regrades the background only, the cast stays bright"""
    a = np.asarray(img.convert("RGB"), np.float32); h = a.shape[0]
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    if light == "night": return Image.fromarray((a * np.array([0.40, 0.45, 0.66], np.float32) + np.array([8, 12, 34], np.float32)).clip(0, 255).astype(np.uint8)).convert(img.mode)
    top, mid, gnd = {"sunset": ((236, 120, 96), (255, 206, 120), (255, 190, 128)), "dusk": ((92, 66, 150), (250, 150, 110), (196, 130, 150))}[light]
    u = np.clip(y / 0.6, 0, 1)
    sky = np.array(top, np.float32) * (1 - u) + np.array(mid, np.float32) * u
    col = np.where(y < 0.6, sky, np.array(gnd, np.float32))
    lum = a.mean(axis=2, keepdims=True) / 190.0
    k = np.where(y < 0.6, 0.80, 0.52)
    return Image.fromarray((a * (col / 255) * (1 - k) + col * lum * k).clip(0, 255).astype(np.uint8)).convert(img.mode)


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


# ---------------------------------------------------------------- virtual camera
def _ease(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
def _out(u): u = min(1.0, max(0.0, u)); return 1 - (1 - u) ** 3

CAM_MOVES = ("tilt_down", "pan_right", "push", "tilt_up", "pan_left", "pull", "whip_left", "crane", "whip_right", "push_face")


def plan_camera(shot, i, fr, act, face, seed):
    """returns a function tl, dur -> (cx, cy, zoom) in scene px. zoom 1 = whole stage (widest view)."""
    mv = shot.get("cam") or shot.get("zoom")
    if mv in (None, "in", "out", "none"):
        if mv == "none": mv = "drift"
        elif mv == "out": mv = "pull"
        else:
            pool = {"close": ("push_face", "tilt_down", "whip_left", "push_face", "whip_right", "tilt_up"),
                    "medium": ("pan_right", "push", "whip_right", "pan_left", "tilt_down", "whip_left"),
                    "medium2": ("pan_right", "push", "pan_left", "whip_right", "pull"),
                    "wide": ("tilt_down", "pull", "pan_left", "crane", "pan_right", "push"),
                    "wide3": ("tilt_down", "pull", "pan_right", "crane", "pan_left"),
                    "extrawide": ("crane", "pull", "tilt_down", "pan_right", "pan_left")}[fr]
            mv = pool[(i * 7 + seed) % len(pool)]
    ax, ay = act; fx, fy = face
    base = {"close": 1.10, "medium": 1.10, "medium2": 1.06, "wide": 1.10, "wide3": 1.04, "extrawide": 1.0}[fr]
    rnd = random.Random(seed * 3 + 1)
    ph = [rnd.uniform(0, 6.28) for _ in range(4)]

    def f(tl, dur):
        u = tl / max(0.05, dur)
        cx, cy, z = ax, ay, base
        if mv == "tilt_down":  cy = ay - (SH * 0.22) * (1 - _ease(u * 1.25)); z = base + 0.04 * u
        elif mv == "tilt_up":  cy = ay + (SH * 0.16) * (1 - _ease(u * 1.25)); z = base + 0.04 * u
        elif mv == "pan_right": cx = ax - SW * 0.12 + SW * 0.24 * _ease(u)
        elif mv == "pan_left":  cx = ax + SW * 0.12 - SW * 0.24 * _ease(u)
        elif mv == "push":     z = base - 0.08 + 0.22 * _ease(u)
        elif mv == "push_face": cx, cy = fx, fy + (ay - fy) * (1 - _ease(u)); z = base + 0.30 * _ease(u)
        elif mv == "pull":     z = base + 0.30 - 0.34 * _ease(u)
        elif mv == "crane":    cy = ay + SH * 0.10 - SH * 0.10 * _ease(u); z = base + 0.22 - 0.22 * _ease(u)
        elif mv == "whip_left":  cx = ax + SW * 0.45 * (1 - _out(u * 3.2)); z = base + 0.08 * u
        elif mv == "whip_right": cx = ax - SW * 0.45 * (1 - _out(u * 3.2)); z = base + 0.08 * u
        elif mv == "punch":    z = base + 0.30 - 0.08 * _out(u * 2)
        else:                  z = base + 0.03 * u
        # handheld drift (small, slow) so the frame is never dead still
        cx += math.sin(tl * 0.9 + ph[0]) * SW * 0.006 + math.sin(tl * 2.1 + ph[1]) * SW * 0.003
        cy += math.sin(tl * 0.7 + ph[2]) * SH * 0.005 + math.sin(tl * 1.7 + ph[3]) * SH * 0.002
        return cx, cy, max(1.0, z)
    return f


def _fit(cx, cy, z, keep):
    x0, x1, y0, y1, topf = keep; m = 30
    zmax = min(SW / max(1, x1 - x0 + 2 * m), SH / max(1, (y1 - y0) / max(0.4, 0.78 - topf) + 2 * m))   # leave the bottom ~22% for captions
    z = max(1.0, min(z, zmax))
    cw, chh = SW / z, SH / z
    lo, hi = x1 + m - cw / 2, x0 - m + cw / 2
    cx = (lo + hi) / 2 if lo > hi else min(max(cx, lo), hi)
    # top of the keep box must be visible; bottom must stay above the caption band
    lo2 = y1 + m - chh * 0.78 + chh / 2
    lo, hi = max(lo2, y1 + m - chh / 2), y0 - m - chh * topf + chh / 2
    cy = (lo + hi) / 2 if lo > hi else min(max(cy, lo), hi)
    return cx, cy, z


def camera_view(frame, cam, tl, dur, keep):
    cx, cy, z = _fit(*cam(tl, dur), keep)
    cx0, cy0, _ = _fit(*cam(max(0, tl - 1 / FPS), dur), keep)
    speed = math.hypot(cx - cx0, cy - cy0)              # scene px per frame
    def grab(cx, cy, z):
        cw, chh = SW / z, SH / z
        cx = min(max(cx, cw / 2), SW - cw / 2); cy = min(max(cy, chh / 2), SH - chh / 2)
        return frame.crop((int(cx - cw / 2), int(cy - chh / 2), int(cx + cw / 2), int(cy + chh / 2))).resize((W, H), Image.BICUBIC)
    img = grab(cx, cy, z)
    if speed > 18:   # fast whip: blend a few sub-frame positions for motion blur
        acc = np.asarray(img, dtype=np.float32)
        n = 4
        for k in range(1, n):
            a = k / n
            acc += np.asarray(grab(cx + (cx0 - cx) * a, cy + (cy0 - cy) * a, z), dtype=np.float32)
        img = Image.fromarray((acc / n).astype(np.uint8))
    return img

# ---------------------------------------------------------------- shots
FRAMING = {"wide": dict(scale=0.92, feet=0.84), "wide3": dict(scale=0.78, feet=0.84), "extrawide": dict(scale=0.62, feet=0.86), "medium": dict(scale=1.45, head=0.50), "medium2": dict(scale=0.95, head=0.44), "close": dict(scale=1.70, head=0.42)}


def layout(shot):
    fr = shot.get("frame", "wide")
    cast = shot.get("cast", [])
    if fr == "wide" and len(cast) >= 2 and any(c.get("act") in ("lie", "sleep", "fall", "crawl") for c in cast): fr = "extrawide"
    if fr == "wide" and len(cast) >= 3: fr = "wide3"
    if fr == "extrawide":
        xs_ = {1: [0.5], 2: [0.36, 0.64], 3: [0.3, 0.5, 0.7]}.get(len(cast), [0.5])
        return fr, [dict(c, _x=c.get("x", xs_[i])) for i, c in enumerate(cast[:len(xs_)])]
    n = len(cast)
    if fr in ("wide", "wide3", "extrawide"):
        xs = {1: [0.5], 2: [0.31, 0.69], 3: [0.24, 0.50, 0.76]}.get(n, [0.5])
    elif fr == "medium":
        xs = {1: [0.5], 2: [0.28, 0.72]}.get(n, [0.28, 0.72])
        if n >= 2: fr = "medium2"
    else:
        xs = [0.5]
    out = []
    for i, c in enumerate(cast[:len(xs)]):
        out.append(dict(c, _x=c.get("x", xs[i])))
    return fr, out


_ROT = {}
def rot_sprite(key, spr, fx, fy, ang):
    """rotate a sprite around its feet anchor; returns image + new anchor"""
    k = (key, int(ang))
    if k not in _ROT:
        n = int(max(spr.width, spr.height) * 2.2)
        big = Image.new("RGBA", (n, n), (0, 0, 0, 0)); big.paste(spr, (int(n / 2 - fx), int(n / 2 - fy)), spr)
        big = big.rotate(ang, resample=Image.BICUBIC, center=(n / 2, n / 2))
        bb = big.getbbox() or (0, 0, n, n)
        _ROT[k] = (big.crop(bb), (n / 2 - bb[0], n / 2 - bb[1]))
    return _ROT[k]


_ANI = {}
def ani_sprite(kind, step, scale, flip):
    k = (kind, step, round(scale, 2), flip)
    if k not in _ANI: _ANI[k] = flatextras.animal(kind, step, scale, flip)
    return _ANI[k]


_PROP = {}
def prop_sprite(kind, scale, text):
    k = (kind, round(scale, 2), text)
    if k not in _PROP: _PROP[k] = flatextras.prop(kind, scale, text)
    return _PROP[k]


OUTDOOR_ANIMALS = {"street": ("dog", "cat", "crow", "chicken"), "street_night": ("cat", "dog"), "yard": ("chicken", "dog", "duck", "pig", "sheep", "crow"),
                   "park": ("dog", "duck", "crow"), "ship": ("crow",), "living": ("cat", "dog"), "kitchen": ("cat", "dog"), "bedroom": ("cat",),
                   "shop": ("cat",), "office": ("cat",)}


def ground_y(depth):          # scene y of the feet for a depth 0 (front) .. 1 (far, at the wall/horizon)
    return SH * (0.86 - 0.055 * depth)


def zfont(sz):
    return cfont(sz)


def render_shot(args):
    i, shot, t0, t1, caps, outp, seed = args
    dur = t1 - t0
    nfr = max(1, int(round(dur * FPS)))
    fr, cast = layout(shot)
    F = FRAMING[fr]
    if STICK:   # costumes: encode outfit/team into the sprite key
        def _enc(c):
            if c.get("outfit") or c.get("team"): c = dict(c, who=f'{c.get("who", "gus")}|{c.get("outfit", "")}|{c.get("team", "")}')
            return c
        cast = [_enc(c) for c in cast]
        shot = dict(shot, crowd=[_enc(c) for c in shot.get("crowd", [])])
    hfx = set(shot.get("fx", flathype.auto_fx(shot, i, fr) if HYPE else []))
    if "burst" in hfx:
        c0 = (shot.get("cast") or [{}])[0].get("face", "surprised")
        bg = flathype.burst_bg(SW, SH, shot.get("fxcolor", flathype.FACE_COLOR.get(c0, "yellow")), seed)
    else:
        bg = bg_image(shot.get("bg", "street"), seed=shot.get("seed", seed))
        if shot.get("light"): bg = light_grade(bg, shot["light"])
    rnd = random.Random(seed)
    stamp = shot.get("stamp")
    simg = flathype.stamp_img(stamp["text"], stamp.get("color", "red"), CAPFONT, int(stamp.get("size", 190)), float(stamp.get("angle", -8))) if stamp else None
    lines_cache = {}
    blinks = {k: sorted(rnd.uniform(0.4, max(0.5, dur)) for _ in range(int(dur / 2.6) + 1)) for k in range(len(cast))}
    bub = shot.get("bubble")
    bimg = bubble_img(bub["text"], bub.get("kind", "think")) if bub else None
    if bimg is not None: bimg = bimg.resize((int(bimg.width * BUB), int(bimg.height * BUB)), Image.LANCZOS)
    talk_idx = [k for k, c in enumerate(cast) if c.get("talk")]
    lab = shot.get("label")
    limg = label_img(lab) if lab else None
    proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", outp], stdin=subprocess.PIPE)
    sc = F["scale"] * SS
    wide_sc = FRAMING["wide"]["scale"] * SS
    # ---- static layer: background + props (behind everybody)
    stage = bg.copy()
    fg_props = []
    live_props = []     # props that move, are held, are timed, or stand in front of the cast
    for pr in shot.get("props", []):
        if pr.get("char") or pr["kind"] in ("target", "arrow", "bow", "bowdrawn") or any(k_ in pr for k_ in ("held", "y", "front", "from", "until")):
            live_props.append(pr); continue
        d_ = float(pr.get("depth", 0.6))
        spr, (ax, ay) = prop_sprite(pr["kind"], SS * 0.95 * (1 - 0.5 * d_) * float(pr.get("scale", 1.0)), pr.get("text", ""))
        x = float(pr.get("x", 0.5)) * SW
        if pr["kind"] == "bush" and d_ < 0.2: fg_props.append((spr, x - ax, SH * 0.99 - ay)); continue
        stage.paste(spr, (int(x - ax), int(ground_y(d_) - ay)), spr)
    # ---- crowd (background extras) and animals
    crowd = [dict(c) for c in shot.get("crowd", [])]
    animals = [dict(a) for a in shot.get("animals", [])]
    if not animals and shot.get("random_animal", RANDOM_ANIMALS) and shot.get("bg") in OUTDOOR_ANIMALS:
        r2 = random.Random(seed * 7 + 3)
        if r2.random() < (0.45 if shot.get("bg") in ("street", "yard", "park", "street_night") else 0.25):
            kind = r2.choice(OUTDOOR_ANIMALS[shot["bg"]]); go_right = r2.random() < 0.5
            animals.append({"kind": kind, "x": -0.12 if go_right else 1.12, "to": 1.12 if go_right else -0.12,
                            "depth": r2.uniform(0.45, 0.85), "act": "run" if kind in ("dog", "chicken") and r2.random() < 0.5 else "walk"})

    def path_x(c, u, default_to=None):
        x0 = float(c.get("_x", c.get("x", 0.5))); x1 = float(c.get("to", x0 if default_to is None else default_to))
        return (x0 + (x1 - x0) * u) * SW

    def actor_state(c, tl, k):
        """position, pose, rotation, step, extra y for an acting character"""
        act = c.get("act", "idle"); u = min(1.0, tl / max(0.1, dur))
        pose = c.get("pose", "idle"); face = c.get("face", "idle")
        for q_ in c.get("seq", []):      # [{"at": s, "pose": ..., "face": ...}] changes inside one shot
            if tl >= float(q_["at"]): pose = q_.get("pose", pose); face = q_.get("face", face)
        ang = 0; dy = 0; step = 0; dx = 0
        if act in ("walk", "run", "crawl"):
            per = {"walk": 0.16, "run": 0.09, "crawl": 0.22}[act]
            step = 1 + int(tl / per) % 2
            dy = -abs(math.sin(tl * math.pi / per)) * (10 if act == "walk" else 18)
            if act == "run": ang = -7 if not c.get("flip") else 7
            if act == "crawl": ang = 70 if not c.get("flip") else -70; step = 0
        elif act == "jump": dy = -abs(math.sin(tl * 5.5)) * 120; pose = "armsup" if pose == "idle" else pose
        elif act == "dance": ang = math.sin(tl * 9) * 9; pose = ("cheer", "armsup", "hips", "shrug")[int(tl / 0.3) % 4]
        elif act in ("sleep", "lie"): ang = 90; face = "sleepy" if act == "sleep" else face
        elif act == "fall": ang = 90 * _out(tl / 0.35)
        elif act == "shake": dx = math.sin(tl * 60) * 6
        elif act == "spin": ang = (tl * 360 * 1.5) % 360
        elif act == "nod": dy = -abs(math.sin(tl * 6)) * 10
        return act, pose, face, ang, dy, step, dx, u

    def draw_live(frame, tl, layer, states):
        """layer 0 = behind the cast, 1 = in front. "held": cast index + dx/dy in character units (feet = 0, up = negative);
        otherwise x (0-1 of the stage) and y (0-1) or the cast ground line; "to"/"ty"/"trot" with "at"/"dur" (and "ease": "gravity") move it."""
        for pr in live_props:
            if (1 if (pr.get("front") or "held" in pr or pr["kind"] == "arrow") else 0) != layer: continue
            if tl < float(pr.get("from", -1)) or tl >= float(pr.get("until", 1e9)): continue
            scl = sc * float(pr.get("scale", 1.0))
            u = min(1.0, max(0.0, (tl - float(pr.get("at", 0))) / max(0.02, float(pr.get("dur", 0.3)))))
            if pr.get("ease") == "gravity": u = u * u
            rot = float(pr.get("rot", 0)); rot += (float(pr.get("trot", rot)) - rot) * u
            if "held" in pr:
                st_ = states.get(int(pr["held"]))
                if st_ is None: continue
                hx_, hy__, fl = st_; m_ = -1 if fl else 1
                px, py = hx_ + m_ * float(pr.get("dx", 0)) * sc, hy__ + float(pr.get("dy", 0)) * sc
            else:
                fl = bool(pr.get("flip")); x0 = float(pr.get("x", 0.5)); px = (x0 + (float(pr.get("to", x0)) - x0) * u) * SW
                if "y" in pr: y0 = float(pr["y"]); py = (y0 + (float(pr.get("ty", y0)) - y0) * u) * SH
                else: py = F.get("feet", 0.84) * SH
            spr, (ax, ay) = prop_sprite(pr["kind"], scl, pr.get("text", ""))
            if fl: spr, ax = spr.transpose(Image.FLIP_LEFT_RIGHT), spr.width - ax
            if int(rot): spr, (ax, ay) = rot_sprite(("p", pr["kind"], pr.get("text", ""), round(scl, 2), fl), spr, ax, ay, rot)
            frame.paste(spr, (int(px - ax), int(py - ay)), spr)

    zfont_ = cfont(90)
    for f in range(nfr):
        tl = f / FPS; t = t0 + tl
        frame = stage.copy()
        # crowd
        for k, c in enumerate(crowd):
            d_ = float(c.get("depth", 0.7)); s_ = (sc if fr in ("wide", "wide3", "extrawide") else wide_sc) * (1 - 0.5 * d_)
            act, pose, face, ang, dy, step, dx, u = actor_state(c, tl, k)
            spr, (fx, fy) = sprite(c.get("who", "gus"), face, pose, False, None, s_, bool(c.get("flip")), step)
            x = path_x(c, u) + dx; y = ground_y(d_) + dy * (1 - 0.5 * d_)
            if ang:
                spr, (fx, fy) = rot_sprite(("c", c.get("who"), face, pose, round(s_, 2), bool(c.get("flip")), step), spr, fx, fy, ang)
                if act in ("sleep", "lie"): y -= TW * s_ * 0.45
            frame.paste(spr, (int(x - fx), int(y - fy)), spr)
        # animals
        akeep = []
        for a_ in animals:
            d_ = float(a_.get("depth", 0.6))
            kf = {"crow": 1.9, "chicken": 1.5, "duck": 1.5, "goldduck": 1.5, "cat": 1.3, "dog": 1.15, "sheep": 1.1, "pig": 1.1, "cow": 0.95, "camel": 0.95}.get(a_.get("kind"), 1.0)
            s_ = SS * kf * (1 - 0.5 * d_) * float(a_.get("scale", 1.0)) * (sc / (FRAMING["wide"]["scale"] * SS)) ** 0.5
            u = min(1.0, tl / max(0.1, dur)); act = a_.get("act", "walk")
            x0 = float(a_.get("x", 0.5)); x1 = float(a_.get("to", x0))
            if act in ("walk", "run") and "to" in a_ and a_.get("auto_speed", True):
                spd = (0.22 if act == "walk" else 0.45) * (1 if x1 >= x0 else -1)
                xx = x0 + spd * tl
                xx = min(xx, x1) if x1 >= x0 else max(xx, x1)
            else: xx = x0 + (x1 - x0) * u
            moving = act in ("walk", "run") and abs(x1 - x0) > 0.01
            step = (1 + int(tl / (0.12 if act == "run" else 0.2)) % 2) if moving else 0
            flip = (x1 < x0) if moving else bool(a_.get("flip"))
            spr, (ax, ay) = ani_sprite(a_.get("kind", "dog"), step, s_, flip)
            bob = -abs(math.sin(tl * (26 if act == "run" else 14))) * 6 if moving else 0
            if act == "peck": bob = -abs(math.sin(tl * 7)) * 10
            frame.paste(spr, (int(xx * SW - ax), int(ground_y(d_) + bob - ay - float(a_.get("lift", 0)) * SS * (1 - 0.5 * d_))), spr)
            if a_.get("keep", float(a_.get("scale", 1.0)) >= 1.5):   # big story animals stay in frame
                akeep += [xx * SW - ax + 40, xx * SW - ax + spr.width - 40]
        for pr in live_props:
            if pr.get("keep", pr["kind"] == "target"): akeep += [float(pr.get("x", 0.5)) * SW - 225 * sc * float(pr.get("scale", 1)), float(pr.get("x", 0.5)) * SW + 225 * sc * float(pr.get("scale", 1))]
        draw_live(frame, tl, 0, {})
        # main cast
        heads = []; xs_now = []; states = {}
        for k, c in enumerate(cast):
            blink = any(0 <= tl - b < 0.12 for b in blinks[k])
            act, pose, face, ang, dy, step, dx, u = actor_state(c, tl, k)
            mouth = None
            if k in talk_idx and int(t * 8) % 2 == 0 and any(cw0 <= t < cw1 for cw0, cw1, _ in caps): mouth = "talk"
            if k in talk_idx and pose == "idle" and act == "idle": pose = ("idle", "hold")[int(tl / 0.7) % 2]
            spr, (fx, fy) = sprite(c["who"], face, pose, blink, mouth, sc, bool(c.get("flip")), step)
            x = path_x(c, u) + dx
            y = (F["feet"] * SH if fr in ("wide", "wide3", "extrawide") else F["head"] * SH - HEADY * sc) + dy
            if ang:
                spr, (fx, fy) = rot_sprite(("m", c["who"], face, pose, blink, mouth, round(sc, 2), bool(c.get("flip")), step), spr, fx, fy, ang)
                if act in ("sleep", "lie", "fall") and abs(ang) > 45: y -= TW * sc * 0.45
            frame.paste(spr, (int(x - fx), int(y - fy)), spr)
            states[k] = (x, y, bool(c.get("flip")))
            hy_ = y + TOPY * sc
            if c.get("tag") and abs(ang) <= 45:
                tg = c["tag"] if isinstance(c["tag"], dict) else {"text": str(c["tag"])}
                txt_, pop_ = flathype.tag_text(tg, tl)
                ti = flathype.tag_img(txt_, CAPFONT, (40 * SS + 30 * sc) * (1 + 0.25 * pop_), tg.get("color", "red"))
                frame.paste(ti, (int(x - ti.width / 2), int(hy_ - 18 * sc - ti.height)), ti)
                hy_ -= 18 * sc + flathype.tag_img(txt_, CAPFONT, 40 * SS + 30 * sc, tg.get("color", "red")).height
            heads.append((x, hy_)); xs_now.append(x)
            if abs(ang) > 45:   # lying: the whole body is horizontal, keep it all in frame
                xs_now.append(x - (fx - 0) + spr.width * 0.5 - spr.width * 0.5 + (spr.width - fx)); xs_now.append(x - fx)
            if act == "sleep":
                d2 = ImageDraw.Draw(frame)
                for zk in range(3):
                    ph_ = (tl * 0.7 + zk / 3) % 1
                    hxp = x + (-1 if not c.get("flip") else 1) * (-HEADY) * sc * -1.0
                    zx = hxp + ph_ * 80 * SS; zy = y - TW * sc * 0.6 - ph_ * 260 * SS
                    d2.text((zx, zy), "Z", font=cfont(int((50 + 40 * ph_) * SS)), fill=(255, 255, 255), stroke_width=int(6 * SS), stroke_fill=INK)
        draw_live(frame, tl, 1, states)
        for spr, px, py in fg_props: frame.paste(spr, (int(px), int(py)), spr)
        if akeep and xs_now: xs_now = xs_now + akeep
        if bimg is not None:
            who = bub.get("who", 0); hx, hy = heads[min(who, len(heads) - 1)] if heads else (SW / 2, SH * 0.3)
            pop = min(1.0, tl / 0.14); s_ = 0.7 + 0.3 * pop
            bi = bimg.resize((max(1, int(bimg.width * s_)), max(1, int(bimg.height * s_))), Image.LANCZOS) if s_ < 1 else bimg
            bx = int(min(max(hx - bi.width / 2, 30), SW - bi.width - 30)); by = int(max(hy - bi.height - 10, SH * (0.20 if limg is not None else 0.045)))
            frame.paste(bi, (bx, by), bi)
        # ---- keep box (everything important must stay in frame) and camera
        hw = R * sc * (1.45 if fr in ("wide", "wide3", "extrawide") else 1.12)
        if xs_now:
            kx0, kx1 = min(xs_now) - hw, max(xs_now) + hw
            ky0 = min(h[1] for h in heads) - 30
        else:
            kx0, kx1, ky0 = SW * 0.3, SW * 0.7, SH * 0.35
        ky1 = (F["feet"] * SH + 40) if fr in ("wide", "wide3", "extrawide") else ky0 + R * sc * 2.3
        if bimg is not None and heads:
            wx = heads[min(bub.get("who", 0), len(heads) - 1)][0]
            kx0 = min(kx0, wx - bimg.width / 2 - 20); kx1 = max(kx1, wx + bimg.width / 2 + 20); ky0 = ky0 - bimg.height - 20
        keep = (kx0, kx1, ky0, ky1, 0.21 if limg is not None else 0.0)
        if f == 0:
            follow = None
            if (shot.get("cam") == "follow") and cast: follow = 0
            act_c = ((kx0 + kx1) / 2, (ky0 + ky1) / 2 if fr in ("wide", "wide3", "extrawide") else ky0 + R * sc * 1.6)
            face_c = (sum(xs_now) / len(xs_now) if xs_now else SW / 2, min((h[1] for h in heads), default=SH * 0.35) + R * sc)
            cam = plan_camera(shot, i, fr, act_c, face_c, seed)
        if shot.get("cam") == "follow" and xs_now:
            base_cam = cam
            cam_now = lambda tl_, d_, _x=xs_now[0]: (lambda r: (_x, r[1], r[2]))(base_cam(tl_, d_))
            crop = camera_view(frame, cam_now, tl, dur, keep)
        else:
            crop = camera_view(frame, cam, tl, dur, keep)
        if hfx or HYPE:   # hype edit: speed lines, beat pulse, shake, flash
            if "lines" in hfx:
                kk = int(tl * 15)
                if kk not in lines_cache: lines_cache.clear(); lines_cache[kk] = flathype.speed_lines(W, H, seed * 31 + kk)
                crop = crop.convert("RGBA"); crop.alpha_composite(lines_cache[kk]); crop = crop.convert("RGB")
            s_z, dx_, dy_ = 1.0, 0.0, 0.0
            if HYPE:
                for cw0, cw1, _ in caps:
                    if 0 <= t - cw0 < 0.16 and cw0 > t0 + 0.05: s_z += 0.035 * (1 - (t - cw0) / 0.16)
            if "shake" in hfx and tl < 0.45:
                amp = 26 * (1 - tl / 0.45); rs = random.Random(seed * 1000 + f)
                dx_, dy_ = rs.uniform(-amp, amp), rs.uniform(-amp, amp); s_z = max(s_z, 1.04)
            if s_z != 1.0 or dx_ or dy_: crop = flathype.affine(crop, s_z, dx_, dy_)
            if "rewind" in hfx:
                crop = flathype.rewind(crop, tl, seed * 977 + f, CAPFONT)
            if "flash" in hfx and tl < 0.12:
                crop = Image.blend(crop.convert("RGB"), Image.new("RGB", (W, H), (255, 255, 255)), 0.85 * (1 - tl / 0.12))
        if simg is not None:   # sticker word that slams in
            at_ = float(stamp.get("at", 0.15))
            if tl >= at_:
                u_ = min(1.0, (tl - at_) / 0.12); sc_ = 1.0 + 0.8 * (1 - _out(u_))
                si = simg.resize((max(1, int(simg.width * sc_)), max(1, int(simg.height * sc_))), Image.BILINEAR) if sc_ != 1 else simg
                sx = float(stamp.get("x", 0.72)) * W; sy = float(stamp.get("y", 0.30)) * H
                crop = crop.convert("RGBA"); crop.alpha_composite(si, (int(min(max(sx - si.width / 2, 0), W - si.width)), int(min(max(sy - si.height / 2, 0), H - si.height)))); crop = crop.convert("RGB")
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
    global RANDOM_ANIMALS
    RANDOM_ANIMALS = bool(story.get("random_animals", True))
    global HYPE
    HYPE = story.get("style") == "hype"
    if story.get("chars") == "stick":  # our own stickman cast with costumes (flatstick.py), same geometry
        import flatstick
        global draw_char, STICK, R, LEG, TH, TW, HEADY, TOPY
        STICK = True
        def draw_char(who, *a_):
            base, outfit, team = (who.split("|") + [None, None])[:3]
            return flatstick.draw_char(base, *a_, cast=CAST, outfit=outfit or None, team=team or None)
        R, LEG, TH, TW, HEADY, TOPY = flatstick.R, flatstick.LEG, flatstick.TH, flatstick.TW, flatstick.HEADY, flatstick.TOPY
        FRAMING["wide"]["scale"] = 0.74; FRAMING["wide3"]["scale"] = 0.64; FRAMING["extrawide"]["scale"] = 0.50
        FRAMING["medium"]["scale"] = 1.75; FRAMING["medium2"]["scale"] = 1.15; FRAMING["close"]["scale"] = 2.30
    elif story.get("chars") == "egg":    # deadpan egg-head style with detailed clothes (flategg.py), same geometry
        import flategg
        draw_char = lambda *a_: flategg.draw_char(*a_, cast=CAST)
    elif story.get("chars") == "toon":   # glossy toon-3D character style (flattoon.py), same geometry
        import flattoon
        draw_char = lambda *a_: flattoon.draw_char(*a_, cast=CAST)
    elif story.get("chars") == "real":   # more realistic character style (flatreal.py)
        import flatreal
        draw_char = lambda *a_: flatreal.draw_char(*a_, cast=CAST)
        R, LEG, TH, TW, HEADY, TOPY = flatreal.R, flatreal.LEG, flatreal.TH, flatreal.TW, flatreal.HEADY, flatreal.TOPY
        FRAMING["close"]["scale"] = 2.55; FRAMING["medium"]["scale"] = 2.05; FRAMING["medium2"]["scale"] = 1.40
    with Pool(min(8, os.cpu_count() or 2)) as pool: files = pool.map(render_shot, jobs)
    if only: return
    # quick cross-dissolves when the location changes (or "trans": "dissolve"), durations unchanged
    for k in range(1, len(files)):
        tr = shots[k].get("trans") or ("dissolve" if shots[k].get("bg") != shots[k - 1].get("bg") else "cut")
        if tr != "dissolve": continue
        last = f"{wd}/last{k:02d}.png"; tmp = f"{wd}/d{k:02d}.mp4"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-sseof", "-0.05", "-i", files[k - 1], "-frames:v", "1", "-update", "1", last], check=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", files[k], "-loop", "1", "-t", "0.3", "-i", last, "-filter_complex",
                        "[1]format=rgba,fade=t=out:st=0:d=0.3:alpha=1[o];[0][o]overlay=eof_action=pass,format=yuv420p",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", str(FPS), tmp], check=True)
        os.replace(tmp, files[k])
    open(f"{wd}/list.txt", "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in files))
    open(f"{wd}/alist.txt", "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in segs))
    subprocess.run(f'ffmpeg -loglevel error -y -f concat -safe 0 -i "{wd}/list.txt" -c copy "{wd}/video.mp4"', shell=True, check=True)
    mood = story.get("music", "none")
    if mood and mood != "none":   # original synthesised background music, ducked under the voice (flatmusic.py)
        import flatmusic
        subprocess.run(f'ffmpeg -loglevel error -y -f concat -safe 0 -i "{wd}/alist.txt" -af "apad=pad_dur=0.6" -ar 44100 -ac 1 "{wd}/voice_full.wav"', shell=True, check=True)
        with wave.open(f"{wd}/voice_full.wav") as wf: v = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
        mus = flatmusic.make(len(v) / 44100, mood, seed=int(story.get("music_seed", 7)))
        mus = np.pad(mus, (0, max(0, len(v) - len(mus))))[:len(v)]
        act = np.abs(v) > 0.02
        vr = float(np.sqrt(np.mean(v[act] ** 2))) if act.any() else 0.1
        mr = float(np.sqrt(np.mean(mus ** 2))) or 1.0
        lvl = float(story.get("music_level", 0.20)) * vr / mr
        mix = v + flatmusic.duck(mus, v, depth=0.5, level=lvl)[:len(v)]
        mix = mix / max(1.0, float(np.max(np.abs(mix))) / 0.98)
        with wave.open(f"{wd}/mix.wav", "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(44100); wf.writeframes((mix * 32767).astype(np.int16).tobytes())
        subprocess.run(f'ffmpeg -loglevel error -y -i "{wd}/mix.wav" -af "loudnorm=I=-14:TP=-1.5" -ar 44100 -c:a aac -b:a 192k "{wd}/voice.m4a"', shell=True, check=True)
    else:
        subprocess.run(f'ffmpeg -loglevel error -y -f concat -safe 0 -i "{wd}/alist.txt" -af "apad=pad_dur=0.6,loudnorm=I=-14:TP=-1.5" -ar 44100 -c:a aac -b:a 192k "{wd}/voice.m4a"', shell=True, check=True)
    subprocess.run(f'ffmpeg -loglevel error -y -i "{wd}/video.mp4" -i "{wd}/voice.m4a" -map 0:v -map 1:a -c:v copy -c:a copy -shortest -movflags +faststart "{out}"', shell=True, check=True)
    print("done", out, flush=True)


if __name__ == "__main__":
    main()
