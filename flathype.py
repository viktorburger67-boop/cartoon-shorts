"""flathype.py - "hype meme edit" layer for flat.py (story.json: "style": "hype").

Visual only (no sound effects, no music):
  burst   - sunburst reaction background (comic/meme style) instead of the location
  lines   - animated speed lines around the edges (anime energy)
  shake   - screen shake that decays over ~0.45 s
  flash   - white flash on the cut (never on shot 1, so the thumbnail stays clean)
  pulse   - small zoom bump on every caption beat (automatic in hype style)
  stamp   - a big tilted sticker word that slams in ("!!!", "+8", "NOPE")
  tag     - a counter pill over a character's head that rolls from one number to another
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

INK = (22, 22, 26)
PALETTES = {
    "yellow": ((255, 222, 40), (255, 178, 0)),
    "red":    ((255, 96, 86), (226, 44, 52)),
    "blue":   ((96, 176, 255), (48, 118, 236)),
    "pink":   ((255, 136, 196), (236, 82, 160)),
    "green":  ((120, 222, 120), (60, 178, 90)),
    "purple": ((178, 128, 250), (128, 82, 222)),
    "orange": ((255, 170, 70), (244, 116, 30)),
}
FACE_COLOR = {"surprised": "yellow", "scared": "purple", "angry": "red", "laugh": "pink", "happy": "orange",
              "nervous": "blue", "sad": "blue", "smug": "green", "curious": "yellow"}
_FONTS = {}


def font(path, sz):
    if (path, sz) not in _FONTS: _FONTS[(path, sz)] = ImageFont.truetype(path, sz)
    return _FONTS[(path, sz)]


def burst_bg(w, h, color, seed, cy_frac=0.40):
    c1, c2 = PALETTES.get(color, PALETTES["yellow"])
    im = Image.new("RGB", (w, h), c1); d = ImageDraw.Draw(im)
    cx, cy = w / 2, h * cy_frac; n = 28; R = max(w, h) * 1.6
    rot = random.Random(seed).uniform(0, math.pi)
    for k in range(0, n, 2):
        a0 = rot + 2 * math.pi * k / n; a1 = rot + 2 * math.pi * (k + 1) / n
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=c2)
    # soft bright centre so the face pops
    glow = Image.new("L", (w, h), 0); g = ImageDraw.Draw(glow)
    for r in range(10, 0, -1):
        rr = max(w, h) * 0.05 * r
        g.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=int(150 * (1 - r / 10.5)))
    im = Image.composite(Image.new("RGB", (w, h), (255, 255, 240)), im, glow)
    # halftone dots in the corners (comic texture)
    d = ImageDraw.Draw(im)
    step = int(w / 26)
    for yy in range(0, h, step):
        for xx in range(0, w, step):
            dist = math.hypot((xx - cx) / w, (yy - cy) / h)
            rr = max(0.0, (dist - 0.45)) * step * 0.9
            if rr > 1: d.ellipse([xx - rr, yy - rr, xx + rr, yy + rr], fill=tuple(int(v * 0.82) for v in c2))
    return im


def speed_lines(w, h, seed, alpha=150):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = w / 2, h * 0.42; R = math.hypot(w, h) * 0.75
    for _ in range(70):
        a = rnd.uniform(0, 2 * math.pi)
        r_in = R * rnd.uniform(0.50, 0.78)
        wid = rnd.uniform(0.004, 0.012)
        p_in = (cx + r_in * math.cos(a), cy + r_in * math.sin(a) * 1.15)
        d.polygon([p_in, (cx + R * math.cos(a - wid), cy + R * math.sin(a - wid) * 1.15),
                   (cx + R * math.cos(a + wid), cy + R * math.sin(a + wid) * 1.15)], fill=INK + (alpha,))
    return im


def stamp_img(text, color, fpath, size=190, angle=-8):
    f = font(fpath, size)
    tw = int(f.getlength(text)) + 120; th = int(size * 1.6)
    im = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fill = PALETTES.get(color, PALETTES["red"])[0] if color != "white" else (255, 255, 255)
    d.text((60 + 8, 18 + 10), text, font=f, fill=(0, 0, 0, 110), stroke_width=26, stroke_fill=(0, 0, 0, 110))
    d.text((60, 18), text, font=f, fill=(255, 255, 255), stroke_width=26, stroke_fill=(255, 255, 255))
    d.text((60, 18), text, font=f, fill=fill, stroke_width=13, stroke_fill=INK)
    return im.rotate(angle, resample=Image.BICUBIC, expand=True)


def tag_img(text, fpath, size, color="red"):
    f = font(fpath, max(12, int(size)))
    tw = int(f.getlength(text)); pad = int(size * 0.45)
    bw, bh = tw + 2 * pad, int(size * 1.45)
    ow = max(3, int(size * 0.09))
    im = Image.new("RGBA", (bw + 2 * ow + 8, bh + 2 * ow + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fill = PALETTES.get(color, PALETTES["red"])[1]
    d.rounded_rectangle([ow + 6, ow + 8, bw + ow + 6, bh + ow + 8], radius=bh // 2, fill=(0, 0, 0, 90))
    d.rounded_rectangle([ow, ow, bw + ow, bh + ow], radius=bh // 2, fill=fill, outline=INK, width=ow)
    d.text((ow + pad, ow + (bh - size * 1.18) / 2), text, font=f, fill=(255, 255, 255), stroke_width=max(2, ow // 2), stroke_fill=INK)
    return im


def tag_text(tag, tl):
    """'LIES: {n}' with n rolling from `from` to `to` (starts at `at`, takes `roll` s); returns text, pop 0..1"""
    txt = tag.get("text", "{n}")
    if "{n}" not in txt: return txt, 0.0
    a = float(tag.get("from", tag.get("to", 0))); b = float(tag.get("to", a))
    at = float(tag.get("at", 0.25)); roll = float(tag.get("roll", 0.5))
    u = min(1.0, max(0.0, (tl - at) / max(0.05, roll)))
    n = int(round(a + (b - a) * u))
    pop = 0.0
    if a != b and 0 < tl - at < roll + 0.25:
        pop = max(0.0, 1 - ((tl - at) % max(0.05, roll / max(1, abs(b - a)))) / 0.12) if u < 1 else max(0.0, 1 - (tl - at - roll) / 0.25)
    return txt.replace("{n}", f"{n:,}"), pop


def affine(img, s, dx, dy):
    """zoom by s around the centre and shift by dx, dy (output px)"""
    W, H = img.size
    a = 1 / s
    return img.transform((W, H), Image.AFFINE, (a, 0, W / 2 - (W / 2 + dx) * a, 0, a, H / 2 - (H / 2 + dy) * a), resample=Image.BILINEAR)


def auto_fx(shot, i, fr):
    """default effects for a hype-style shot that doesn't list its own "fx" """
    fx = set()
    cam = shot.get("cam", "")
    cast = shot.get("cast", [])
    face = cast[0].get("face", "idle") if cast else "idle"
    if i == 0: fx |= {"lines", "shake"}
    if cam in ("punch", "whip_left", "whip_right"): fx |= {"shake"} | ({"flash"} if i else set())
    if fr == "close" and face in ("surprised", "scared", "angry", "laugh"): fx |= {"burst", "lines"}
    return fx


def rewind(img, tl, seed, fpath):
    """VHS rewind look: RGB split, glitch bands, scanlines, a blinking << REWIND tag"""
    a = np.asarray(img.convert("RGB")).astype(np.int16)
    out = a.copy()
    out[..., 0] = np.roll(a[..., 0], -10, axis=1); out[..., 2] = np.roll(a[..., 2], 10, axis=1)
    rnd = random.Random(seed)
    H, W = a.shape[:2]
    for _ in range(6):
        y = rnd.randint(0, H - 40); h = rnd.randint(8, 50); dx = rnd.randint(-60, 60)
        out[y:y + h] = np.roll(out[y:y + h], dx, axis=1)
    out[::4] = (out[::4] * 0.78).astype(np.int16)
    out = (out * 0.9 + np.array([10, 14, 40])).clip(0, 255)
    im = Image.fromarray(out.astype(np.uint8))
    if int(tl * 4) % 2 == 0:
        d = ImageDraw.Draw(im); f = font(fpath, 110)
        d.text((60, 300), "<< REWIND", font=f, fill=(255, 255, 255), stroke_width=10, stroke_fill=(20, 20, 30))
    return im
