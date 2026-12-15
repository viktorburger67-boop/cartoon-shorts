"""flatpaint.py - painterly outdoor backgrounds with depth for flat.py.

Kinds: desert, meadow, mountains, sea, village, farm, castle, city_park.
Soft gradient skies with lit clouds, hazy distance layers, a perspective ground with texture,
small details in the distance. Everything is generated in code (original art).
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

KINDS = ("desert", "meadow", "mountains", "sea", "village", "farm", "castle", "city_park", "battlefield", "courtyard", "throne", "forge", "cozy", "tent_inside")


def _noise(w, h, cell, rng):
    small = rng.random((max(2, h // cell + 2), max(2, w // cell + 2))).astype(np.float32)
    im = Image.fromarray((small * 255).astype(np.uint8)).resize((w + cell * 2, h + cell * 2), Image.BICUBIC)
    return np.asarray(im, np.float32)[:h, :w] / 255.0


def _mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _sky(W, H, hz, top, low, rng, clouds=7):
    y = np.linspace(0, 1, hz)[:, None]
    g = (np.array(top)[None, None, :] * (1 - y[..., None] ** 0.9) + np.array(low)[None, None, :] * y[..., None] ** 0.9)
    sky = np.repeat(g, W, axis=1)
    img = Image.fromarray(sky.astype(np.uint8)).convert("RGBA")
    for k in range(clouds):
        cw = rng.uniform(0.25, 0.55) * W; chh = cw * rng.uniform(0.28, 0.40)
        cx = rng.uniform(-0.1, 1.1) * W; cy = rng.uniform(0.06, 0.75) * hz
        sc = 0.55 + 0.45 * (1 - cy / hz)     # farther clouds (lower) are smaller
        cw *= sc; chh *= sc
        m = Image.new("L", (int(cw * 1.4), int(chh * 1.8)), 0); md = ImageDraw.Draw(m)
        for _ in range(14):
            r = rng.uniform(0.16, 0.30) * cw
            x = rng.uniform(0.25, 0.75) * cw * 1.4; yb = chh * 1.25
            yy = yb - rng.uniform(0.15, 0.9) * chh
            md.ellipse([x - r, yy - r * 0.8, x + r, min(yb, yy + r * 0.8)], fill=255)
        md.rectangle([0, chh * 1.25, m.width, m.height], fill=0)
        m = m.filter(ImageFilter.GaussianBlur(max(2, cw * 0.012)))
        a = np.asarray(m, np.float32) / 255
        vy = np.linspace(0, 1, m.height)[:, None]
        col = np.stack([255 - 40 * vy ** 1.6, 255 - 30 * vy ** 1.6, 255 - 12 * vy ** 1.6], -1) * np.ones((1, m.width, 1))
        ci = Image.fromarray(np.dstack([col, a * 255]).clip(0, 255).astype(np.uint8), "RGBA")
        img.alpha_composite(ci, (int(cx - m.width / 2), int(cy - m.height / 2)))
    return img


def _layer(img, W, H, base_y, amp, col, rng, rough=0.5, cell=None):
    """a far silhouette layer (hills / dunes / mountains)"""
    n = 400; xs = np.linspace(0, W, n)
    ph = [rng.uniform(0, 6.28) for _ in range(4)]
    ys = base_y - amp * (0.55 * np.sin(xs / W * 2.2 * math.pi + ph[0]) * 0.5 + 0.5) \
         - amp * rough * (0.5 + 0.5 * np.sin(xs / W * 7.1 * math.pi + ph[1])) * 0.35 \
         - amp * rough * (0.5 + 0.5 * np.sin(xs / W * 17 * math.pi + ph[2])) * 0.12
    pts = list(zip(xs, ys)) + [(W, H), (0, H)]
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    top = int(ys.min()); hgt = H - top
    vy = np.linspace(0, 1, H)[:, None]
    lit = np.array(col, np.float32); dark = lit * 0.86
    g = (lit[None, :] * (1 - np.clip((vy - top / H) * 3, 0, 1)) + dark[None, :] * np.clip((vy - top / H) * 3, 0, 1))
    ci = Image.fromarray(np.repeat(g[:, None, :], W, axis=1).astype(np.uint8)).convert("RGBA"); ci.putalpha(m)
    img.alpha_composite(ci)
    return ys


def _ground(img, W, H, hz, near, far, rng, kind):
    gh = H - hz
    yy, xx = np.mgrid[0:gh, 0:W].astype(np.float32)
    depth = 1.0 / (yy + 6)          # big far away, small near
    v = 4000 * depth                # distance coordinate
    u = (xx - W / 2) * depth * 30   # sideways coordinate shrinks with distance
    t = np.clip(yy / gh, 0, 1) ** 0.7
    base = np.array(far, np.float32)[None, None, :] * (1 - t[..., None]) + np.array(near, np.float32)[None, None, :] * t[..., None]
    nz = _noise(W, gh, 60, rng) - 0.5
    if kind == "desert":     # wind ripples converging to the horizon
        rip = np.sin(v * 1.6 + u * 0.10 + nz * 1.5) * 0.5 + 0.5
        shade = 1 - 0.13 * rip ** 3 - 0.03 * nz
    elif kind in ("meadow", "farm", "village", "castle", "city_park", "mountains"):
        stripes = np.sin(u * 0.5 + nz * 3) * 0.5 + 0.5 if kind == "farm" else 0.5 + 0 * u
        blades = _noise(W, gh, 6, rng)
        shade = 1 + 0.10 * (nz) + 0.07 * (blades - 0.5) * t - (0.08 * stripes * t if kind == "farm" else 0)
    elif kind == "sea":
        waves = np.sin(v * 1.3 + np.sin(u * 0.08) * 2 + nz * 4) * 0.5 + 0.5
        shade = 1 - 0.12 * waves + 0.06 * nz
    else:
        shade = 1 + 0.05 * nz
    g = (base * shade[..., None]).clip(0, 255).astype(np.uint8)
    gi = Image.fromarray(g).convert("RGBA")
    img.alpha_composite(gi, (0, hz))
    if kind == "sea":          # sparkles
        d = ImageDraw.Draw(img)
        for _ in range(260):
            y = hz + gh * rng.random() ** 2.2 * 0.55; x = rng.uniform(0, W); L = 6 + (y - hz) * 0.08
            d.line([(x - L, y), (x + L, y)], fill=(255, 255, 255, 160), width=max(1, int(1 + (y - hz) * 0.01)))


def _tree(d, x, y, sz, col, rng):
    d.rectangle([x - sz * 0.06, y - sz * 0.5, x + sz * 0.06, y], fill=(110, 80, 56))
    for k in range(3):
        r = sz * (0.42 - k * 0.07); cx = x + rng.uniform(-0.08, 0.08) * sz; cy = y - sz * (0.75 + k * 0.22)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=_mix(col, (255, 255, 230), 0.08 * k))
    d.ellipse([x - sz * 0.25, y - sz * 1.25, x - sz * 0.02, y - sz * 1.05], fill=_mix(col, (255, 255, 240), 0.28))


def _house(d, x, y, sz, wall, roof):
    w, h = sz, sz * 0.7
    d.rectangle([x - w / 2, y - h, x + w / 2, y], fill=wall)
    d.rectangle([x + w * 0.12, y - h, x + w / 2, y], fill=_mix(wall, (40, 40, 60), 0.18))
    d.polygon([(x - w * 0.62, y - h), (x, y - h - sz * 0.55), (x + w * 0.62, y - h)], fill=roof)
    d.rectangle([x - w * 0.12, y - h * 0.5, x + w * 0.06, y], fill=(110, 76, 52))
    d.rectangle([x - w * 0.38, y - h * 0.75, x - w * 0.2, y - h * 0.55], fill=(250, 230, 160))


def bg_image(kind, seed, W, H):
    rng = random.Random(seed * 101 + KINDS.index(kind) if kind in KINDS else seed)
    nrg = np.random.default_rng(seed * 7 + 3)
    hz = int(H * 0.60)
    pal = {
        "desert":    dict(top=(72, 140, 214), low=(206, 226, 238), near=(230, 186, 128), far=(238, 212, 170), hills=[(226, 196, 150), (214, 176, 124)]),
        "meadow":    dict(top=(70, 146, 220), low=(214, 232, 242), near=(108, 172, 76), far=(160, 200, 120), hills=[(150, 186, 160), (110, 164, 100)]),
        "mountains": dict(top=(60, 126, 204), low=(210, 228, 240), near=(104, 160, 80), far=(150, 190, 120), hills=[(150, 170, 196), (120, 150, 120)]),
        "sea":       dict(top=(64, 144, 222), low=(214, 234, 246), near=(48, 132, 190), far=(120, 186, 222), hills=[(150, 190, 200)]),
        "village":   dict(top=(84, 150, 222), low=(226, 236, 240), near=(116, 176, 82), far=(170, 206, 130), hills=[(160, 190, 170), (120, 170, 104)]),
        "farm":      dict(top=(90, 158, 226), low=(236, 236, 220), near=(196, 170, 80), far=(206, 196, 120), hills=[(170, 196, 160), (140, 176, 100)]),
        "castle":    dict(top=(98, 140, 200), low=(236, 222, 210), near=(110, 160, 80), far=(166, 196, 130), hills=[(170, 180, 190), (124, 160, 110)]),
        "battlefield": dict(top=(76, 146, 220), low=(222, 234, 240), near=(112, 168, 78), far=(170, 200, 130), hills=[(160, 180, 196), (124, 164, 110)]),
        "courtyard": dict(top=(84, 150, 224), low=(226, 236, 242), near=(196, 186, 168), far=(214, 206, 190), hills=[(160, 180, 200)]),
        "throne": dict(top=(0, 0, 0), low=(0, 0, 0), near=(0, 0, 0), far=(0, 0, 0), hills=[]),
        "cozy": dict(top=(0, 0, 0), low=(0, 0, 0), near=(0, 0, 0), far=(0, 0, 0), hills=[]),
        "forge": dict(top=(0, 0, 0), low=(0, 0, 0), near=(0, 0, 0), far=(0, 0, 0), hills=[]),
        "tent_inside": dict(top=(0, 0, 0), low=(0, 0, 0), near=(0, 0, 0), far=(0, 0, 0), hills=[]),
        "city_park": dict(top=(80, 150, 224), low=(226, 236, 242), near=(112, 176, 84), far=(150, 196, 120), hills=[(176, 188, 204)]),
    }[kind]
    if kind in ("throne", "forge", "cozy", "tent_inside"): return _interior(kind, W, H, rng, nrg)
    img = _sky(W, H, hz + 40, pal["top"], pal["low"], rng)
    full = Image.new("RGBA", (W, H), pal["low"] + (255,)); full.alpha_composite(img); img = full
    d = ImageDraw.Draw(img)
    if kind == "mountains":
        ys = _layer(img, W, H, hz - 10, H * 0.26, (158, 176, 204), rng, rough=1.0)
        # snow caps on the far range
        snow = Image.new("L", (W, H), 0); sd = ImageDraw.Draw(snow)
        xs = np.linspace(0, W, len(ys))
        sd.polygon(list(zip(xs, ys)) + [(W, H), (0, H)], fill=255)
        snowline = ys.min() + (hz - ys.min()) * 0.33
        sd.rectangle([0, snowline, W, H], fill=0)
        img.paste(Image.new("RGBA", (W, H), (246, 250, 255, 255)), (0, 0), snow.filter(ImageFilter.GaussianBlur(2)))
        d = ImageDraw.Draw(img)
    if kind == "city_park":
        for k in range(18):   # far skyline
            x = rng.uniform(0, W); w = rng.uniform(0.05, 0.11) * W; h = rng.uniform(0.06, 0.18) * H
            col = _mix((150, 168, 196), pal["low"], rng.uniform(0.1, 0.4))
            d.rectangle([x, hz - h, x + w, hz + 4], fill=col)
            for wy in range(int(hz - h + 14), int(hz), 26):
                for wx in range(int(x + 10), int(x + w - 10), 24): d.rectangle([wx, wy, wx + 8, wy + 10], fill=_mix(col, (255, 255, 255), 0.35))
    for i, hc in enumerate(pal["hills"]):
        if kind == "sea" and i == 0:
            _layer(img, W, H, hz + 2, H * 0.04, _mix(hc, pal["low"], 0.35), rng, rough=0.3); continue
        _layer(img, W, H, hz + 8 + i * 14, H * (0.07 - 0.02 * i) * (1.6 if kind == "desert" else 1), _mix(hc, pal["low"], 0.35 - 0.15 * i), rng, rough=0.6)
    d = ImageDraw.Draw(img)
    if kind == "castle":
        cx = W * 0.62; cy = hz + 4; s = H * 0.12; col = (176, 170, 168); dk = (150, 144, 142)
        d.rectangle([cx - s * 0.9, cy - s * 0.55, cx + s * 0.9, cy], fill=col)
        for tx in (-0.9, 0.9, 0):
            tw = s * 0.22; th = s * (1.1 if tx == 0 else 0.85)
            d.rectangle([cx + tx * s - tw, cy - th, cx + tx * s + tw, cy], fill=dk if tx > 0 else col)
            d.polygon([(cx + tx * s - tw * 1.2, cy - th), (cx + tx * s, cy - th - s * 0.4), (cx + tx * s + tw * 1.2, cy - th)], fill=(170, 60, 64))
            d.line([(cx + tx * s, cy - th - s * 0.4), (cx + tx * s, cy - th - s * 0.62)], fill=(80, 70, 70), width=3)
            d.polygon([(cx + tx * s, cy - th - s * 0.62), (cx + tx * s + s * 0.18, cy - th - s * 0.56), (cx + tx * s, cy - th - s * 0.50)], fill=(230, 200, 70))
        for k in range(-7, 8):
            d.rectangle([cx + k * s * 0.12 - s * 0.04, cy - s * 0.62, cx + k * s * 0.12 + s * 0.04, cy - s * 0.55], fill=col)
    if kind == "courtyard":       # castle walls far back with towers and flags
        wy = hz + 6; col = (190, 184, 176)
        d.rectangle([0, wy - H * 0.09, W, wy], fill=col)
        for x in range(0, W, 46): d.rectangle([x, wy - H * 0.09 - 22, x + 26, wy - H * 0.09], fill=col)
        for tx in (0.12, 0.5, 0.88):
            x = tx * W; tw_ = W * 0.07; th_ = H * 0.17
            d.rectangle([x - tw_, wy - th_, x + tw_, wy], fill=(176, 170, 164))
            d.polygon([(x - tw_ * 1.2, wy - th_), (x, wy - th_ - H * 0.07), (x + tw_ * 1.2, wy - th_)], fill=(60, 80, 140) if tx != 0.5 else (170, 50, 56))
            d.line([(x, wy - th_ - H * 0.07), (x, wy - th_ - H * 0.1)], fill=(80, 70, 70), width=4)
            d.polygon([(x, wy - th_ - H * 0.1), (x + W * 0.05, wy - th_ - H * 0.09), (x, wy - th_ - H * 0.08)], fill=(220, 60, 60) if tx < 0.5 else (40, 150, 150))
            d.rectangle([x - 12, wy - th_ * 0.6, x + 12, wy - th_ * 0.45], fill=(60, 50, 50))
    _ground(img, W, H, hz, pal["near"], pal["far"], nrg, kind)
    if kind == "courtyard":       # stone tiles in perspective
        dd = ImageDraw.Draw(img); gh = H - hz
        for k in range(1, 26):
            y = hz + gh * (k / 26) ** 2.2
            dd.line([(0, y), (W, y)], fill=(160, 150, 136), width=max(1, int(1 + 4 * k / 26)))
        for k in range(-30, 31):
            dd.line([(W / 2 + k * W * 0.012, hz), (W / 2 + k * W * 0.11, H)], fill=(160, 150, 136), width=3)
    if kind == "battlefield":     # two armies in perspective blocks of tiny soldiers + banners
        dd = ImageDraw.Draw(img); gh = H - hz
        for side, col, hcol in ((-1, (196, 50, 50), (150, 150, 160)), (1, (40, 140, 140), (150, 150, 160))):
            for row in range(16):
                f = 0.01 + row * 0.022; y = hz + gh * f ** 1.0 * 0.9 + 6
                sz = 3 + 60 * f ** 1.3
                n = int(8 + 18 * (1 - f))
                x0 = W / 2 + side * (W * 0.05 + W * 0.35 * f)
                for k in range(n):
                    x = x0 + side * k * sz * 1.25
                    if x < -20 or x > W + 20: continue
                    dd.rectangle([x - sz * 0.35, y - sz * 1.4, x + sz * 0.35, y - sz * 0.5], fill=col)
                    dd.ellipse([x - sz * 0.33, y - sz * 2.0, x + sz * 0.33, y - sz * 1.35], fill=(246, 246, 244))
                    dd.chord([x - sz * 0.36, y - sz * 2.08, x + sz * 0.36, y - sz * 1.5], 180, 360, fill=hcol)
                    if k % 3 == 0: dd.line([(x + sz * 0.45, y - sz * 0.4), (x + sz * 0.45, y - sz * 2.6)], fill=(110, 86, 60), width=max(1, int(sz * 0.08)))
            for k in range(4):
                f = 0.05 + k * 0.08; y = hz + gh * f * 0.9; x = W / 2 + side * (W * 0.08 + W * 0.30 * f); hh = 30 + 300 * f
                dd.line([(x, y), (x, y - hh)], fill=(110, 86, 60), width=max(2, int(hh * 0.025)))
                dd.polygon([(x, y - hh), (x + side * hh * 0.35, y - hh), (x + side * hh * 0.35, y - hh * 0.62), (x, y - hh * 0.62)], fill=col)
        # the dirt road between them
        p = Image.new("L", (W, H), 0); ImageDraw.Draw(p).polygon([(W * 0.49, hz), (W * 0.51, hz), (W * 0.62, H), (W * 0.38, H)], fill=130)
        img.paste(Image.new("RGBA", (W, H), (196, 170, 124, 255)), (0, 0), p.filter(ImageFilter.GaussianBlur(3)))
    d = ImageDraw.Draw(img)
    # distant details with perspective (smaller and hazier near the horizon)
    def far_y(f): return hz + (H - hz) * (f ** 2.2) * 0.35
    if kind in ("meadow", "village", "farm", "castle", "city_park", "mountains"):
        for k in range(rng.randint(6, 11)):
            f = rng.uniform(0.02, 0.5); y = far_y(f); sz = 30 + 260 * f ** 1.5
            _tree(d, rng.uniform(0, W), y, sz, _mix((70, 140, 70), pal["low"], 0.5 * (1 - f)), rng)
    if kind == "village":
        for k in range(7):
            f = rng.uniform(0.02, 0.35); y = far_y(f); sz = 40 + 300 * f ** 1.4
            _house(d, rng.uniform(0.05, 0.95) * W, y, sz, _mix(rng.choice([(236, 222, 196), (226, 206, 176), (240, 236, 226)]), pal["low"], 0.35 * (1 - f)),
                   _mix(rng.choice([(190, 80, 64), (150, 90, 70), (110, 120, 150)]), pal["low"], 0.35 * (1 - f)))
        # a dirt path to the horizon
        p = Image.new("L", (W, H), 0); ImageDraw.Draw(p).polygon([(W * 0.47, hz), (W * 0.53, hz), (W * 0.86, H), (W * 0.30, H)], fill=150)
        img.paste(Image.new("RGBA", (W, H), (206, 180, 136, 255)), (0, 0), p.filter(ImageFilter.GaussianBlur(4)))
    if kind == "farm":
        _house(d, W * 0.22, far_y(0.18), 150, (190, 60, 56), (120, 50, 46))
        for k in range(14):     # fence posts in perspective
            f = 0.15 + k * 0.06; y = far_y(f) + 40; x = W * (0.55 + k * 0.035 * (1 + f))
            d.rectangle([x - 2 - 8 * f, y - 14 - 70 * f, x + 2 + 8 * f, y], fill=(150, 112, 74))
    if kind == "desert":
        for k in range(rng.randint(2, 4)):     # tiny cacti / rocks
            f = rng.uniform(0.05, 0.4); y = far_y(f); sz = 20 + 160 * f
            x = rng.uniform(0, W)
            d.rounded_rectangle([x - sz * 0.12, y - sz, x + sz * 0.12, y], radius=int(sz * 0.12), fill=_mix((90, 150, 80), pal["low"], 0.4 * (1 - f)))
            d.rounded_rectangle([x - sz * 0.38, y - sz * 0.7, x - sz * 0.2, y - sz * 0.35], radius=int(sz * 0.08), fill=_mix((90, 150, 80), pal["low"], 0.4 * (1 - f)))
    if kind == "sea":     # beach in the front
        b = Image.new("L", (W, H), 0); bd = ImageDraw.Draw(b)
        pts = [(x, H * 0.78 + math.sin(x / W * 6) * H * 0.012) for x in np.linspace(0, W, 60)]
        bd.polygon(pts + [(W, H), (0, H)], fill=255)
        sand = Image.new("RGBA", (W, H), (236, 210, 160, 255))
        img.paste(sand, (0, 0), b.filter(ImageFilter.GaussianBlur(3)))
        d = ImageDraw.Draw(img)
        d.line(pts, fill=(250, 250, 255), width=8)
    # soft painterly finish: a touch of blur, warm light from the top left, vignette
    img = img.convert("RGB").filter(ImageFilter.GaussianBlur(1.1))
    a = np.asarray(img, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    light = 1.0 + 0.06 * (1 - (xx / W * 0.6 + yy / H * 0.4))
    vig = 1 - 0.18 * (((xx / W - 0.5) * 1.6) ** 2 + ((yy / H - 0.45) * 1.2) ** 2)
    a = a * (light * vig)[..., None]
    a[..., 0] += 4; a[..., 2] -= 2
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def _interior(kind, W, H, rng, nrg):
    """warm-lit interiors with perspective: a throne room or a blacksmith's forge"""
    hz = int(H * 0.62)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(img)
    if kind == "cozy":
        wall, wall2, floor = (226, 196, 150), (214, 180, 134), (160, 110, 70)
    elif kind == "tent_inside":
        wall, wall2, floor = (214, 92, 70), (246, 214, 160), (214, 164, 104)
    elif kind == "throne":
        wall, wall2, floor = (150, 140, 160), (120, 110, 132), (150, 120, 100)
    else:
        wall, wall2, floor = (96, 70, 58), (70, 50, 44), (90, 70, 56)
    # back wall with stone blocks
    d.rectangle([0, 0, W, hz], fill=wall)
    bh = 60
    for r_ in (range(0, hz // bh + 1) if kind not in ("cozy", "tent_inside") else []):
        off = (r_ % 2) * 70
        for x in range(-140 + off, W, 140):
            d.rectangle([x + 3, r_ * bh + 3, x + 137, r_ * bh + bh - 3], fill=_mix(wall, wall2, rng.uniform(0.0, 0.5)))
    # floor in perspective
    gh = H - hz
    yy, xx = np.mgrid[0:gh, 0:W].astype(np.float32)
    t = (yy / gh)
    base = np.array(floor, np.float32)[None, None, :] * (0.75 + 0.35 * t[..., None])
    planks = (np.sin((xx - W / 2) / (yy + 30) * 60) > 0.92).astype(np.float32)
    base *= (1 - 0.18 * planks)[..., None]
    img.alpha_composite(Image.fromarray(base.clip(0, 255).astype(np.uint8)).convert("RGBA"), (0, hz))
    d = ImageDraw.Draw(img)
    if kind == "cozy":
        for x in range(0, W, 90): d.rectangle([x, 0, x + 40, hz], fill=wall2)          # wallpaper stripes
        d.rectangle([0, hz - 70, W, hz], fill=(190, 140, 96))                              # skirting board
        wx = W * 0.22; d.rectangle([wx - 190, 300, wx + 190, 900], fill=(40, 60, 120))     # night window with snow
        for k in range(60): x = wx + rng.uniform(-180, 180); y = rng.uniform(310, 890); d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(240, 244, 255))
        d.rectangle([wx - 190, 300, wx + 190, 900], outline=(250, 246, 236), width=26); d.line([(wx, 300), (wx, 900)], fill=(250, 246, 236), width=16)
        fx, fy = W * 0.70, hz + 4                                                          # fireplace
        d.rectangle([fx - 260, fy - 520, fx + 260, fy], fill=(170, 96, 70)); d.rectangle([fx - 300, fy - 560, fx + 300, fy - 500], fill=(240, 230, 210))
        d.chord([fx - 170, fy - 400, fx + 170, fy + 60], 180, 360, fill=(40, 22, 18)); d.rectangle([fx - 170, fy - 170, fx + 170, fy], fill=(40, 22, 18))
        for k in range(18):
            x = fx + rng.uniform(-130, 130); h_ = rng.uniform(70, 200)
            d.polygon([(x - 34, fy), (x, fy - h_), (x + 34, fy)], fill=rng.choice([(255, 160, 40), (255, 210, 80), (250, 110, 30)]))
        for k in range(4): d.rectangle([fx - 250 + k * 140, fy - 640, fx - 190 + k * 140, fy - 560], fill=rng.choice([(200, 50, 50), (50, 140, 90), (230, 190, 70)]))
        tx, ty = W * 0.42, hz + 20                                                         # christmas tree
        for k in range(4):
            w_ = 300 - k * 60; y0 = ty - k * 150
            d.polygon([(tx - w_, y0), (tx, y0 - 260), (tx + w_, y0)], fill=(46, 130 - k * 6, 70))
        for k in range(26):
            a_ = rng.uniform(0, 1); y = ty - a_ * 560; xw = (1 - a_) * 260
            x = tx + rng.uniform(-xw, xw); d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=rng.choice([(255, 220, 80), (240, 70, 70), (90, 170, 255), (255, 255, 255)]))
        d.polygon([(tx, ty - 760), (tx + 34, ty - 690), (tx - 34, ty - 690)], fill=(255, 220, 80))
        d.rectangle([tx - 30, ty, tx + 30, ty + 60], fill=(110, 76, 50))
        glow_pts = [(0.70, 0.52), (0.42, 0.45)]
    elif kind == "tent_inside":      # striped cloth fanning out from the pole, lanterns, rugs and cushions
        ax_, ay_ = W * 0.5, -H * 0.10
        for k in range(22):
            x0, x1 = -W * 0.6 + k * W * 0.1, -W * 0.5 + k * W * 0.1
            d.polygon([(ax_, ay_), (x0, hz), (x1, hz)], fill=wall if k % 2 else wall2)
        for k in range(14):
            x = k * W / 13 - 60; d.chord([x - 10, H * 0.25 - 60, x + W / 13 + 10, H * 0.25 + 60], 0, 180, fill=(250, 206, 90) if k % 2 else (60, 130, 140))
        d.rectangle([W * 0.5 - 16, 0, W * 0.5 + 16, hz + 10], fill=(128, 84, 52))
        d.ellipse([W * 0.06, hz + 130, W * 0.94, hz + 560], fill=(150, 46, 62)); d.ellipse([W * 0.12, hz + 170, W * 0.88, hz + 520], fill=(226, 170, 70)); d.ellipse([W * 0.18, hz + 205, W * 0.82, hz + 485], fill=(170, 56, 70))
        for x, col in ((0.10, (60, 130, 140)), (0.24, (226, 170, 70)), (0.78, (120, 70, 150)), (0.92, (60, 130, 140))):
            d.rounded_rectangle([x * W - 120, hz - 70, x * W + 120, hz + 60], radius=56, fill=col)
        for x in (0.20, 0.80):
            d.line([(x * W, 0), (x * W, H * 0.36)], fill=(90, 60, 40), width=8)
            d.rounded_rectangle([x * W - 46, H * 0.36, x * W + 46, H * 0.36 + 130], radius=24, fill=(255, 224, 120), outline=(90, 60, 40), width=10)
        glow_pts = [(0.20, 0.38), (0.80, 0.38), (0.5, 0.62)]
    elif kind == "throne":
        # red carpet to the throne
        d.polygon([(W * 0.42, hz), (W * 0.58, hz), (W * 0.80, H), (W * 0.20, H)], fill=(170, 36, 46))
        d.line([(W * 0.42, hz), (W * 0.20, H)], fill=(230, 190, 70), width=8); d.line([(W * 0.58, hz), (W * 0.80, H)], fill=(230, 190, 70), width=8)
        tx, ty = W * 0.5, hz + 8
        d.rectangle([tx - 110, ty - 420, tx + 110, ty], fill=(200, 150, 50))
        d.rectangle([tx - 80, ty - 380, tx + 80, ty - 120], fill=(170, 36, 46))
        d.polygon([(tx - 110, ty - 420), (tx, ty - 500), (tx + 110, ty - 420)], fill=(220, 170, 60))
        for bx, col in ((0.18, (200, 52, 52)), (0.82, (200, 52, 52)), (0.34, (230, 190, 70)), (0.66, (230, 190, 70))):
            x = bx * W
            d.rectangle([x - 70, 80, x + 70, hz - 160], fill=col)
            d.polygon([(x - 70, hz - 160), (x, hz - 100), (x + 70, hz - 160)], fill=col)
            d.ellipse([x - 40, 250, x + 40, 330], fill=(250, 240, 210))
        glow_pts = [(0.08, 0.30), (0.92, 0.30)]
    else:
        # the furnace: a brick arch with fire
        fx, fy = W * 0.5, hz - 60
        d.rectangle([fx - 320, fy - 520, fx + 320, hz + 10], fill=(120, 70, 56))
        for r_ in range(0, 12):
            for x in range(int(fx - 320) + (r_ % 2) * 40, int(fx + 320), 80):
                d.rectangle([x + 2, fy - 520 + r_ * 44 + 2, x + 76, fy - 520 + r_ * 44 + 40], fill=_mix((150, 84, 62), (110, 60, 50), rng.random()))
        d.chord([fx - 210, fy - 380, fx + 210, fy + 40], 180, 360, fill=(40, 20, 18)); d.rectangle([fx - 210, fy - 170, fx + 210, fy + 10], fill=(40, 20, 18))
        for k in range(26):
            x = fx + rng.uniform(-170, 170); h_ = rng.uniform(80, 240)
            d.polygon([(x - 40, fy + 10), (x, fy + 10 - h_), (x + 40, fy + 10)], fill=rng.choice([(255, 160, 40), (255, 210, 80), (250, 110, 30)]))
        for k in range(6):   # tools on the wall
            x = W * (0.08 + k * 0.05); d.line([(x, 200), (x, 420)], fill=(110, 80, 56), width=10); d.rectangle([x - 26, 180, x + 26, 220], fill=(90, 96, 108))
        glow_pts = [(0.5, 0.52)]
    img = img.convert("RGB").filter(ImageFilter.GaussianBlur(1.0))
    a = np.asarray(img, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    glow = np.zeros((H, W), np.float32)
    for gx, gy in glow_pts:
        glow += np.exp(-(((xx / W - gx) * 1.4) ** 2 + ((yy / H - gy) * 1.0) ** 2) / 0.03)
    warm = np.array([255, 170, 80], np.float32)
    a = a * (0.72 + 0.45 * glow[..., None]) + warm[None, None, :] * 0.18 * glow[..., None]
    vig = 1 - 0.30 * (((xx / W - 0.5) * 1.6) ** 2 + ((yy / H - 0.5) * 1.2) ** 2)
    a = a * vig[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))
