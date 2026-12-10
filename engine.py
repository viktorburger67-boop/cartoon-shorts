#!/usr/bin/env python3
# Cartoon 2.5D engine, part 1: drawing helpers + cast
import json, os, sys, math, random, subprocess, wave, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
LW, LH = int(W * 1.5), int(H * 1.12)
INK = (42, 28, 48)
OUT = 10
FONTS = ["/usr/share/fonts/truetype/google-fonts/ofl/luckiestguy/LuckiestGuy-Regular.ttf",
         "/usr/share/fonts/truetype/google-fonts/ofl/comicrelief/ComicRelief-Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
FONT = next((f for f in FONTS if os.path.exists(f)), None) or glob.glob("/usr/share/fonts/**/*.ttf", recursive=True)[0]

def sh(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.returncode: sys.exit(f"FAILED: {cmd}\n{r.stderr[-1500:]}")
    return r.stdout

def clamp(v, a, b): return max(a, min(b, v))
def ease(t): t = clamp(t, 0, 1); return t * t * (3 - 2 * t)
def back(t):
    t = clamp(t, 0, 1); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

S = 2
STYLE = "classic"   # classic | people | blocky | toon  (set from story.json "style")
def E(d, box, fill, w=OUT):
    d.ellipse([v * S for v in box], fill=fill, outline=INK, width=int(w * S))
def R(d, box, fill, r=20, w=OUT):
    d.rounded_rectangle([v * S for v in box], radius=r * S, fill=fill, outline=INK, width=int(w * S))
def P(d, pts, fill, w=OUT):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill, outline=INK, width=int(w * S))
def L(d, pts, col=INK, w=OUT):
    d.line([(x * S, y * S) for x, y in pts], fill=col, width=int(w * S), joint="curve")
    for x, y in (pts[0], pts[-1]):
        r = w * S / 2; d.ellipse([x * S - r, y * S - r, x * S + r, y * S + r], fill=col)
def A(d, box, a0, a1, w=OUT, col=INK):
    d.arc([v * S for v in box], a0, a1, fill=col, width=int(w * S))
def LIMB(d, a, b, col, w):
    L(d, [a, b], INK, w + 16); L(d, [a, b], col, w)
def canvas(w, h): im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); return im, ImageDraw.Draw(im, "RGBA")
def down(im): return im.resize((im.width // S, im.height // S), Image.LANCZOS)

def face(d, cx, cy, sc, kind, blink, eyecol=(255, 255, 255), pupil=INK):
    ex = 46 * sc; ey = cy; er = 26 * sc
    for sx in (-1, 1):
        x = cx + sx * ex
        if blink or kind == "sleepy":
            A(d, [x - er, ey - er * .6, x + er, ey + er * .6], 20, 160, 8 * sc)
            continue
        big = 1.25 if kind in ("scared", "surprised") else 1.0
        E(d, [x - er * .85 * big, ey - er * big, x + er * .85 * big, ey + er * big], eyecol, int(7 * sc))
        pr = er * (.32 if kind == "scared" else .5)
        px = x + (10 * sc if kind == "curious" else 0)
        d.ellipse([(px - pr) * S, (ey - pr + 4 * sc) * S, (px + pr) * S, (ey + pr + 4 * sc) * S], fill=pupil)
        d.ellipse([(px + pr * .05) * S, (ey - pr * .7) * S, (px + pr * .65) * S, (ey - pr * .1) * S], fill=(255, 255, 255))
        if kind in ("scared", "surprised"):
            L(d, [(x - er * .8, ey - er * 1.6 - (6 if sx < 0 else 0)), (x + er * .8, ey - er * 1.6 - (6 if sx > 0 else 0))], INK, 7 * sc)
        elif kind == "curious" and sx > 0:
            L(d, [(x - er * .8, ey - er * 1.7), (x + er * .8, ey - er * 1.4)], INK, 7 * sc)
    my = cy + 58 * sc; mw = 34 * sc
    if kind in ("happy", "curious"):
        A(d, [cx - mw, my - mw * .9, cx + mw, my + mw * .5], 20, 160, 8 * sc)
    elif kind == "laugh":
        d.chord([(cx - mw * 1.2) * S, (my - mw * .6) * S, (cx + mw * 1.2) * S, (my + mw * 1.3) * S], 0, 180, fill=(150, 40, 60), outline=INK, width=int(7 * sc * S))
        d.ellipse([(cx - mw * .5) * S, (my + mw * .3) * S, (cx + mw * .5) * S, (my + mw * 1.1) * S], fill=(240, 110, 120))
    elif kind == "scared":
        L(d, [(cx - mw + i * mw / 3, my + (8 if i % 2 else -2) * sc) for i in range(7)], INK, 7 * sc)
    elif kind == "surprised":
        E(d, [cx - 16 * sc, my - 14 * sc, cx + 16 * sc, my + 26 * sc], (150, 40, 60), int(7 * sc))
    elif kind == "sleepy":
        E(d, [cx - 10 * sc, my - 6 * sc, cx + 10 * sc, my + 14 * sc], (150, 40, 60), int(6 * sc))
    if kind in ("happy", "laugh", "curious"):
        for sx in (-1, 1):
            d.ellipse([(cx + sx * 78 * sc - 18 * sc) * S, (cy + 30 * sc) * S, (cx + sx * 78 * sc + 18 * sc) * S, (cy + 46 * sc) * S], fill=(255, 140, 150, 160))

ARMS = {"down": [(150, 120), (150, 120)], "up": [(-60, -170), (-60, -170)], "wave": [(150, 120), (-40, -180)],
        "cover": [(0, 0), (0, 0)], "point": [(150, 120), (190, -40)]}

KIDS = {"kid": dict(skin=(255, 214, 178), hair=(120, 70, 40), shirt=(80, 170, 240), pants=(60, 70, 120), style="short"),
        "kid2": dict(skin=(200, 140, 100), hair=(40, 28, 30), shirt=(250, 120, 160), pants=(110, 60, 140), style="puffs")}

def draw_kid(spec, kind, blink, arms):
    im, d = canvas(600, 900); cx = 300
    for sx in (-1, 1):
        R(d, [cx + sx * 40 - 26, 700, cx + sx * 40 + 26, 860], spec["pants"], 14)
        E(d, [cx + sx * 46 - 44, 838, cx + sx * 46 + 44, 884], (70, 60, 70))
    sh_y = 560
    for sx, (ex, ey) in zip((-1, 1), ARMS.get(arms, ARMS["down"])):
        hx, hy = cx + sx * (130 + (ex > 0) * 10), sh_y + ey
        if arms == "cover": hx, hy = cx + sx * 40, 420
        LIMB(d, (cx + sx * 85, sh_y), (hx, hy), spec["shirt"], 28)
        E(d, [hx - 26, hy - 26, hx + 26, hy + 26], spec["skin"], 8)
    R(d, [cx - 110, 520, cx + 110, 730], spec["shirt"], 60)
    hy = 360
    if spec["style"] == "puffs":
        for sx in (-1, 1): E(d, [cx + sx * 175 - 70, hy - 210, cx + sx * 175 + 70, hy - 70], spec["hair"])
    E(d, [cx - 175, hy - 190, cx + 175, hy + 170], spec["skin"])
    top = hy + (90 if spec["style"] == "short" else 60)
    d.chord([(cx - 175) * S, (hy - 190) * S, (cx + 175) * S, top * S], 180, 360, fill=spec["hair"], outline=INK, width=OUT * S)
    if spec["style"] == "short": P(d, [(cx - 60, hy - 200), (cx - 10, hy - 250), (cx + 10, hy - 190)], spec["hair"])
    face(d, cx, hy + 10, 1.25, kind, blink)
    if arms == "cover":
        for sx in (-1, 1): E(d, [cx + sx * 40 - 30, 400, cx + sx * 40 + 30, 460], spec["skin"], 8)
    return down(im)

STICKS = {"stick": dict(acc=(235, 70, 70), hat=False), "stick2": dict(acc=(70, 150, 245), hat=True),
          "stick3": dict(acc=(80, 190, 110), hat=False), "stick4": dict(acc=(250, 190, 50), hat=True),
          "stick5": dict(acc=(160, 100, 220), hat=False), "stick6": dict(acc=(250, 130, 60), hat=True),
          "stick7": dict(acc=(60, 190, 200), hat=True), "stick8": dict(acc=(240, 120, 180), hat=False)}

def draw_stick(spec, kind, blink, arms):
    im, d = canvas(600, 900); cx = 300; neck, hip = 470, 690
    for sx in (-1, 1):
        LIMB(d, (cx, hip), (cx + sx * 85, 860), (250, 248, 240), 10)
        E(d, [cx + sx * 85 - 34, 845, cx + sx * 85 + 34, 882], INK, 4)
    for sx, (ex, ey) in zip((-1, 1), ARMS.get(arms, ARMS["down"])):
        hx, hy = cx + sx * (120 + (ex > 0) * 30), 520 + ey
        if arms == "cover": hx, hy = cx + sx * 55, 330
        LIMB(d, (cx, 520), (hx, hy), (250, 248, 240), 10)
        E(d, [hx - 20, hy - 20, hx + 20, hy + 20], (250, 248, 240), 7)
    LIMB(d, (cx, neck), (cx, hip), (250, 248, 240), 12)
    E(d, [cx - 165, 140, cx + 165, 470], (250, 248, 240))
    R(d, [cx - 70, 455, cx + 70, 500], spec["acc"], 18, 7)
    P(d, [(cx + 20, 480), (cx + 70, 600), (cx + 10, 590)], spec["acc"], 7)
    if spec["hat"]:
        d.chord([(cx - 150) * S, 135 * S, (cx + 150) * S, 330 * S], 180, 360, fill=spec["acc"], outline=INK, width=OUT * S)
        R(d, [cx + 60, 222, cx + 230, 250], spec["acc"], 12, 8)
    face(d, cx, 320, 1.25, kind, blink)
    return down(im)

# Original blocky game-style kids (NOT any real game's characters): cube head, block torso, separate limbs.
BLOCKS = {"block": dict(skin=(255, 205, 150), shirt=(70, 200, 170), pants=(90, 80, 170), hair=(110, 65, 35), style="hair"),
          "block2": dict(skin=(195, 135, 95), shirt=(255, 145, 60), pants=(60, 120, 200), hair=(35, 25, 30), style="hair"),
          "block3": dict(skin=(240, 190, 150), shirt=(230, 70, 80), pants=(70, 75, 90), hair=(40, 110, 220), style="cap"),
          "block4": dict(skin=(160, 105, 75), shirt=(90, 190, 90), pants=(40, 40, 55), hair=(30, 25, 30), style="phones"),
          "block5": dict(skin=(255, 215, 185), shirt=(250, 120, 190), pants=(120, 90, 200), hair=(250, 200, 70), style="bob"),
          "block6": dict(skin=(120, 80, 60), shirt=(150, 110, 240), pants=(60, 140, 140), hair=(240, 90, 60), style="beanie")}

def draw_block(spec, kind, blink, arms, step=0):
    im, d = canvas(600, 900); cx = 300
    R = BOX if STYLE == "blocky" else globals()["R"]
    sw = (0, 1, 0, -1)[step % 4]
    for sx in (-1, 1):
        lx = cx + sx * 42 + sx * sw * 14 * sx
        ly = 880 - (abs(sw) * 18 if sx == sw else 0)
        R(d, [lx - 38, 640, lx + 38, ly], spec["pants"], 8)
        R(d, [lx - 40, ly - 34, lx + 40, ly], shade1(spec["pants"], .55), 8, 8)
    R(d, [cx - 112, 418, cx + 112, 656], spec["shirt"], 12)
    d.rectangle([(cx - 112) * S + OUT * S, 600 * S, (cx + 112) * S - OUT * S, 612 * S], fill=shade1(spec["shirt"], .8))
    for sx, (ex, ey) in zip((-1, 1), ARMS.get(arms, ARMS["down"])):
        if arms == "down":
            off = sx * sw * 10
            R(d, [cx + sx * 150 - 36, 424 + off, cx + sx * 150 + 36, 640 + off], spec["shirt"], 10)
            R(d, [cx + sx * 150 - 36, 586 + off, cx + sx * 150 + 36, 640 + off], spec["skin"], 10)
            continue
        hx, hy = cx + sx * (150 + (ex > 0) * 20), 460 + ey
        if arms == "cover": hx, hy = cx + sx * 60, 300
        L(d, [(cx + sx * 140, 450), (hx, hy)], INK, 92); L(d, [(cx + sx * 140, 450), (hx, hy)], spec["shirt"], 72)
        R(d, [hx - 36, hy - 36, hx + 36, hy + 36], spec["skin"], 10)
    st = spec["style"]
    if st == "bob": R(d, [cx - 150, 110, cx + 150, 330], spec["hair"], 30)
    R(d, [cx - 128, 128, cx + 128, 404], spec["skin"], 22)
    if st == "hair":
        R(d, [cx - 136, 112, cx + 136, 186], spec["hair"], 22); R(d, [cx - 136, 150, cx - 96, 250], spec["hair"], 12)
    elif st == "cap":
        R(d, [cx - 136, 104, cx + 136, 180], spec["hair"], 26); R(d, [cx + 40, 160, cx + 210, 192], shade1(spec["hair"], .8), 12, 8)
    elif st == "phones":
        R(d, [cx - 134, 116, cx + 134, 170], spec["hair"], 18)
        A(d, [cx - 160, 80, cx + 160, 330], 190, 350, 22, (60, 60, 70))
        for sx in (-1, 1): R(d, [cx + sx * 150 - 30, 210, cx + sx * 150 + 30, 300], (240, 80, 90), 14, 8)
    elif st == "bob":
        R(d, [cx - 136, 112, cx + 136, 178], spec["hair"], 22)
    elif st == "beanie":
        R(d, [cx - 140, 92, cx + 140, 190], spec["hair"], 30); E(d, [cx - 32, 52, cx + 32, 112], (255, 245, 230), 8)
        d.rectangle([(cx - 130) * S, 168 * S, (cx + 130) * S, 186 * S], fill=shade1(spec["hair"], .75))
    face(d, cx, 284, 1.15, kind, blink)
    return down(im)

def draw_ghost(kind, blink, arms):
    im, d = canvas(600, 900); cx = 300
    pts = [(cx - 200, 420)] + [(cx - 200 + i * 50, 800 + (30 if i % 2 else -10)) for i in range(9)] + [(cx + 200, 420)]
    top = [(cx + 200 * math.cos(a), 420 - 230 * math.sin(a)) for a in np.linspace(0, math.pi, 30)]
    P(d, pts + top, (250, 250, 255))
    up = arms in ("up", "wave")
    for sx in (-1, 1):
        yy = 360 if (up and (sx > 0 or arms == "up")) else 470
        E(d, [cx + sx * 215 - 50, yy - 35, cx + sx * 215 + 50, yy + 35], (250, 250, 255))
    face(d, cx, 400, 1.4, kind, blink, eyecol=(60, 50, 80), pupil=(20, 15, 30))
    return down(im)

def draw_monster(kind, blink, arms):
    im, d = canvas(600, 900); cx = 300; col = (150, 110, 230)
    for sx in (-1, 1):
        R(d, [cx + sx * 80 - 40, 760, cx + sx * 80 + 40, 880], col, 30)
        P(d, [(cx + sx * 110, 330), (cx + sx * 170, 170), (cx + sx * 190, 330)], (255, 235, 150))
    pts = [(cx + (240 + (14 if i % 2 else 0)) * math.cos(i / 48 * 2 * math.pi), 560 + (240 + (14 if i % 2 else 0)) * 1.05 * math.sin(i / 48 * 2 * math.pi)) for i in range(48)]
    P(d, pts, col)
    up = arms in ("up", "wave")
    for sx in (-1, 1):
        a = (sx > 0 and up) or arms == "up"
        LIMB(d, (cx + sx * 220, 580), (cx + sx * 300, 420 if a else 680), col, 36)
    face(d, cx, 500, 1.5, kind, blink)
    if kind in ("happy", "curious"):
        for sx in (-1, 1): P(d, [(cx + sx * 30 - 12, 590), (cx + sx * 30 + 12, 590), (cx + sx * 30, 615)], (255, 255, 255), 5)
    return down(im)

def draw_cat(kind, blink, arms):
    im, d = canvas(600, 900); cx = 300; col = (45, 40, 60)
    L(d, [(cx + 150, 820), (cx + 250, 700), (cx + 230, 560)], (20, 18, 28), 44); L(d, [(cx + 150, 820), (cx + 250, 700), (cx + 230, 560)], col, 28)
    E(d, [cx - 150, 560, cx + 150, 880], col)
    for sx in (-1, 1): P(d, [(cx + sx * 50, 400), (cx + sx * 150, 260), (cx + sx * 160, 440)], col)
    E(d, [cx - 175, 330, cx + 175, 640], col)
    face(d, cx, 470, 1.2, kind, blink, eyecol=(250, 220, 80))
    for sx in (-1, 1):
        for k in (-1, 1): L(d, [(cx + sx * 110, 545 + k * 12), (cx + sx * 210, 535 + k * 30)], (200, 200, 210), 4)
    return down(im)

def draw_bat(kind, blink, arms):
    im, d = canvas(600, 900); cx, cy = 300, 450; col = (70, 55, 95)
    for sx in (-1, 1):
        tip = (cx + sx * 290, cy - (150 if arms == "up" else -40))
        P(d, [(cx + sx * 60, cy - 30), tip, (cx + sx * 220, cy + 60), (cx + sx * 150, cy + 30), (cx + sx * 90, cy + 70)], col)
        P(d, [(cx + sx * 30, cy - 90), (cx + sx * 75, cy - 190), (cx + sx * 85, cy - 60)], col)
    E(d, [cx - 100, cy - 110, cx + 100, cy + 110], col)
    face(d, cx, cy - 10, .9, kind, blink)
    return down(im)

def draw_pumpkin(kind, blink, arms):
    im, d = canvas(600, 900); cx, cy = 300, 650
    R(d, [cx - 20, cy - 290, cx + 20, cy - 190], (90, 140, 60), 10)
    for off in (-140, 140, -70, 70, 0):
        E(d, [cx + off - 140, cy - 230, cx + off + 140, cy + 230], (255, 150, 40))
    face(d, cx, cy - 40, 1.5, kind, blink, eyecol=(255, 230, 120))
    return down(im)

def draw_alien(kind, blink, arms):
    im, d = canvas(600, 900); cx = 300; col = (130, 220, 110)
    for sx in (-1, 1):
        L(d, [(cx + sx * 70, 260), (cx + sx * 130, 120)], INK, 12); E(d, [cx + sx * 130 - 30, 90, cx + sx * 130 + 30, 150], (255, 120, 200))
        R(d, [cx + sx * 70 - 35, 760, cx + sx * 70 + 35, 880], col, 24)
        up = (arms == "up") or (arms in ("wave", "point") and sx > 0)
        LIMB(d, (cx + sx * 150, 560), (cx + sx * 260, 420 if up else 690), col, 30)
    E(d, [cx - 190, 240, cx + 190, 800], col)
    E(d, [cx - 120, 560, cx + 120, 760], (180, 240, 160), 6)
    face(d, cx, 420, 1.5, kind, blink, eyecol=(20, 20, 30), pupil=(120, 255, 230))
    return down(im)

def draw_robot(kind, blink, arms):
    im, d = canvas(600, 900); cx = 300; col = (170, 185, 205)
    L(d, [(cx, 120), (cx, 50)], INK, 12); E(d, [cx - 28, 20, cx + 28, 76], (255, 90, 90))
    for sx in (-1, 1):
        R(d, [cx + sx * 75 - 40, 720, cx + sx * 75 + 40, 880], shade1(col, .8), 12)
        up = (arms == "up") or (arms in ("wave", "point") and sx > 0)
        LIMB(d, (cx + sx * 165, 560), (cx + sx * 255, 400 if up else 700), shade1(col, .85), 34)
        E(d, [cx + sx * 255 - 34, (400 if up else 700) - 34, cx + sx * 255 + 34, (400 if up else 700) + 34], (255, 200, 70), 8)
    R(d, [cx - 165, 470, cx + 165, 740], col, 30)
    for i in range(3): E(d, [cx - 90 + i * 70, 590, cx - 50 + i * 70, 630], [(255, 90, 90), (255, 210, 70), (90, 200, 255)][i], 6)
    R(d, [cx - 180, 110, cx + 180, 450], col, 40)
    R(d, [cx - 145, 150, cx + 145, 420], (40, 60, 90), 30, 8)
    face(d, cx, 260, 1.4, kind, blink, eyecol=(120, 240, 255), pupil=(20, 40, 70))
    return down(im)

def draw_owl(kind, blink, arms):
    im, d = canvas(600, 900); cx = 300; col = (150, 105, 70)
    for sx in (-1, 1):
        P(d, [(cx + sx * 80, 240), (cx + sx * 170, 120), (cx + sx * 175, 280)], col)
        E(d, [cx + sx * 60 - 40, 840, cx + sx * 60 + 40, 885], (255, 170, 60), 6)
    E(d, [cx - 200, 220, cx + 200, 860], col)
    E(d, [cx - 130, 470, cx + 130, 840], (235, 210, 170), 6)
    for sx in (-1, 1):
        up = (arms == "up") or (arms in ("wave", "point") and sx > 0)
        P(d, [(cx + sx * 170, 420), (cx + sx * (290 if up else 230), 300 if up else 720), (cx + sx * 160, 650)], shade1(col, .8))
        E(d, [cx + sx * 62 - 62, 300, cx + sx * 62 + 62, 424], (250, 240, 210), 6)
    P(d, [(cx - 20, 420), (cx + 20, 420), (cx, 460)], (255, 170, 60), 6)
    face(d, cx, 362, 1.25, kind, blink, eyecol=(255, 220, 90))
    return down(im)

def draw_dino(kind, blink, arms):
    im, d = canvas(600, 900); cx = 280; col = (110, 200, 140)
    P(d, [(cx + 120, 700), (cx + 310, 830), (cx + 110, 820)], col)
    for i in range(5): P(d, [(cx - 120 + i * 60, 250 + abs(i - 2) * 25), (cx - 90 + i * 60, 190 + abs(i - 2) * 25), (cx - 60 + i * 60, 250 + abs(i - 2) * 25)], (255, 190, 90), 7)
    for sx in (-1, 1): R(d, [cx + sx * 80 - 45, 740, cx + sx * 80 + 45, 880], col, 24)
    E(d, [cx - 180, 230, cx + 180, 820], col)
    E(d, [cx - 110, 500, cx + 110, 800], (200, 240, 170), 6)
    for sx in (-1, 1):
        up = (arms == "up") or (arms in ("wave", "point") and sx > 0)
        LIMB(d, (cx + sx * 150, 520), (cx + sx * 220, 420 if up else 600), col, 26)
    face(d, cx, 380, 1.4, kind, blink)
    return down(im)

def draw_snowman(kind, blink, arms):
    im, d = canvas(600, 900); cx = 300; wht = (245, 248, 255)
    for sx in (-1, 1):
        up = (arms == "up") or (arms in ("wave", "point") and sx > 0)
        L(d, [(cx + sx * 140, 520), (cx + sx * 270, 380 if up else 600)], (110, 70, 40), 14)
    E(d, [cx - 190, 560, cx + 190, 885], wht)
    E(d, [cx - 150, 380, cx + 150, 620], wht)
    E(d, [cx - 140, 120, cx + 140, 400], wht)
    R(d, [cx - 150, 360, cx + 150, 410], (230, 70, 80), 20, 8); R(d, [cx + 50, 390, cx + 110, 520], (230, 70, 80), 16, 8)
    R(d, [cx - 100, 20, cx + 100, 150], (50, 45, 70), 12); R(d, [cx - 150, 130, cx + 150, 165], (50, 45, 70), 14)
    for y in (470, 540, 680): E(d, [cx - 16, y - 16, cx + 16, y + 16], (50, 45, 70), 4)
    face(d, cx, 250, 1.1, kind, blink)
    P(d, [(cx - 10, 290), (cx + 10, 290), (cx + 90, 305)], (255, 140, 40), 5)
    return down(im)

def shade1(c, k): return tuple(int(max(0, min(255, v * k))) for v in c[:3])

# ---------- 3D-toy box (blocky style): extruded, shaded box with a thin outline ----------
def BOX(d, box, fill, r=20, w=OUT, depth=18):
    x0, y0, x1, y1 = box; depth = min(depth, .18 * min(x1 - x0, y1 - y0)); dx, dy = depth, -depth * .75; oc = shade1(fill, .45)
    P2 = lambda pts, c: d.polygon([(x * S, y * S) for x, y in pts], fill=c, outline=oc, width=3 * S)
    P2([(x0, y0), (x0 + dx, y0 + dy), (x1 + dx, y0 + dy), (x1, y0)], shade1(fill, 1.22))
    P2([(x1, y0), (x1 + dx, y0 + dy), (x1 + dx, y1 + dy), (x1, y1)], shade1(fill, .68))
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=min(r, 8) * S, fill=fill, outline=oc, width=3 * S)
    pass

# ---------- "story people": original round-head characters (white heads, dot eyes, hats) ----------
PEOPLE = {
    "ned": dict(coat=(110, 125, 70), hat="bowler", hatc=(45, 40, 45), stache=True, bow=None, hair=None),
    "gus": dict(coat=(60, 140, 120), hat="cap", hatc=(110, 130, 150), stache=False, bow=None, hair=None),
    "capt": dict(coat=(170, 50, 55), hat="captain", hatc=(250, 250, 245), stache=True, bow=None, hair=None, buttons=True),
    "lou": dict(coat=(95, 70, 130), hat="top", hatc=(40, 35, 45), stache=True, bow=(200, 60, 60), hair=None),
    "ivy": dict(coat=(215, 170, 70), hat="bun", hatc=(120, 75, 45), stache=False, bow=(200, 60, 80), hair=(120, 75, 45)),
    "mae": dict(coat=(80, 120, 200), hat="bob", hatc=(40, 30, 35), stache=False, bow=None, hair=(40, 30, 35)),
    "tim": dict(coat=(220, 90, 60), hat="cap", hatc=(60, 90, 160), stache=False, bow=None, hair=None, small=True),
    "pip": dict(coat=(150, 190, 110), hat="hair", hatc=(200, 160, 90), stache=False, bow=(210, 50, 60), hair=(200, 160, 90)),
}
HEADC = (250, 248, 242)

def pface(d, cx, cy, kind, blink, stache):
    for sx in (-1, 1):
        x = cx + sx * 52
        if blink or kind == "sleepy":
            L(d, [(x - 16, cy + 4), (x + 16, cy + 4)], INK, 6); continue
        big = 1.5 if kind in ("surprised", "scared") else 1.0
        d.ellipse([(x - 9 * big) * S, (cy - 11 * big) * S, (x + 9 * big) * S, (cy + 11 * big) * S], fill=INK)
        if kind in ("idle", "happy", "curious", "laugh") and not (kind == "curious" and sx > 0):
            L(d, [(x - 20, cy - 8 + (4 if sx < 0 else 0)), (x + 20, cy - 8 + (0 if sx < 0 else 4))], INK, 6)   # heavy lids
        by = cy - 34 - (14 if kind in ("surprised", "scared") or (kind == "curious" and sx > 0) else 0)
        tilt = 8 * sx if kind == "scared" else (-6 * sx if kind in ("idle",) else 0)
        L(d, [(x - 20, by + tilt), (x + 20, by - tilt)], INK, 7)
    my = cy + 70
    if stache:
        for sx in (-1, 1):
            d.ellipse([(cx + (0 if sx > 0 else -54)) * S, (cy + 42) * S, (cx + (54 if sx > 0 else 0)) * S, (cy + 66) * S], fill=(70, 50, 40))
            d.ellipse([(cx + sx * 46 - 10) * S, (cy + 36) * S, (cx + sx * 46 + 10) * S, (cy + 52) * S], fill=(70, 50, 40))
        my += 8
    if kind in ("happy", "curious"): A(d, [cx - 22, my - 16, cx + 22, my + 8], 20, 160, 6)
    elif kind == "laugh":
        d.chord([(cx - 28) * S, (my - 14) * S, (cx + 28) * S, (my + 30) * S], 0, 180, fill=(150, 40, 60), outline=INK, width=6 * S)
    elif kind == "surprised": E(d, [cx - 13, my - 10, cx + 13, my + 22], (150, 40, 60), 6)
    elif kind == "scared": L(d, [(cx - 26 + i * 13, my + (6 if i % 2 else -2)) for i in range(5)], INK, 6)
    elif kind == "sleepy": E(d, [cx - 8, my, cx + 8, my + 14], (150, 40, 60), 5)
    else: L(d, [(cx - 16, my + 2), (cx + 16, my + 2)], INK, 6)

def draw_person(spec, kind, blink, arms):
    im, d = canvas(600, 900); cx = 300; k = .82 if spec.get("small") else 1.0
    top = 900 - 900 * k
    Y = lambda y: top + y * k
    coat = spec["coat"]
    for sx in (-1, 1):
        R(d, [cx + sx * 46 - 26 * k, Y(780), cx + sx * 46 + 26 * k, Y(870)], (55, 50, 60), 12, 7)
        E(d, [cx + sx * 50 - 40 * k, Y(850), cx + sx * 50 + 40 * k, Y(885)], (35, 30, 35), 6)
    for sx, (ex, ey) in zip((-1, 1), ARMS.get(arms, ARMS["down"])):
        sh = (cx + sx * 100 * k, Y(520))
        hx, hy = (cx + sx * 140 * k, Y(720)) if arms == "down" else (cx + sx * (140 + (ex > 0) * 20) * k, Y(560 + ey))
        if arms == "cover": hx, hy = cx + sx * 40, Y(330)
        LIMB(d, sh, (hx, hy), shade1(coat, .9), 34)
        E(d, [hx - 26, hy - 26, hx + 26, hy + 26], HEADC, 7)
    R(d, [cx - 125 * k, Y(470), cx + 125 * k, Y(810)], coat, 70)
    P(d, [(cx - 40 * k, Y(478)), (cx + 40 * k, Y(478)), (cx, Y(590))], (250, 250, 250), 6)
    L(d, [(cx - 40 * k, Y(478)), (cx - 8, Y(640))], shade1(coat, .6), 7); L(d, [(cx + 40 * k, Y(478)), (cx + 8, Y(640))], shade1(coat, .6), 7)
    if spec.get("bow"):
        P(d, [(cx, Y(500)), (cx - 34, Y(482)), (cx - 34, Y(518))], spec["bow"], 5); P(d, [(cx, Y(500)), (cx + 34, Y(482)), (cx + 34, Y(518))], spec["bow"], 5)
    if spec.get("buttons"):
        for yy in (620, 680, 740): E(d, [cx - 50, Y(yy) - 10, cx - 30, Y(yy) + 10], (240, 200, 80), 4); E(d, [cx + 30, Y(yy) - 10, cx + 50, Y(yy) + 10], (240, 200, 80), 4)
    hcx, hcy, hr = cx, Y(300), 172 * k
    hat, hc = spec["hat"], spec["hatc"]
    if hat == "bob": R(d, [hcx - hr - 14, hcy - hr - 6, hcx + hr + 14, hcy + hr * .55], hc, 80)
    if hat == "bun": E(d, [hcx - 60, hcy - hr - 80, hcx + 60, hcy - hr + 30], hc)
    E(d, [hcx - hr, hcy - hr, hcx + hr, hcy + hr], HEADC, 9)
    if hat in ("bun", "bob", "hair"):
        d.chord([(hcx - hr) * S, (hcy - hr) * S, (hcx + hr) * S, (hcy + hr * .2) * S], 185, 355, fill=hc, outline=INK, width=8 * S)
    elif hat == "bowler":
        d.chord([(hcx - hr * .72) * S, (hcy - hr * 1.32) * S, (hcx + hr * .72) * S, (hcy - hr * .28) * S], 180, 360, fill=hc, outline=INK, width=8 * S)
        R(d, [hcx - hr * .98, hcy - hr * .84, hcx + hr * .98, hcy - hr * .7], hc, 14, 8)
    elif hat == "top":
        R(d, [hcx - hr * .6, hcy - hr * 1.75, hcx + hr * .6, hcy - hr * .78], hc, 10, 8)
        R(d, [hcx - hr * .6, hcy - hr * 1.0, hcx + hr * .6, hcy - hr * .86], (180, 50, 60), 4, 6)
        R(d, [hcx - hr * .95, hcy - hr * .86, hcx + hr * .95, hcy - hr * .72], hc, 12, 8)
    elif hat == "cap":
        d.chord([(hcx - hr * .98) * S, (hcy - hr * 1.12) * S, (hcx + hr * 1.02) * S, (hcy - hr * .25) * S], 180, 360, fill=hc, outline=INK, width=8 * S)
        for i in range(-3, 4): L(d, [(hcx + i * hr * .22, hcy - hr * .98 + abs(i) * 10), (hcx + i * hr * .25, hcy - hr * .7)], shade1(hc, .75), 4)
        R(d, [hcx - hr * .2, hcy - hr * .78, hcx + hr * 1.08, hcy - hr * .6], shade1(hc, .85), 16, 8)
    elif hat == "captain":
        R(d, [hcx - hr * .85, hcy - hr * 1.3, hcx + hr * .85, hcy - hr * .85], hc, 30, 8)
        R(d, [hcx - hr * .8, hcy - hr * .95, hcx + hr * .8, hcy - hr * .72], (30, 35, 60), 8, 8)
        d.chord([(hcx - hr * .7) * S, (hcy - hr * .86) * S, (hcx + hr * .5) * S, (hcy - hr * .5) * S], 0, 180, fill=(25, 25, 30), outline=INK, width=6 * S)
        E(d, [hcx - 22, hcy - hr * 1.12 - 22, hcx + 22, hcy - hr * 1.12 + 22], (240, 200, 80), 5)
    pface(d, hcx, hcy + 10 * k, kind, blink, spec.get("stache"))
    return down(im)

DRAW = {"ghost": draw_ghost, "monster": draw_monster, "cat": draw_cat, "bat": draw_bat, "pumpkin": draw_pumpkin,
        "alien": draw_alien, "robot": draw_robot, "owl": draw_owl, "dino": draw_dino, "snowman": draw_snowman}
_cache = {}

# ---------- "toon" style: original round white-head cartoon people with hair, clothes, thin black limbs ----------
TOONS = {
    "max":   dict(hair="messy", hc=(120, 72, 40), top=(60, 150, 230), legs=(50, 60, 90), kid=True),
    "leo":   dict(hair="spiky", hc=(35, 30, 35), top=(220, 60, 60), legs=(110, 110, 120), kid=True, hood=True),
    "mia":   dict(hair="pony", hc=(215, 110, 50), top=(150, 90, 200), legs=(60, 90, 170), kid=True),
    "zoe":   dict(hair="long", hc=(40, 30, 35), top=(250, 200, 60), legs=(70, 130, 90), kid=True),
    "teach": dict(hair="side", hc=(120, 72, 40), top=(225, 215, 185), legs=(90, 90, 100), glasses=True, stache=(110, 70, 40), tie=(40, 45, 60)),
    "dad":   dict(hair="bald", hc=(60, 45, 40), top=(70, 140, 100), legs=(190, 165, 120), stache=(60, 45, 40)),
    "mom":   dict(hair="bob", hc=(110, 60, 40), top=(235, 120, 150), legs=(60, 80, 140)),
    "gramps": dict(hair="bald", hc=(225, 225, 230), top=(150, 105, 70), legs=(80, 80, 90), glasses=True, stache=(230, 230, 235), cardigan=True),
    "boss":  dict(hair="side", hc=(35, 30, 35), top=(60, 65, 85), legs=(50, 55, 70), tie=(200, 50, 60), suit=True),
    "nia":   dict(hair="puffs", hc=(40, 28, 30), top=(70, 190, 180), legs=(120, 70, 150), kid=True),
    # cat people (original): fur color, stripes, outfit
    "tango":   dict(hair="none", hc=(0, 0, 0), fur=(240, 150, 60), stripe=(200, 105, 35), top=(120, 110, 95), legs=(90, 80, 70), patch=True),
    "duchess": dict(hair="none", hc=(0, 0, 0), fur=(250, 248, 244), top=(240, 140, 180), legs=(240, 140, 180), bow=(230, 70, 120), pearls=True),
    "baron":   dict(hair="none", hc=(0, 0, 0), fur=(150, 150, 160), stripe=(110, 110, 120), top=(50, 55, 75), legs=(45, 50, 65), tie=(200, 170, 60), suit=True),
    "mochi":   dict(hair="none", hc=(0, 0, 0), fur=(70, 62, 66), top=(250, 250, 250), legs=(80, 80, 90), apron=(250, 250, 250)),
    "kit":     dict(hair="none", hc=(0, 0, 0), fur=(245, 170, 90), stripe=(210, 120, 50), top=(90, 170, 230), legs=(60, 70, 100), kid=True),
    "nana":    dict(hair="none", hc=(0, 0, 0), fur=(245, 240, 230), spots=(60, 50, 50), spots2=(230, 140, 60), top=(160, 120, 190), legs=(120, 90, 150), glasses=True, cardigan=True),
}
TBLACK = (24, 20, 26)

def tface(d, cx, cy, kind, blink, spec):
    er_x, er_y, gap = 36, 46, 60
    for sx in (-1, 1):
        x = cx + sx * gap
        big = 1.18 if kind in ("scared", "surprised") else 1.0
        if blink or kind == "sleepy":
            A(d, [x - er_x, cy - 14, x + er_x, cy + 22], 15, 165, 8)
        else:
            E(d, [x - er_x * big, cy - er_y * big, x + er_x * big, cy + er_y * big], (255, 255, 255), 8)
            pr = 11 if kind in ("scared", "surprised") else 15
            px = x + (8 if kind == "curious" else 0) + (-6 * sx if kind == "angry" else 0)
            py = cy + (6 if kind in ("idle", "angry", "sleepy") else 2)
            d.ellipse([(px - pr) * S, (py - pr) * S, (px + pr) * S, (py + pr) * S], fill=TBLACK)
            d.ellipse([(px + 2) * S, (py - pr * .8) * S, (px + 8) * S, (py - pr * .2) * S], fill=(255, 255, 255))
            if kind == "angry":   # heavy upper lid
                d.chord([(x - er_x) * S, (cy - er_y) * S, (x + er_x) * S, (cy - er_y * .1) * S], 180, 360, fill=spec.get("fur", HEADC), outline=INK, width=7 * S)
        # eyebrows
        bh = cy - er_y - 22
        if kind == "angry": L(d, [(x - 34 * sx, bh + 18), (x + 30 * sx, bh - 10)], TBLACK, 14)
        elif kind in ("scared", "surprised"): L(d, [(x - 28, bh - 24 + (8 * sx if kind == "scared" else 0)), (x + 28, bh - 24 - (8 * sx if kind == "scared" else 0))], TBLACK, 11)
        elif kind == "curious" and sx > 0: L(d, [(x - 28, bh - 22), (x + 28, bh - 10)], TBLACK, 11)
        elif kind == "sleepy": L(d, [(x - 26, bh + 6), (x + 26, bh + 6)], TBLACK, 10)
        else: L(d, [(x - 28, bh + (2 if kind == "idle" else -6)), (x + 28, bh + (2 if kind == "idle" else -6))], TBLACK, 11)
    if spec.get("glasses"):
        for sx in (-1, 1):
            x = cx + sx * gap
            d.ellipse([(x - 50) * S, (cy - 50) * S, (x + 50) * S, (cy + 50) * S], outline=INK, width=8 * S, fill=(200, 230, 255, 50))
        L(d, [(cx - gap + 50, cy - 6), (cx + gap - 50, cy - 6)], INK, 7)
    my = cy + 92
    if spec.get("stache"):
        sc_ = spec["stache"]
        for sx in (-1, 1):
            P(d, [(cx, cy + 62), (cx + sx * 60, cy + 70), (cx + sx * 66, cy + 92), (cx + sx * 30, cy + 84), (cx, cy + 90)], sc_, 6)
        my += 16
    if kind == "happy":
        d.chord([(cx - 40) * S, (my - 40) * S, (cx + 40) * S, (my + 24) * S], 0, 180, fill=(140, 40, 55), outline=INK, width=7 * S)
        d.ellipse([(cx - 16) * S, (my + 2) * S, (cx + 16) * S, (my + 22) * S], fill=(240, 110, 120))
    elif kind == "laugh":
        d.chord([(cx - 56) * S, (my - 50) * S, (cx + 56) * S, (my + 46) * S], 0, 180, fill=(140, 40, 55), outline=INK, width=7 * S)
        d.rectangle([(cx - 38) * S, (my + 0) * S, (cx + 38) * S, (my + 12) * S], fill=(255, 255, 255))
        d.ellipse([(cx - 24) * S, (my + 18) * S, (cx + 24) * S, (my + 44) * S], fill=(240, 110, 120))
    elif kind in ("scared", "surprised"):
        h_ = 70 if kind == "scared" else 56
        E(d, [cx - 36, my - 18, cx + 36, my - 18 + h_], (140, 40, 55), 7)
        d.chord([(cx - 30) * S, (my - 14) * S, (cx + 30) * S, (my + 6) * S], 180, 360, fill=(255, 255, 255))
        d.ellipse([(cx - 20) * S, (my + h_ - 46) * S, (cx + 20) * S, (my + h_ - 22) * S], fill=(240, 110, 120))
        if kind == "scared":
            d.polygon([((cx + 150) * S, (cy - 120) * S), ((cx + 134) * S, (cy - 84) * S), ((cx + 166) * S, (cy - 84) * S)], fill=(120, 190, 250))
            d.ellipse([(cx + 133) * S, (cy - 100) * S, (cx + 167) * S, (cy - 66) * S], fill=(120, 190, 250))
    elif kind == "angry":
        A(d, [cx - 34, my, cx + 34, my + 40], 200, 340, 9)
    elif kind == "curious":
        L(d, [(cx - 24, my + 8), (cx + 26, my + 2)], TBLACK, 8)
    elif kind == "sleepy":
        E(d, [cx - 12, my, cx + 12, my + 22], (140, 40, 55), 6)
    else:
        L(d, [(cx - 26, my + 6), (cx + 26, my + 6)], TBLACK, 8)

def toon_hair_back(d, hcx, hcy, hr, spec):
    h, c = spec["hair"], spec["hc"]
    if h == "long": R(d, [hcx - hr - 20, hcy - hr * .6, hcx + hr + 20, hcy + hr * 1.25], c, 60, 8)
    elif h == "bob": R(d, [hcx - hr - 22, hcy - hr * .7, hcx + hr + 22, hcy + hr * .75], c, 70, 8)
    elif h == "pony": E(d, [hcx + hr * .7, hcy - hr * .5, hcx + hr * 1.35, hcy + hr * .55], c, 8)
    elif h == "puffs":
        for sx in (-1, 1): E(d, [hcx + sx * hr * .95 - 70, hcy - hr * 1.05 - 50, hcx + sx * hr * .95 + 70, hcy - hr * 1.05 + 80], c, 8)

def toon_hair_front(d, hcx, hcy, hr, spec):
    h, c = spec["hair"], spec["hc"]
    if h == "bald":
        for sx in (-1, 1):
            E(d, [hcx + sx * hr * .86 - 34, hcy - 80, hcx + sx * hr * .86 + 34, hcy + 50], c, 7)
        return
    if h in ("messy", "spiky", "side", "pony", "long", "bob", "puffs"):
        d.chord([(hcx - hr - 4) * S, (hcy - hr - 6) * S, (hcx + hr + 4) * S, (hcy + hr * .25) * S], 180, 360, fill=c, outline=INK, width=8 * S)
    if h == "messy":
        for i in range(-3, 4):
            bx = hcx + i * hr * .27; by = hcy - math.sqrt(max(0, hr * hr - (i * hr * .27) ** 2)) + 8
            P(d, [(bx - 34, by + 4), (bx + 6 * (1 if i % 2 else -1), by - 44), (bx + 34, by + 4)], c, 7)
        P(d, [(hcx - hr * .6, hcy - hr * .5), (hcx - hr * .1, hcy - hr * .15), (hcx + hr * .2, hcy - hr * .55)], c, 0)
    elif h == "spiky":
        for i in range(-4, 5):
            a_ = math.radians(-90 + i * 19); bx, by = hcx + math.cos(a_) * hr * .95, hcy + math.sin(a_) * hr * .95
            tx, ty = hcx + math.cos(a_) * hr * 1.32, hcy + math.sin(a_) * hr * 1.32
            tx_, ty_ = -math.sin(a_) * 34, math.cos(a_) * 34
            P(d, [(bx - tx_, by - ty_), (tx, ty), (bx + tx_, by + ty_)], c, 7)
    elif h == "side":
        P(d, [(hcx - hr * .95, hcy - hr * .25), (hcx - hr * .3, hcy - hr * .62), (hcx + hr * .95, hcy - hr * .3), (hcx + hr * .9, hcy - hr * .7), (hcx - hr * .9, hcy - hr * .75)], c, 0)
        L(d, [(hcx - hr * .35, hcy - hr * .98), (hcx - hr * .25, hcy - hr * .62)], shade1(c, .7), 6)
    elif h == "pony":
        R(d, [hcx + hr * .62, hcy - hr * .25, hcx + hr * .86, hcy - hr * .05], (240, 90, 120), 8, 6)

def draw_toon(spec, kind, blink, arms, step=0):
    im, d = canvas(600, 900); cx = 300
    kid = spec.get("kid"); k = .9 if kid else 1.0
    Y = lambda y: 900 - (900 - y) * k
    top, legs = spec["top"], spec["legs"]
    hip, foot = Y(700), Y(862)
    fur = spec.get("fur")
    if fur:   # tail behind the body
        L(d, [(cx + 80, Y(700)), (cx + 190, Y(735)), (cx + 262, Y(690)), (cx + 270, Y(610))], INK, 52)
        L(d, [(cx + 80, Y(700)), (cx + 190, Y(735)), (cx + 262, Y(690)), (cx + 270, Y(610))], fur, 36)
    for sx in (-1, 1):   # legs
        lx = cx + sx * 44
        if fur:
            R(d, [lx - 40, Y(680), lx + 38, foot - 8], legs, 18, 8)
            E(d, [lx + sx * 10 - 46, foot - 30, lx + sx * 10 + 46, foot + 16], fur, 7)
            continue
        if kid:
            R(d, [lx - 40, Y(680), lx + 40, Y(760)], legs, 16, 8)
            LIMB(d, (lx, Y(750)), (lx + sx * 6, foot - 10), TBLACK, 4)
        else:
            R(d, [lx - 40, Y(680), lx + 38, foot - 8], legs, 18, 8)
        E(d, [lx + sx * 10 - 46, foot - 26, lx + sx * 10 + 46, foot + 18], TBLACK, 6)
    shy = Y(500)
    for sx, (ex, ey) in zip((-1, 1), ARMS.get(arms, ARMS["down"])):   # thin black arms, black hands
        shp = (cx + sx * 108, shy + 20)
        hx, hy = (cx + sx * 150, Y(700)) if arms == "down" else (cx + sx * (150 + (ex > 0) * 40), Y(560 + ey))
        if arms == "cover": hx, hy = cx + sx * 70, Y(330)
        if arms == "point" and sx > 0: hx, hy = cx + 250, Y(470)
        if fur:
            LIMB(d, shp, (hx, hy), fur, 26); E(d, [hx - 32, hy - 32, hx + 32, hy + 32], fur, 7)
            if arms == "point" and sx > 0: L(d, [(hx + 10, hy - 4), (hx + 58, hy - 12)], INK, 30); L(d, [(hx + 10, hy - 4), (hx + 58, hy - 12)], fur, 16)
            continue
        LIMB(d, shp, (hx, hy), TBLACK, 6)
        E(d, [hx - 30, hy - 30, hx + 30, hy + 30], TBLACK, 4)
        if arms == "point" and sx > 0:
            L(d, [(hx + 10, hy - 4), (hx + 62, hy - 12)], TBLACK, 20)
    # torso
    R(d, [cx - 120, Y(470), cx + 120, Y(712)], top, 46, 9)
    for sx in (-1, 1): R(d, [cx + sx * 120 - 34, Y(482), cx + sx * 120 + 34, Y(560)], shade1(top, .92), 22, 8)
    if spec.get("suit"):
        P(d, [(cx - 52, Y(474)), (cx + 52, Y(474)), (cx, Y(600))], (245, 245, 245), 6)
    elif spec.get("tie") or spec.get("cardigan"):
        P(d, [(cx - 46, Y(474)), (cx, Y(520)), (cx + 46, Y(474))], (245, 245, 245) if spec.get("tie") else shade1(top, 1.25), 6)
    if spec.get("tie"):
        P(d, [(cx - 14, Y(500)), (cx + 14, Y(500)), (cx + 22, Y(640)), (cx, Y(668)), (cx - 22, Y(640))], spec["tie"], 6)
    if spec.get("cardigan"):
        L(d, [(cx, Y(520)), (cx, Y(708))], INK, 7)
        for yy in (570, 620, 670): E(d, [cx + 10, Y(yy) - 8, cx + 26, Y(yy) + 8], (240, 220, 160), 3)
    if spec.get("hood"):
        A(d, [cx - 90, Y(440), cx + 90, Y(540)], 0, 180, 12, shade1(top, .7))
        for sx in (-1, 1): L(d, [(cx + sx * 26, Y(500)), (cx + sx * 30, Y(580))], (245, 245, 245), 6)
    # head
    hcx, hcy, hr = cx, Y(285), 200 * (0.95 if kid else 1.0)
    if spec.get("patch"):
        R(d, [cx + 30, Y(600), cx + 90, Y(660)], (170, 140, 100), 6, 5)
        for k_ in range(3): L(d, [(cx + 36 + k_ * 20, Y(604)), (cx + 40 + k_ * 20, Y(656))], (90, 70, 50), 3)
    if spec.get("apron"):
        R(d, [cx - 80, Y(520), cx + 80, Y(712)], spec["apron"], 20, 7)
    if spec.get("pearls"):
        for k_ in range(-4, 5): E(d, [cx + k_ * 22 - 11, Y(488) + abs(k_) * -3 + 14 - 11, cx + k_ * 22 + 11, Y(488) + abs(k_) * -3 + 14 + 11], (250, 250, 255), 4)
    toon_hair_back(d, hcx, hcy, hr, spec)
    if fur:
        for sx in (-1, 1):   # ears
            P(d, [(hcx + sx * hr * .25, hcy - hr * .92), (hcx + sx * hr * .95, hcy - hr * 1.25), (hcx + sx * hr * .9, hcy - hr * .35)], fur, 10)
            P(d, [(hcx + sx * hr * .38, hcy - hr * .86), (hcx + sx * hr * .82, hcy - hr * 1.08), (hcx + sx * hr * .8, hcy - hr * .5)], (250, 170, 180), 0)
    E(d, [hcx - hr, hcy - hr, hcx + hr, hcy + hr], fur or HEADC, 10)
    if fur:
        if spec.get("stripe"):
            for k_ in (-1, 0, 1): P(d, [(hcx + k_ * 44 - 16, hcy - hr + 6), (hcx + k_ * 44 + 16, hcy - hr + 6), (hcx + k_ * 40, hcy - hr * .55)], spec["stripe"], 0)
            for sx in (-1, 1):
                for k_ in (0, 1): P(d, [(hcx + sx * (hr - 4), hcy + k_ * 44 - 14), (hcx + sx * (hr - 4), hcy + k_ * 44 + 14), (hcx + sx * (hr * .7), hcy + k_ * 44)], spec["stripe"], 0)
        if spec.get("spots"):
            d.ellipse([(hcx - hr * .85) * S, (hcy - hr * .8) * S, (hcx - hr * .2) * S, (hcy - hr * .15) * S], fill=spec["spots"])
            d.ellipse([(hcx + hr * .3) * S, (hcy - hr * .9) * S, (hcx + hr * .85) * S, (hcy - hr * .3) * S], fill=spec["spots2"])
        E(d, [hcx - hr, hcy - hr, hcx + hr, hcy + hr], None, 10)
        mz = (255, 250, 245)
        for sx in (-1, 1): E(d, [hcx + sx * 40 - 62, hcy + 90, hcx + sx * 40 + 62, hcy + 180], mz, 0)
        P(d, [(hcx - 20, hcy + 72), (hcx + 20, hcy + 72), (hcx, hcy + 92)], (240, 120, 140), 5)
    else:
        pass
    toon_hair_front(d, hcx, hcy, hr, spec)
    tface(d, hcx, hcy + 30 if not fur else hcy + 10, kind, blink, spec)
    if fur:
        for sx in (-1, 1):
            for k_ in (-1, 0, 1): L(d, [(hcx + sx * 95, hcy + 120 + k_ * 16), (hcx + sx * 210, hcy + 108 + k_ * 34)], INK, 4)
    if spec.get("bow"):
        P(d, [(hcx - hr * .55, hcy - hr * .8), (hcx - hr * .95, hcy - hr * 1.05), (hcx - hr * .95, hcy - hr * .5)], spec["bow"], 7)
        P(d, [(hcx - hr * .55, hcy - hr * .8), (hcx - hr * .15, hcy - hr * 1.05), (hcx - hr * .15, hcy - hr * .5)], spec["bow"], 7)
        E(d, [hcx - hr * .62, hcy - hr * .87, hcx - hr * .48, hcy - hr * .73], shade1(spec["bow"], .8), 5)
    if kind in ("happy", "laugh") and not spec.get("stache"):
        for sx in (-1, 1): d.ellipse([(hcx + sx * 112 - 26) * S, (hcy + 70) * S, (hcx + sx * 112 + 26) * S, (hcy + 92) * S], fill=(255, 150, 150, 150))
    return down(im)

def sprite(who, kind, blink, arms, flip, step=0):
    key = (who, kind, blink, arms, flip, step)
    if key not in _cache:
        if who in KIDS: im = draw_kid(KIDS[who], kind, blink, arms)
        elif who in STICKS: im = draw_stick(STICKS[who], kind, blink, arms)
        elif who in BLOCKS: im = draw_block(BLOCKS[who], kind, blink, arms, step)
        elif who in PEOPLE: im = draw_person(PEOPLE[who], kind, blink, arms)
        elif who in TOONS: im = draw_toon(TOONS[who], kind, blink, arms, step)
        else: im = DRAW[who](kind, blink, arms)
        _cache[key] = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
    return _cache[key]

# ---------- part 2: 2.5D scenes, camera, captions, render ----------
CHAR = 1.0
OUTDOOR = ("forest", "house", "pumpkins", "sky", "park", "snow", "castle", "space", "beach", "town")
def GY(kind): return LH * (0.66 if kind not in OUTDOOR else 0.68)
def depth_scale(z): return 1 - 0.45 * z
def base_y(kind, z): return LH * 0.86 - z * (LH * 0.86 - GY(kind)) * 0.7
def stage_x(x): return LW / 2 + (x - 0.5) * W

def pd(d, pts, fill, w=6): d.polygon(pts, fill=fill, outline=INK, width=w)
def shade(c, k): return tuple(int(clamp(v * k, 0, 255)) for v in c[:3])

def grad(top, bot, w, h):
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(top, float) * (1 - t) + np.array(bot, float) * t
    return Image.fromarray(np.repeat(a, w, 1).astype(np.uint8)).convert("RGBA")

def hills(d, y, col, seed, amp=60):
    pts = [(0, LH)] + [(x, y + amp * math.sin(x / 230 + seed)) for x in range(0, LW + 40, 40)] + [(LW, LH)]
    pd(d, pts, col, 8)

def tree(d, x, y, s, col):
    pd(d, [(x - 22 * s, y), (x + 22 * s, y), (x + 10 * s, y - 260 * s), (x - 10 * s, y - 260 * s)], (90, 60, 60))
    for k in range(3):
        yy = y - 220 * s - k * 90 * s; ww = (170 - k * 40) * s
        pd(d, [(x - ww, yy), (x + ww, yy), (x, yy - 200 * s)], col)

def sky_layer(kind, seed):
    rng = random.Random(seed)
    top, bot = {"space": ((8, 6, 30), (45, 25, 80)), "snow": ((45, 55, 120), (160, 150, 200)), "beach": ((30, 40, 110), (230, 140, 150))}.get(kind, ((35, 35, 105), (125, 85, 165)))
    im = grad(top, bot, LW, LH); d = ImageDraw.Draw(im, "RGBA")
    if kind in PBG:
        top_, bot_ = {"street": ((250, 170, 110), (255, 225, 170)), "ship": ((110, 180, 235), (220, 240, 250))}.get(kind, ((140, 190, 230), (230, 240, 250)))
        im = grad(top_, bot_, LW, LH); d = ImageDraw.Draw(im, "RGBA")
        for i in range(5):
            cx, cy = rng.uniform(0, LW), rng.uniform(LH * .05, LH * .3)
            for k in range(3): d.ellipse([cx + k * 80 - 100, cy - 40 - (k == 1) * 30, cx + k * 80 + 70, cy + 40], fill=(255, 255, 255, 170))
        return im
    if kind == "town":
        im = grad((90, 170, 245), (200, 232, 255), LW, LH); d = ImageDraw.Draw(im, "RGBA")
        sx_, sy_ = LW * (.25 + .5 * rng.random()), LH * .14
        d.ellipse([sx_ - 190, sy_ - 190, sx_ + 190, sy_ + 190], fill=(255, 240, 160, 90))
        d.ellipse([sx_ - 110, sy_ - 110, sx_ + 110, sy_ + 110], fill=(255, 225, 90), outline=INK, width=8)
        for i in range(5):
            cx, cy = rng.uniform(0, LW), rng.uniform(LH * .06, LH * .35)
            for k in range(3): d.ellipse([cx + k * 80 - 100, cy - 45 - (k == 1) * 35, cx + k * 80 + 70, cy + 45], fill=(255, 255, 255, 230))
        return im
    for _ in range(90):
        x, y, r = rng.uniform(0, LW), rng.uniform(0, LH * .55), rng.uniform(2, 5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 200))
    mx, my, mr = LW * (.3 + .4 * rng.random()), LH * .17, 120
    d.ellipse([mx - mr * 1.6, my - mr * 1.6, mx + mr * 1.6, my + mr * 1.6], fill=(150, 120, 190, 120))
    d.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(255, 245, 190), outline=INK, width=8)
    d.ellipse([mx - mr * .4, my - mr * .3, mx - mr * .1, my], fill=(240, 225, 160))
    for i in range(4):
        cx, cy = rng.uniform(0, LW), rng.uniform(LH * .1, LH * .4)
        for k in range(3): d.ellipse([cx + k * 70 - 90, cy - 40 - (k == 1) * 30, cx + k * 70 + 60, cy + 40], fill=(190, 170, 230, 110))
    if kind == "space":
        for (px_, py_, pr_, pc) in ((LW * .2, LH * .3, 90, (240, 140, 90)), (LW * .82, LH * .12, 55, (120, 200, 255))):
            d.ellipse([px_ - pr_, py_ - pr_, px_ + pr_, py_ + pr_], fill=pc, outline=INK, width=8)
            d.ellipse([px_ - pr_ * 1.7, py_ - pr_ * .3, px_ + pr_ * 1.7, py_ + pr_ * .3], outline=(255, 230, 160), width=8)
    if kind in OUTDOOR and kind not in ("space", "beach"):
        pts = [(0, LH)] + [(x, LH * .55 - 140 * abs(math.sin(x / 300 + seed))) for x in range(0, LW + 40, 40)] + [(LW, LH)]
        d.polygon(pts, fill=(80, 70, 140))
    return im

PROPS = {
    "bedroom": [dict(kind="bed", x=.22, z=.45, w=460, h=150, dp=230, col=(90, 140, 220)), dict(kind="crate", x=.86, z=.15, w=210, h=170, dp=150, col=(240, 180, 70))],
    "attic": [dict(kind="crate", x=.12, z=.5, w=260, h=240, dp=200, col=(200, 150, 90)), dict(kind="crate", x=.88, z=.35, w=230, h=200, dp=180, col=(185, 135, 80)), dict(kind="crate", x=.9, z=.0, w=150, h=120, dp=110, col=(210, 160, 100))],
    "kitchen": [dict(kind="box", x=.85, z=.6, w=520, h=330, dp=180, col=(245, 245, 250)), dict(kind="table", x=.3, z=.45, w=380, h=190, dp=230, col=(170, 110, 70))],
    "pumpkins": [dict(kind="hay", x=.1, z=.2, w=260, h=170, dp=200, col=(235, 200, 90)), dict(kind="hay", x=.9, z=.5, w=240, h=150, dp=190, col=(225, 190, 85))],
    "snow": [dict(kind="gift", x=.86, z=.3, w=220, h=190, dp=180, col=(225, 60, 70)), dict(kind="gift", x=.12, z=.5, w=180, h=150, dp=150, col=(60, 170, 110))],
    "castle": [dict(kind="box", x=.1, z=.35, w=220, h=170, dp=200, col=(150, 150, 165)), dict(kind="box", x=.9, z=.5, w=200, h=230, dp=180, col=(140, 140, 160))],
    "space": [dict(kind="box", x=.88, z=.35, w=200, h=260, dp=180, col=(200, 210, 225))],
    "beach": [dict(kind="box", x=.13, z=.35, w=260, h=150, dp=220, col=(235, 205, 140)), dict(kind="crate", x=.87, z=.5, w=200, h=150, dp=160, col=(160, 100, 60))],
    "shop": [dict(kind="table", x=.82, z=.35, w=420, h=230, dp=170, col=(130, 85, 55))],
    "office": [dict(kind="table", x=.18, z=.4, w=420, h=200, dp=200, col=(120, 80, 55))],
    "ship": [dict(kind="crate", x=.1, z=.45, w=180, h=160, dp=150, col=(170, 120, 70)), dict(kind="crate", x=.9, z=.3, w=150, h=130, dp=130, col=(160, 110, 65))],
    "street": [dict(kind="box", x=.9, z=.5, w=120, h=150, dp=110, col=(70, 110, 80))],
    "town": [dict(kind="crate", x=.1, z=.5, w=170, h=150, dp=140, col=(200, 150, 90)), dict(kind="box", x=.9, z=.45, w=110, h=200, dp=110, col=(90, 160, 220))],
    "park": [dict(kind="box", x=.85, z=.45, w=240, h=420, dp=200, col=(235, 90, 90)), dict(kind="box", x=.15, z=.3, w=380, h=90, dp=260, col=(240, 210, 140))],
}

PBG = ("street", "shop", "ship", "office", "living", "classroom", "hallway", "yard")

def wood(d, box, col, plank=60, vertical=False):
    x0, y0, x1, y1 = box; d.rectangle(box, fill=col)
    rng = random.Random(int(x0 + y0))
    if vertical:
        for x in range(int(x0), int(x1), plank): d.line([(x, y0), (x, y1)], fill=shade(col, .78), width=4)
    else:
        for y in range(int(y0), int(y1), plank):
            d.line([(x0, y), (x1, y)], fill=shade(col, .78), width=4)
            for x in range(int(x0) + rng.randint(0, 200), int(x1), 260): d.line([(x, y), (x, y + plank)], fill=shade(col, .82), width=3)

def people_stage(kind, seed):
    rng = random.Random(seed)
    im = Image.new("RGBA", (LW, LH), (0, 0, 0, 0)); d = ImageDraw.Draw(im, "RGBA"); g = GY(kind)
    if kind == "street":
        cols = [(196, 120, 90), (120, 150, 170), (210, 175, 110), (150, 120, 150), (120, 160, 120)]
        signs = ["BAKERY", "TOYS", "CAFE", "BOOKS", "HATS", "SWEETS"]
        x = -60
        while x < LW:
            w_ = rng.uniform(340, 430); h_ = rng.uniform(820, 1000); c_ = rng.choice(cols); by = g + 20
            d.rectangle([x, by - h_, x + w_, by], fill=c_, outline=INK, width=8)
            for yy in range(int(by - h_ + 40), int(by - 380), 46): d.line([(x, yy), (x + w_, yy)], fill=shade(c_, .9), width=3)
            for wx in (x + w_ * .14, x + w_ * .58):
                for wy in (by - h_ + 90, by - h_ + 300):
                    d.rounded_rectangle([wx, wy, wx + w_ * .28, wy + 150], 10, fill=(255, 214, 130), outline=INK, width=7)
                    d.line([(wx + w_ * .14, wy), (wx + w_ * .14, wy + 150)], fill=INK, width=5)
            d.rectangle([x + 20, by - 360, x + w_ - 20, by - 300], fill=(60, 45, 40), outline=INK, width=6)
            tf_ = font(46); t_ = rng.choice(signs); tw = d.textlength(t_, font=tf_)
            d.text((x + w_ / 2 - tw / 2, by - 356), t_, font=tf_, fill=(250, 220, 140))
            ac = rng.choice([(200, 60, 60), (60, 120, 180), (60, 140, 90), (220, 160, 50)])
            for k_ in range(6):
                xa = x + 10 + k_ * (w_ - 20) / 6
                d.polygon([(xa, by - 300), (xa + (w_ - 20) / 6, by - 300), (xa + (w_ - 20) / 6 + 6, by - 230), (xa + 6, by - 230)], fill=ac if k_ % 2 == 0 else (250, 245, 235), outline=INK)
            d.rectangle([x + 30, by - 220, x + w_ - 30, by], fill=(255, 220, 150), outline=INK, width=7)
            d.rectangle([x + w_ / 2 - 50, by - 220, x + w_ / 2 + 50, by], fill=shade(c_, .55), outline=INK, width=7)
            x += w_ + 6
        d.rectangle([0, g + 20, LW, LH], fill=(150, 140, 135))
        for y in range(int(g + 40), LH, 44):
            off = (y // 44) % 2 * 40
            for xx in range(-80 + off, LW, 80): d.rounded_rectangle([xx + 3, y + 3, xx + 77, y + 41], 10, fill=(165, 155, 150), outline=(120, 112, 110), width=3)
        for lx in (LW * .12, LW * .88):
            d.rectangle([lx - 10, g - 520, lx + 10, g + 40], fill=(40, 45, 50), outline=INK, width=4)
            d.polygon([(lx - 44, g - 520), (lx + 44, g - 520), (lx + 30, g - 600), (lx - 30, g - 600)], fill=(255, 230, 150), outline=INK)
            d.ellipse([lx - 160, g - 680, lx + 160, g - 440], fill=(255, 220, 140, 40))
    elif kind == "ship":
        d.rectangle([0, g - 360, LW, g - 120], fill=(60, 120, 170))
        for j in range(14):
            yy = g - 340 + j * 17; xx = rng.uniform(0, LW)
            d.line([(xx, yy), (xx + rng.uniform(80, 200), yy)], fill=(200, 230, 245, 140), width=4)
        d.rectangle([LW * .8 - 24, g - 560, LW * .8 + 24, g - 360], fill=(240, 240, 235), outline=INK, width=5)
        d.rectangle([LW * .8 - 24, g - 500, LW * .8 + 24, g - 470], fill=(200, 60, 60))
        d.rectangle([LW * .8 - 30, g - 590, LW * .8 + 30, g - 560], fill=(255, 220, 120), outline=INK, width=5)
        mx = LW * .3
        d.rectangle([mx - 22, 0, mx + 22, g - 60], fill=(120, 80, 50), outline=INK, width=6)
        d.polygon([(mx + 30, 120), (mx + 420, 220), (mx + 380, g - 520), (mx + 30, g - 560)], fill=(245, 238, 220), outline=INK)
        for k_ in range(5): d.line([(mx, 60 + k_ * 40), (LW, g - 200 + k_ * 30)], fill=(90, 70, 50), width=4)
        d.rectangle([0, g - 140, LW, g - 110], fill=(150, 90, 50), outline=INK, width=6)
        for xx in range(20, LW, 90): d.rectangle([xx, g - 112, xx + 18, g + 10], fill=(140, 85, 48), outline=INK, width=4)
        d.rectangle([0, g, LW, g + 30], fill=(130, 75, 40), outline=INK, width=6)
        wood(d, [0, g + 30, LW, LH], (185, 125, 75), 58)
    else:   # shop / office: indoor
        wall = {"shop": (150, 110, 80), "office": (120, 140, 125)}[kind]
        wood(d, [0, 0, LW, g], wall, 70, vertical=True)
        d.rectangle([0, g - 220, LW, g], fill=shade(wall, .75), outline=INK, width=6)
        wood(d, [0, g, LW, LH], (165, 110, 70) if kind == "shop" else (130, 95, 70), 60)
        if kind == "shop":
            for sy in (g - 900, g - 680, g - 460):
                d.rectangle([60, sy, LW - 60, sy + 26], fill=(110, 70, 45), outline=INK, width=5)
                xx = 90
                while xx < LW - 140:
                    t_ = rng.random(); w_ = rng.uniform(50, 90); h_ = rng.uniform(80, 170); c_ = rng.choice([(200, 70, 70), (70, 140, 200), (240, 190, 80), (110, 170, 110), (230, 230, 220)])
                    if t_ < .5:
                        d.rounded_rectangle([xx, sy - h_, xx + w_, sy], 14, fill=c_ + (220,), outline=INK, width=5)
                        d.rectangle([xx + 8, sy - h_ - 20, xx + w_ - 8, sy - h_ + 4], fill=(150, 110, 70), outline=INK, width=4)
                    else: d.rectangle([xx, sy - h_, xx + w_, sy], fill=c_, outline=INK, width=5)
                    xx += w_ + rng.uniform(8, 26)
        else:
            x0, y0, x1, y1 = LW * .55, LH * .1, LW * .9, LH * .4
            d.rectangle([x0, y0, x1, y1], fill=(0, 0, 0, 0)); d.rectangle([x0, y0, x1, y1], outline=INK, width=14)
            d.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], fill=INK, width=10)
            d.rectangle([LW * .12, LH * .14, LW * .34, LH * .3], fill=(230, 210, 150), outline=INK, width=10)
            d.rectangle([LW * .14, LH * .16, LW * .32, LH * .28], fill=(120, 160, 140))
            d.ellipse([LW * .2, LH * .19, LW * .26, LH * .24], fill=(250, 220, 120))
    return im


TOONBG = ("living", "classroom", "hallway", "yard")
def _window(d, x0, y0, x1, y1, frame=(250, 250, 245), curtain=None):
    d.rectangle([x0, y0, x1, y1], fill=(0, 0, 0, 0))
    d.rectangle([x0, y0, x1, y1], outline=INK, width=12)
    d.rectangle([x0 + 6, y0 + 6, x1 - 6, y1 - 6], outline=frame, width=14)
    d.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], fill=frame, width=16)
    d.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], fill=frame, width=16)
    if curtain:
        for sx, xx in ((-1, x0), (1, x1)):
            pts = [(xx - sx * 10, y0 - 40), (xx + sx * 120, y0 - 40), (xx + sx * 90, y1 + 60), (xx - sx * 30, y1 + 80)]
            d.polygon(pts, fill=curtain, outline=INK, width=8)
            for j in range(1, 4): d.line([(xx + sx * 30 * j, y0 - 30), (xx + sx * 24 * j, y1 + 60)], fill=shade(curtain, .85), width=5)
        d.rectangle([x0 - 60, y0 - 60, x1 + 60, y0 - 36], fill=(120, 80, 50), outline=INK, width=6)

def _floor(d, g, col, planks=True):
    d.rectangle([0, g, LW, LH], fill=col)
    if planks:
        rng = random.Random(3)
        for y in range(int(g), int(LH), 70):
            d.line([(0, y), (LW, y)], fill=shade(col, .86), width=4)
            for x in range(rng.randint(0, 300), LW, 380): d.line([(x, y), (x, y + 70)], fill=shade(col, .88), width=3)
    d.rectangle([0, g - 34, LW, g + 4], fill=(250, 248, 240), outline=INK, width=6)

def toon_stage(kind, seed):
    rng = random.Random(seed)
    im = Image.new("RGBA", (LW, LH), (0, 0, 0, 0)); d = ImageDraw.Draw(im, "RGBA"); g = GY(kind)
    if kind == "living":
        wall = (238, 222, 196); d.rectangle([0, 0, LW, g], fill=wall)
        for x in range(0, LW, 90): d.rectangle([x, 0, x + 40, g], fill=shade(wall, .97))
        _window(d, LW * .07, LH * .1, LW * .33, LH * .36, curtain=(120, 160, 200))
        d.rectangle([LW * .44, LH * .12, LW * .6, LH * .25], fill=(160, 110, 70), outline=INK, width=10)
        d.rectangle([LW * .46, LH * .135, LW * .58, LH * .235], fill=(170, 210, 230))
        d.polygon([(LW * .46, LH * .235), (LW * .51, LH * .17), (LW * .55, LH * .21), (LW * .58, LH * .18), (LW * .58, LH * .235)], fill=(110, 170, 110))
        _floor(d, g, (196, 146, 98))
        d.ellipse([LW * .2, g + 150, LW * .8, g + 420], fill=(180, 80, 70), outline=INK, width=6)
        d.ellipse([LW * .25, g + 180, LW * .75, g + 390], outline=(230, 180, 120), width=8)
        # sofa (left)
        sx0, sx1, sy = LW * .0, LW * .36, g + 40
        R_ = lambda b, c, r=30: d.rounded_rectangle(b, r, fill=c, outline=INK, width=8)
        R_([sx0 - 40, sy - 300, sx1, sy - 110], (225, 150, 90), 40)
        R_([sx0 - 40, sy - 150, sx1 + 30, sy], (235, 165, 100), 30)
        R_([sx1 - 40, sy - 230, sx1 + 50, sy], (215, 140, 85), 30)
        R_([sx0 + 40, sy - 260, sx0 + 200, sy - 150], (250, 220, 120), 30)
        # tv on stand (right)
        tx0, tx1 = LW * .66, LW * .98
        R_([tx0, g - 120, tx1, g + 60], (150, 100, 65), 12)
        d.line([((tx0 + tx1) / 2, g - 110), ((tx0 + tx1) / 2, g + 50)], fill=INK, width=6)
        R_([tx0 + 20, g - 520, tx1 - 20, g - 150], (30, 32, 40), 14)
        d.polygon([(tx0 + 60, g - 490), (tx0 + 160, g - 490), (tx0 + 70, g - 190), (tx0 + 40, g - 190)], fill=(255, 255, 255, 40))
        d.rectangle([(tx0 + tx1) / 2 - 30, g - 150, (tx0 + tx1) / 2 + 30, g - 120], fill=(30, 32, 40), outline=INK, width=6)
        # lamp + plant
        d.line([(LW * .42, g - 30), (LW * .42, g - 420)], fill=INK, width=12)
        d.polygon([(LW * .37, g - 420), (LW * .47, g - 420), (LW * .45, g - 540), (LW * .39, g - 540)], fill=(250, 225, 150), outline=INK, width=8)
        d.ellipse([LW * .38, g - 50, LW * .46, g - 10], fill=(80, 70, 70), outline=INK, width=6)
    elif kind == "classroom":
        wall = (206, 226, 208); d.rectangle([0, 0, LW, g], fill=wall)
        d.rectangle([0, g - 330, LW, g], fill=shade(wall, .9))
        bx0, by0, bx1, by1 = LW * .2, LH * .1, LW * .8, LH * .38
        d.rectangle([bx0 - 24, by0 - 24, bx1 + 24, by1 + 24], fill=(170, 120, 75), outline=INK, width=10)
        d.rectangle([bx0, by0, bx1, by1], fill=(45, 95, 75), outline=INK, width=6)
        ft = font(90); chalk = (235, 240, 230)
        txt = rng.choice([["2 + 2 = 4", "a + b = c"], ["5 x 5 = 25", "H2O = water"], ["1 + 1 = 2", "100 % effort"], ["7 x 8 = 56", "Read every day"]])
        d.text((bx0 + 70, by0 + 60), txt[0], font=ft, fill=chalk); d.text((bx0 + 70, by0 + 200), txt[1], font=font(76), fill=chalk)
        d.line([(bx0 + 70, by0 + 330), (bx0 + 520, by0 + 310)], fill=chalk, width=6)
        d.rectangle([bx0, by1 + 8, bx1, by1 + 30], fill=(150, 105, 65), outline=INK, width=5)
        d.ellipse([LW * .86, LH * .06, LW * .96, LH * .06 + LW * .1], fill=(255, 255, 255), outline=INK, width=8)
        cxk, cyk = LW * .91, LH * .06 + LW * .05
        d.line([(cxk, cyk), (cxk, cyk - 45)], fill=INK, width=8); d.line([(cxk, cyk), (cxk + 35, cyk + 10)], fill=INK, width=8)
        d.rectangle([LW * .02, LH * .14, LW * .14, g - 40], fill=(160, 110, 70), outline=INK, width=8)
        for sy in range(int(LH * .14) + 140, int(g - 60), 150):
            d.rectangle([LW * .02, sy, LW * .14, sy + 16], fill=(120, 80, 50))
            xx = LW * .03
            while xx < LW * .13:
                w_ = rng.uniform(16, 28); d.rectangle([xx, sy - rng.uniform(70, 110), xx + w_, sy], fill=rng.choice([(200, 70, 70), (70, 140, 200), (240, 190, 80), (110, 170, 110)]), outline=INK, width=3); xx += w_ + 3
        _floor(d, g, (180, 140, 100))
        for dx in (LW * .15, LW * .5, LW * .85):
            d.rectangle([dx - 150, g - 20, dx + 150, g + 10], fill=(200, 150, 95), outline=INK, width=6)
            for sx in (-1, 1): d.line([(dx + sx * 130, g + 10), (dx + sx * 130, g + 110)], fill=INK, width=10)
    elif kind == "hallway":
        wall = (232, 232, 240); d.rectangle([0, 0, LW, g], fill=wall)
        d.rectangle([0, 0, LW, LH * .05], fill=(200, 205, 220))
        x = 20
        while x < LW:
            col = (70, 120, 200) if (x // 170) % 5 else (230, 110, 80)
            d.rectangle([x, LH * .14, x + 160, g - 10], fill=col, outline=INK, width=7)
            for j in range(4): d.line([(x + 40, LH * .17 + j * 22), (x + 120, LH * .17 + j * 22)], fill=shade(col, .7), width=5)
            d.rectangle([x + 118, LH * .38, x + 132, LH * .44], fill=(220, 220, 230), outline=INK, width=4)
            x += 170
        tile = 130
        for yy in range(int(g), int(LH), tile):
            for xx in range(0, LW, tile):
                d.rectangle([xx, yy, xx + tile, yy + tile], fill=(225, 220, 205) if ((xx + yy) // tile) % 2 else (200, 195, 180))
        d.rectangle([0, g - 14, LW, g + 4], fill=(120, 120, 140), outline=INK, width=5)
    elif kind == "yard":
        hx0 = LW * .62
        d.rectangle([hx0, LH * .12, LW, g], fill=(235, 205, 160), outline=INK, width=10)
        for y in range(int(LH * .12), int(g), 50): d.line([(hx0, y), (LW, y)], fill=(215, 185, 140), width=4)
        _window(d, hx0 + 150, LH * .2, hx0 + 450, LH * .36)
        for x in range(-20, int(hx0), 70):
            d.rectangle([x, g - 330, x + 56, g + 10], fill=(250, 250, 245), outline=INK, width=6)
            d.polygon([(x, g - 330), (x + 28, g - 370), (x + 56, g - 330)], fill=(250, 250, 245), outline=INK, width=6)
        d.rectangle([-10, g - 260, hx0, g - 230], fill=(240, 240, 235), outline=INK, width=5)
        d.rectangle([LW * .14, g - 700, LW * .18, g - 60], fill=(140, 95, 60), outline=INK, width=8)
        for (ox, oy, r_) in ((0, -760, 230), (-150, -640, 170), (150, -650, 180)):
            d.ellipse([LW * .16 + ox - r_, g + oy - r_, LW * .16 + ox + r_, g + oy + r_], fill=(90, 170, 90), outline=INK, width=8)
        d.rectangle([0, g - 20, LW, LH], fill=(130, 200, 100))
        for _ in range(140):
            gx, gy = rng.uniform(0, LW), rng.uniform(g, LH)
            d.line([(gx, gy), (gx + rng.uniform(-8, 8), gy - 26)], fill=(95, 165, 75), width=5)
        for _ in range(10):
            fx_, fy_ = rng.uniform(0, LW), rng.uniform(g + 20, g + 260)
            d.ellipse([fx_ - 14, fy_ - 14, fx_ + 14, fy_ + 14], fill=rng.choice([(250, 120, 140), (255, 220, 80), (250, 250, 250)]), outline=INK, width=4)
    return im

def stage_layer(kind, seed):
    if kind in TOONBG: return toon_stage(kind, seed)
    if kind in PBG: return people_stage(kind, seed)
    rng = random.Random(seed)
    im = Image.new("RGBA", (LW, LH), (0, 0, 0, 0)); d = ImageDraw.Draw(im, "RGBA")
    g = GY(kind)
    if kind in OUTDOOR:
        if kind == "beach":
            d.rectangle([0, g - 150, LW, g + 40], fill=(50, 70, 150))
            for j in range(7):
                yy = g - 130 + j * 24; ww = 60 + j * 30
                d.line([(LW * .5 - ww, yy), (LW * .5 + ww, yy)], fill=(255, 240, 190, 160), width=8)
        else:
            hills(d, g - 120, {"space": (90, 85, 110), "snow": (200, 210, 235)}.get(kind, (70, 80, 130)), seed, 70)
        if kind == "snow":
            for i in range(9):
                tx, ty, ts = rng.uniform(0, LW), g - rng.uniform(40, 100), rng.uniform(.8, 1.1)
                tree(d, tx, ty, ts, (40, 95, 90))
                for kk in range(3):
                    yy = ty - 220 * ts - kk * 90 * ts - 200 * ts
                    d.polygon([(tx, yy), (tx - 45 * ts, yy + 60 * ts), (tx + 45 * ts, yy + 60 * ts)], fill=(250, 252, 255))
        if kind == "castle":
            cx_, cy_ = LW * .5, g + 30
            pd(d, [(cx_ - 330, cy_), (cx_ - 330, cy_ - 420), (cx_ + 330, cy_ - 420), (cx_ + 330, cy_)], (120, 115, 150), 10)
            for tx in (cx_ - 360, cx_ + 360):
                pd(d, [(tx - 90, cy_), (tx - 90, cy_ - 640), (tx + 90, cy_ - 640), (tx + 90, cy_)], (105, 100, 140), 10)
                pd(d, [(tx - 120, cy_ - 640), (tx, cy_ - 860), (tx + 120, cy_ - 640)], (170, 80, 120), 10)
                d.rounded_rectangle([tx - 30, cy_ - 520, tx + 30, cy_ - 440], 20, fill=(255, 220, 110), outline=INK, width=8)
            for i in range(7): d.rectangle([cx_ - 330 + i * 100, cy_ - 470, cx_ - 270 + i * 100, cy_ - 420], fill=(120, 115, 150), outline=INK, width=8)
            d.chord([cx_ - 110, cy_ - 300, cx_ + 110, cy_ + 100], 180, 360, fill=(90, 60, 50), outline=INK, width=10)
        if kind == "forest":
            for i in range(9): tree(d, rng.uniform(0, LW), g - rng.uniform(40, 100), rng.uniform(.8, 1.1), (60, 95, 115))
        if kind == "house":
            hx, hy = LW * .5, g + 40
            pd(d, [(hx - 300, hy), (hx - 280, hy - 480), (hx + 290, hy - 470), (hx + 300, hy)], (150, 110, 170), 10)
            pd(d, [(hx - 360, hy - 460), (hx + 20, hy - 820), (hx + 360, hy - 450)], (90, 70, 120), 10)
            d.rounded_rectangle([hx - 60, hy - 230, hx + 60, hy], 50, fill=(120, 80, 60), outline=INK, width=10)
            for wx, wy in ((hx - 180, hy - 380), (hx + 160, hy - 370), (hx, hy - 610)):
                d.rounded_rectangle([wx - 60, wy - 70, wx + 60, wy + 70], 14, fill=(255, 220, 110), outline=INK, width=10)
                d.line([(wx, wy - 70), (wx, wy + 70)], fill=INK, width=8); d.line([(wx - 60, wy), (wx + 60, wy)], fill=INK, width=8)
        if kind == "town":
            rngt = random.Random(seed + 3); cols = [(240, 120, 110), (120, 190, 230), (250, 205, 100), (160, 130, 220), (130, 200, 140), (245, 160, 90)]
            x = -40
            while x < LW:
                w_ = rngt.uniform(230, 330); h_ = rngt.uniform(380, 620); c_ = rngt.choice(cols); by_ = g + 30
                pd(d, [(x, by_), (x, by_ - h_), (x + w_, by_ - h_), (x + w_, by_)], c_, 10)
                if rngt.random() < .5: pd(d, [(x - 20, by_ - h_), (x + w_ / 2, by_ - h_ - 160), (x + w_ + 20, by_ - h_)], shade(c_, .7), 10)
                else: d.rectangle([x - 12, by_ - h_ - 26, x + w_ + 12, by_ - h_ + 4], fill=shade(c_, .7), outline=INK, width=8)
                for wy in range(int(by_ - h_ + 60), int(by_ - 170), 130):
                    for wx in (x + w_ * .22, x + w_ * .62):
                        d.rounded_rectangle([wx, wy, wx + w_ * .18, wy + 80], 8, fill=(255, 225, 120) if rngt.random() < .7 else (90, 100, 150), outline=INK, width=7)
                d.rounded_rectangle([x + w_ / 2 - 40, by_ - 150, x + w_ / 2 + 40, by_], 30, fill=shade(c_, .55), outline=INK, width=8)
                x += w_ + rngt.uniform(10, 40)
            for lx_ in (LW * .2, LW * .8):
                d.rectangle([lx_ - 8, g - 330, lx_ + 8, g + 30], fill=(60, 60, 75), outline=INK, width=4)
                d.ellipse([lx_ - 34, g - 370, lx_ + 34, g - 310], fill=(255, 235, 140), outline=INK, width=6)
        if kind == "park":
            for i in range(5): tree(d, rng.uniform(0, LW), g - rng.uniform(40, 90), rng.uniform(.7, .9), (70, 130, 100))
        gcol = {"pumpkins": (95, 140, 70), "sky": (60, 55, 95), "snow": (235, 240, 252), "space": (160, 160, 180), "beach": (235, 210, 155), "castle": (70, 115, 85), "town": (150, 150, 165)}.get(kind, (60, 120, 90))
        hills(d, g, gcol, seed + 1, 30 if kind != "sky" else 50)
        for i in range(60):
            x, y = rng.uniform(0, LW), rng.uniform(g + 60, LH)
            d.line([(x, y), (x - 8, y - 22)], fill=shade(gcol, 1.25), width=5); d.line([(x, y), (x + 9, y - 20)], fill=shade(gcol, 1.25), width=5)
        if kind == "space":
            for i in range(9):
                x, y, r = rng.uniform(0, LW), rng.uniform(g + 80, LH - 60), rng.uniform(40, 90)
                d.ellipse([x - r, y - r * .35, x + r, y + r * .35], fill=shade(gcol, .8), outline=INK, width=6)
        if kind == "pumpkins":
            for i in range(8):
                x, y, s = rng.uniform(0, LW), rng.uniform(g + 120, LH - 40), rng.uniform(.4, .7)
                for off in (-60, 60, 0): d.ellipse([x + (off - 70) * s, y - 110 * s, x + (off + 70) * s, y + 110 * s], fill=(240, 130, 40), outline=INK, width=6)
                d.rectangle([x - 10 * s, y - 150 * s, x + 10 * s, y - 100 * s], fill=(90, 140, 60), outline=INK, width=4)
        return im
    wall = {"bedroom": (110, 120, 190), "attic": (140, 100, 90), "kitchen": (120, 170, 160)}[kind]
    floor = {"bedroom": (150, 100, 90), "attic": (110, 80, 70), "kitchen": (210, 190, 150)}[kind]
    d.rectangle([0, 0, LW, g], fill=wall)
    for x in range(0, LW, 120): d.line([(x, 0), (x, g)], fill=shade(wall, .92), width=6)
    d.rectangle([0, g, LW, LH], fill=floor)
    for j in range(1, 9):
        y = g + (LH - g) * (j / 9) ** 1.7; d.line([(0, y), (LW, y)], fill=shade(floor, .85), width=5)
    d.rectangle([0, g - 40, LW, g], fill=shade(wall, .75), outline=INK, width=8)
    clear = (0, 0, 0, 0)
    if kind == "attic":
        pd(d, [(0, 0), (LW * .5, 0), (0, LH * .32)], (90, 65, 60), 10); pd(d, [(LW, 0), (LW * .5, 0), (LW, LH * .32)], (90, 65, 60), 10)
        wx, wy, wr = LW * .5, LH * .2, 150
        d.ellipse([wx - wr, wy - wr, wx + wr, wy + wr], fill=clear)
        d.ellipse([wx - wr, wy - wr, wx + wr, wy + wr], outline=INK, width=14)
        d.line([(wx - wr, wy), (wx + wr, wy)], fill=INK, width=12); d.line([(wx, wy - wr), (wx, wy + wr)], fill=INK, width=12)
    else:
        x0, y0, x1, y1 = (LW * .32, LH * .12, LW * .62, LH * .36) if kind == "bedroom" else (LW * .2, LH * .1, LW * .48, LH * .3)
        d.rectangle([x0, y0, x1, y1], fill=clear)
        d.rectangle([x0, y0, x1, y1], outline=INK, width=14)
        d.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], fill=INK, width=12); d.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], fill=INK, width=12)
        for sx in (x0 - 70, x1 + 10): d.rectangle([sx, y0 - 20, sx + 60, y1 + 40], fill=(230, 110, 130) if kind == "bedroom" else (240, 230, 120), outline=INK, width=8)
        if kind == "bedroom":
            d.rounded_rectangle([LW * .72, LH * .14, LW * .86, LH * .26], 10, fill=(250, 230, 140), outline=INK, width=8)
            d.polygon([(LW * .79, LH * .16), (LW * .77, LH * .23), (LW * .82, LH * .23)], fill=(255, 140, 80))
        if kind == "kitchen":
            for i in range(3):
                px = LW * (.6 + i * .1); d.line([(px, 0), (px, LH * .12)], fill=INK, width=6)
                d.chord([px - 60, LH * .12 - 30, px + 60, LH * .12 + 60], 180, 360, fill=(220, 120, 60), outline=INK, width=8)
    return im

def fg_layer(kind, seed):
    rng = random.Random(seed + 7)
    if kind in PBG or kind == "town": return Image.new("RGBA", (LW, LH), (0, 0, 0, 0))
    im = Image.new("RGBA", (LW, LH), (0, 0, 0, 0)); d = ImageDraw.Draw(im, "RGBA")
    if kind in OUTDOOR:
        for sx in (0, LW):
            for k in range(4):
                x = sx + (1 if sx == 0 else -1) * rng.uniform(0, 260); y = LH - rng.uniform(0, 160); r = rng.uniform(130, 210)
                d.ellipse([x - r, y - r, x + r, y + r], fill=(25, 45, 50))
    else:
        d.rounded_rectangle([-60, LH - 260, 260, LH + 60], 40, fill=(45, 30, 50))
        d.ellipse([LW - 300, LH - 220, LW + 80, LH + 120], fill=(45, 30, 50))
    return im.filter(ImageFilter.GaussianBlur(10))

def draw_prop(d, p, kind, vpx):
    s = depth_scale(p["z"]); by = base_y(kind, p["z"]); x = stage_x(p["x"])
    w, h, dp = p["w"] * s, p["h"] * s, p["dp"] * s
    fx0, fx1, fy0 = x - w / 2, x + w / 2, by - h
    ox = clamp((vpx - x) * 0.22 * s, -dp * .8, dp * .8); oy = -dp * .5
    d.ellipse([fx0 - 20, by - 18, fx1 + 20 + ox, by + 18], fill=(0, 0, 0, 70))
    c = p["col"]
    if ox > 0: pd(d, [(fx1, fy0), (fx1 + ox, fy0 + oy), (fx1 + ox, by + oy), (fx1, by)], shade(c, .7))
    else: pd(d, [(fx0, fy0), (fx0 + ox, fy0 + oy), (fx0 + ox, by + oy), (fx0, by)], shade(c, .7))
    pd(d, [(fx0, fy0), (fx1, fy0), (fx1 + ox, fy0 + oy), (fx0 + ox, fy0 + oy)], shade(c, 1.18))
    pd(d, [(fx0, fy0), (fx1, fy0), (fx1, by), (fx0, by)], c)
    if p["kind"] == "crate":
        d.line([(fx0, fy0), (fx1, by)], fill=shade(c, .6), width=8); d.line([(fx1, fy0), (fx0, by)], fill=shade(c, .6), width=8)
    elif p["kind"] == "gift":
        d.rectangle([x - 14 * s, fy0, x + 14 * s, by], fill=(255, 215, 60), outline=INK, width=5)
        d.ellipse([x - 50 * s + ox * .5, fy0 + oy * .5 - 40 * s, x + ox * .5, fy0 + oy * .5], fill=(255, 215, 60), outline=INK, width=5)
        d.ellipse([x + ox * .5, fy0 + oy * .5 - 40 * s, x + 50 * s + ox * .5, fy0 + oy * .5], fill=(255, 215, 60), outline=INK, width=5)
    elif p["kind"] == "hay":
        for k in (1, 2): d.line([(fx0, fy0 + h * k / 3), (fx1, fy0 + h * k / 3)], fill=shade(c, .75), width=6)
    elif p["kind"] == "bed":
        d.rounded_rectangle([fx0 + 10 + ox * .5, fy0 + oy * .8 - 50 * s, fx0 + 160 * s + ox * .5, fy0 + oy * .2], 20, fill=(255, 255, 255), outline=INK, width=6)
        d.rectangle([fx0 + w * .45, fy0, fx1, by - h * .35], fill=shade(c, 1.3), outline=INK, width=6)
    elif p["kind"] == "table":
        d.rectangle([fx0 + 10, fy0 + h * .25, fx1 - 10, by], fill=shade(c, .55), outline=INK, width=6)

CAMS = {"push": lambda k, t: (0, 1 + .14 * k), "pull": lambda k, t: (0, 1.14 - .14 * k),
        "left": lambda k, t: (.55 - 1.1 * k, 1.06), "right": lambda k, t: (-.55 + 1.1 * k, 1.06),
        "orbit": lambda k, t: (-.7 + 1.4 * k, 1.1 + .04 * math.sin(k * math.pi)),
        "still": lambda k, t: (.06 * math.sin(t * .6), 1.03 + .015 * math.sin(t * .5))}

def view_box(pan, zoom, f, cyk=.35):
    z = 1 + (zoom - 1) * f; p = pan * f
    vw, vh = W / z, H / z
    cx = clamp(LW / 2 + p * (LW - W) / 2, vw / 2, LW - vw / 2)
    cy = LH - vh / 2 - (LH - vh) * cyk
    return (cx - vw / 2, cy - vh / 2, cx + vw / 2, cy + vh / 2), cx

def actor_xform(c, f, n, seed):
    t = f / FPS; act = c.get("act", "idle")
    x = c.get("x", .5); y = 0; sx = sy = 1
    br = math.sin(t * 2.4 + seed) * .015; sy += br; sx -= br * .5
    ang = math.sin(t * 1.3 + seed) * 1.5
    if act == "bounce":
        ph = abs(math.sin(t * 5 + seed)); y -= ph * 40; sy += (1 - ph) * .05 - .02
    elif act == "shiver":
        x += math.sin(f * 2.1) * .006; ang += math.sin(f * 1.7) * 2
    elif act == "float":
        y -= 60 + math.sin(t * 2 + seed) * 30; ang += math.sin(t * 1.1) * 4
    elif act == "wave":
        ang += math.sin(t * 6) * 3
    elif act == "jump":
        k = f % 24 / 24; y -= math.sin(k * math.pi) * 130; sy += .08 * math.cos(k * math.pi * 2) * (k < .15)
    elif act == "peek":
        y += (1 - back(f / 18)) * 600
    elif act == "spin":
        sx *= math.cos(t * 6)
    elif act == "dance":
        y -= abs(math.sin(t * 8 + seed)) * 45; ang += math.sin(t * 4 + seed) * 9
    elif act == "run":
        k = ease(f / max(1, n - 1)); x = c.get("x", .2) + (c.get("to", .8) - c.get("x", .2)) * k
        y -= abs(math.sin(t * 12)) * 30; ang += 6 * (1 if c.get("to", .8) > c.get("x", .2) else -1)
    elif act == "walk":
        k = ease(f / max(1, n - 1)); x = c.get("x", .2) + (c.get("to", .8) - c.get("x", .2)) * k
        y -= abs(math.sin(t * 7)) * 22; ang += math.sin(t * 7) * 3
    if c.get("enter"):
        k = back(min(1, f / 16)); x += (-0.75 if c["enter"] == "left" else 0.75) * (1 - k)
    return x, y, ang, sx, sy

MFONT = next(iter(glob.glob("/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[[]wght[]].ttf")), None)
def font(sz): return ImageFont.truetype(FONT, sz)
def capfont(sz):
    if STYLE != "people" or not MFONT: return font(sz)
    f_ = ImageFont.truetype(MFONT, sz)
    try: f_.set_variation_by_axes([800])
    except Exception: pass
    return f_

def caption_chunks(text, dur):
    words = text.replace("—", " ").split()
    chunks, cur = [], []
    for w_ in words:
        cur.append(w_)
        if len(cur) >= 3 or w_[-1] in ".!?,;:" or sum(len(x) for x in cur) > 14:
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    wts = [sum(len(x) + 2 for x in ch) for ch in chunks]; tot = sum(wts)
    t0, t1 = 0.15, max(0.6, dur - 0.45); out = []; acc = t0
    for ch, wt in zip(chunks, wts):
        out.append((acc, ch)); acc += (t1 - t0) * wt / tot
    return out

_capcache = {}
def caption_img(words, hi):
    key = (tuple(words), tuple(hi))
    if key in _capcache: return _capcache[key]
    up = [(w_.lower() if STYLE == "people" else w_.upper()).strip('"“”') for w_ in words]
    clean = [w_.strip('.,!?;:"“”').lower() for w_ in words]
    if not hi:
        best = max(range(len(clean)), key=lambda i: len(clean[i]))
        hi = [clean[best]] if len(clean[best]) >= 4 else []
    sz = {"people": 76, "blocky": 98, "toon": 112}.get(STYLE, 104)
    while True:
        ft = capfont(sz); sp = ft.getlength(" ")
        total = sum(ft.getlength(u) for u in up) + sp * (len(up) - 1)
        if total < W - 140 or sz < 60: break
        sz -= 6
    im = Image.new("RGBA", (int(total + 60), int(sz * 1.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 30
    for u, c in zip(up, clean):
        col = ((120, 230, 90) if STYLE == "blocky" else (255, 215, 50)) if c in hi else (255, 255, 255)
        d.text((x + 6, 18), u, font=ft, fill=(0, 0, 0, 150), stroke_width=12, stroke_fill=(0, 0, 0, 150))
        d.text((x, 12), u, font=ft, fill=col, stroke_width=11, stroke_fill=INK)
        x += ft.getlength(u) + sp
    _capcache[key] = im
    return im

def vignette():
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2)
    a = (np.clip(r - .55, 0, 1) * 330).clip(0, 150).astype(np.uint8)
    col = {"people": (40, 20, 10), "blocky": (10, 15, 30)}.get(STYLE, (20, 10, 35))
    if STYLE in ("people", "blocky", "toon"): a = (a * .6).astype(np.uint8)
    im = Image.new("RGBA", (W, H), col + (0,)); im.putalpha(Image.fromarray(a)); return im

WARM = Image.new("RGBA", (W, H), (255, 160, 70, 22))
def render_shot(shot, n, layers, out, seed, title, captions):
    sky, stage, fgl, vig = layers
    tmp = out[:-4] + ".part.mp4"
    p = subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - '
                         f'-c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p "{tmp}"', shell=True, stdin=subprocess.PIPE)
    rng = random.Random(seed); kind = shot["bg"]
    flies = [(rng.uniform(0, LW), rng.uniform(GY(kind) - 300, LH * .95), rng.uniform(0, 6)) for _ in range(22)]
    fx = shot.get("fx", []); camf = CAMS.get(shot.get("cam", "still"), CAMS["still"])
    tf = font(110) if title else None
    props = PROPS.get(kind, []); hi = [h_.lower() for h_ in shot.get("hi", [])]
    cast_all = list(shot.get("cast", []))
    cr = shot.get("crowd")
    if cr:
        rc = random.Random(seed + 99); m = int(cr.get("n", 6)); whos = cr.get("who", ["block3", "block4", "block5", "block6"])
        for q in range(m):
            cast_all.append(dict(who=whos[q % len(whos)], x=.08 + .84 * (q + .5) / m + rc.uniform(-.03, .03), z=rc.uniform(.48, .62),
                                 size=.62, face=cr.get("face", "happy"), act=cr.get("act", "bounce"), flip=rc.random() < .5))
    for f in range(n):
        t = f / FPS; k = ease(f / max(1, n - 1))
        pan, zoom = camf(k, t)
        zoom += .07 * (1 - ease(f / 9))
        if "shake" in fx and f < 18: pan += math.sin(f * 2.7) * .05 * (1 - f / 18)
        sbox, vpx = view_box(pan, zoom, 1.0)
        st = stage.copy(); d = ImageDraw.Draw(st, "RGBA")
        g = GY(kind)
        if kind not in OUTDOOR and kind not in PBG:
            floor_c = (0, 0, 0, 45)
            for i in range(-14, 15):
                d.line([(vpx + i * 210, LH), (vpx + i * 210 * .32, g)], fill=floor_c, width=5)
        items = [(pr["z"], 0, pr) for pr in props] + [(c.get("z", .15), 1, (i, c)) for i, c in enumerate(cast_all)]
        for z, typ, it in sorted(items, key=lambda a: -a[0]):
            if typ == 0: draw_prop(d, it, kind, vpx); continue
            i, c = it; who = c["who"]; s0 = seed + i * 17; s = depth_scale(z) * CHAR * c.get("size", 1.0)
            blink = ((f + i * 23) % 110) < 4
            arms = {"wave": "wave", "jump": "up", "point": "point", "cheer": "up"}.get(c.get("act"), "down")
            if c.get("act") == "dance": arms = ("up", "wave", "point", "wave")[(f // 8 + i) % 4]
            step = ((f // 5 + i) % 4) if c.get("act") in ("walk", "run", "dance") else 0
            if c.get("face") == "scared" and c.get("act") in ("shiver", "idle"): arms = "cover"
            if who == "bat": arms = "up" if (f // 4) % 2 else "down"
            spr = sprite(who, c.get("face", "happy"), blink, arms, bool(c.get("flip")), step if who in BLOCKS else 0)
            x, y, ang, sx_, sy_ = actor_xform(c, f, n, s0)
            if who == "bat": s *= .6
            tw, th = max(2, int(abs(spr.width * sx_ * s))), int(spr.height * sy_ * s)
            im = spr.resize((tw, th), Image.BILINEAR)
            if abs(ang) > .2: im = im.rotate(ang, resample=Image.BILINEAR, expand=True)
            by = base_y(kind, z); X = stage_x(x)
            lift = {"ghost": 110, "bat": 620}.get(who, 0) * s / CHAR
            if who not in ("bat",):
                sw_ = tw * .55 * (1 - min(.6, -y / 400)); d.ellipse([X - sw_ / 2, by - 16 * s, X + sw_ / 2, by + 16 * s], fill=(0, 0, 0, 70))
            py = int(by - lift + y * s - th - (im.height - th) / 2)
            st.alpha_composite(im, (int(X - im.width / 2), py))
        if kind == "snow":
            for (x0, y0, ph) in flies + [(a_ * 1.3 % LW, b_ * .7, c_) for a_, b_, c_ in flies]:
                xx = (x0 + math.sin(t + ph) * 30) % LW; yy = (y0 * .9 + t * 160 + ph * 300) % LH; rr = 5 + 3 * math.sin(ph)
                d.ellipse([xx - rr, yy - rr, xx + rr, yy + rr], fill=(255, 255, 255, 220))
        elif kind in ("forest", "pumpkins", "house", "park", "castle", "beach", "space") or "sparkle" in fx:
            for (x0, y0, ph) in flies:
                a = (math.sin(t * 3 + ph) + 1) / 2
                xx, yy = x0 + math.sin(t * .7 + ph) * 40, y0 + math.cos(t * .9 + ph) * 30; rr = 6 + 6 * a
                d.ellipse([xx - rr * 2, yy - rr * 2, xx + rr * 2, yy + rr * 2], fill=(255, 250, 150, int(60 * a)))
                d.ellipse([xx - rr * .6, yy - rr * .6, xx + rr * .6, yy + rr * .6], fill=(255, 255, 200, int(255 * a)))
        frame = sky.resize((W, H), Image.BILINEAR, box=view_box(pan, zoom, .3)[0])
        frame.alpha_composite(st.resize((W, H), Image.BILINEAR, box=sbox))
        frame.alpha_composite(fgl.resize((W, H), Image.BILINEAR, box=view_box(pan, zoom, 1.6, .2)[0]))
        frame.alpha_composite(vig)
        if STYLE == "people": frame.alpha_composite(WARM)
        fd = ImageDraw.Draw(frame, "RGBA")
        if "zzz" in fx:
            for j in range(3):
                ph = (t * .6 + j / 3) % 1
                fd.text((W * .55 + ph * 120, H * .55 - ph * 300), "Z", font=font(int(60 + 50 * ph)), fill=(255, 255, 255, int(255 * (1 - ph))), stroke_width=5, stroke_fill=INK)
        if "hearts" in fx or "sparkle" in fx:
            for j in range(12):
                ph = (t * .5 + j / 12) % 1
                xx = W * (.1 + .8 * ((j * 37) % 12) / 12); yy = H * .8 - ph * H * .5
                r = 16 * math.sin(ph * math.pi) + 2; al = int(255 * math.sin(ph * math.pi))
                col = (255, 120, 160, al) if "hearts" in fx else (255, 250, 160, al)
                fd.polygon([(xx, yy - r * 2), (xx + r * .6, yy - r * .6), (xx + r * 2, yy), (xx + r * .6, yy + r * .6), (xx, yy + r * 2), (xx - r * .6, yy + r * .6), (xx - r * 2, yy), (xx - r * .6, yy - r * .6)], fill=col)
        if title:
            a = min(1, f / 4) * (1 if f < n - 10 else max(0, (n - f) / 10))
            if a > 0:
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay); yy = 150
                for ln in title.split("\n"):
                    tw_ = ld.textlength(ln, font=tf)
                    ld.text(((W - tw_) / 2, yy), ln, font=tf, fill=(255, 200, 60), stroke_width=12, stroke_fill=INK); yy += 130
                lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
                frame.alpha_composite(lay)
        cur = None
        for ci, (cs, ws) in enumerate(captions):
            if t >= cs: cur = (ci, cs, ws)
        if cur:
            ci, cs, ws = cur; ci_im = caption_img(ws, hi)
            sc = .55 + .45 * back((t - cs) * FPS / 5)
            cw_, ch_ = max(2, int(ci_im.width * sc)), max(2, int(ci_im.height * sc))
            frame.alpha_composite(ci_im.resize((cw_, ch_), Image.BILINEAR), (int((W - cw_) / 2), int(H * {"people": .70, "blocky": .73, "toon": .64}.get(STYLE, .31) - ch_ / 2)))
        rgb = frame.convert("RGB")
        if f < 3 and seed: rgb = Image.blend(Image.new("RGB", (W, H), (20, 14, 30)), rgb, (f + 1) / 4)
        p.stdin.write(rgb.tobytes())
    p.stdin.close(); p.wait()
    if p.returncode: sys.exit("render failed")
    os.replace(tmp, out)

def prep_voice(src, path):
    sh(f'ffmpeg -y -loglevel error -i "{src}" -af "silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
       f'silenceremove=start_periods=1:start_threshold=-45dB,areverse,adelay=150|150,apad=pad_dur=0.4" -ar 44100 -ac 1 "{path}"')
    with wave.open(path) as w: return w.getnframes() / w.getframerate()

def wav_write(path, out, sr=44100):
    out = out / max(1e-6, np.abs(out).max()) * .9
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype(np.int16).tobytes())

def music(total, path, seed=0):
    sr = 44100; n = int(total * sr) + sr; out = np.zeros(n)
    beat = 60 / 108
    keys = [0, 2, -3, 5][seed % 4]
    bass = [45, 45, 52, 52, 48, 48, 50, 52]
    mel = [69, 72, 76, 72, 74, 71, 67, 71, 69, 72, 76, 79, 77, 76, 74, 71]
    def note(m, dur, amp, kind):
        f_ = 440 * 2 ** ((m + keys - 69) / 12); t = np.arange(int(dur * sr)) / sr
        if kind == "pluck": w_ = np.sign(np.sin(2 * np.pi * f_ * t)) * .3 + np.sin(2 * np.pi * f_ * t) * .7; env = np.exp(-t * 7)
        else: w_ = np.sin(2 * np.pi * f_ * t) + .3 * np.sin(2 * np.pi * f_ * 4 * t); env = np.exp(-t * 5)
        return w_ * env * amp
    t0 = 0; i = 0
    while t0 < total + 1:
        s = int(t0 * sr)
        b = note(bass[(i // 2) % 8], beat * .9, .35, "pluck"); out[s:s + len(b)] += b[:max(0, n - s)]
        if i % 2 == 0 or (i // 16) % 2:
            m = note(mel[i % 16], beat * 1.5, .22, "glock"); out[s:s + len(m)] += m[:max(0, n - s)]
        if i % 4 == 2:
            nz = np.random.default_rng(i).normal(0, 1, int(.06 * sr)) * np.exp(-np.arange(int(.06 * sr)) / sr * 60) * .15
            out[s:s + len(nz)] += nz[:max(0, n - s)]
        t0 += beat / 2; i += 1
    out = out[:int(total * sr)]; fade = int(2 * sr); out[-fade:] *= np.linspace(1, 0, fade)
    wav_write(path, out)

def sfx(starts, total, path):
    sr = 44100; out = np.zeros(int(total * sr) + sr)
    for j, st_ in enumerate(starts[1:]):
        L_ = int(.35 * sr); tt = np.arange(L_) / sr
        nz = np.random.default_rng(j).normal(0, 1, L_)
        nz = np.convolve(nz, np.ones(12) / 12, "same") * np.sin(np.pi * tt / .35) ** 2
        s = max(0, int((st_ - .12) * sr)); out[s:s + L_] += nz[:len(out) - s] * .5
    tt = np.arange(int(1.2 * sr)) / sr; s = int(max(0, total - 1.6) * sr)
    chime = sum(np.sin(2 * np.pi * f_ * tt) * np.exp(-tt * 3) for f_ in (1318, 1568, 2093)) * .25
    out[s:s + len(chime)] += chime[:len(out) - s]
    wav_write(path, out[:int(total * sr)])

def split_shots(path, total, texts):
    r = subprocess.run(f'ffmpeg -i "{path}" -af silencedetect=noise=-38dB:d=0.18 -f null -', shell=True, capture_output=True, text=True).stderr
    starts = [float(l.split("silence_start: ")[1].split()[0]) for l in r.splitlines() if "silence_start: " in l]
    ends = [float(l.split("silence_end: ")[1].split()[0]) for l in r.splitlines() if "silence_end: " in l]
    gaps = [(a + b) / 2 for a, b in zip(starts, ends)]
    wts = [len(t) + 12 for t in texts]; tot = sum(wts); acc = 0; cuts = []; prev = 0.0
    for wt in wts[:-1]:
        acc += wt; tgt = total * acc / tot
        cand = [g for g in gaps if g > prev + 1.0 and abs(g - tgt) < 2.5 and g < total - 1.0]
        c = min(cand, key=lambda g: abs(g - tgt)) if cand else max(tgt, prev + 1.0)
        cuts.append(c); prev = c
    b = [0.0] + cuts + [total]
    return [b[i + 1] - b[i] for i in range(len(texts))]

def render_one(args):
    i, s, dur, wd, title = args
    seed = sum(map(ord, s["bg"])) % 97 + 3
    sky, stg = sky_layer(s["bg"], seed), stage_layer(s["bg"], seed)
    if STYLE in ("people", "toon"):   # depth of field: soft, painterly background
        sky = sky.filter(ImageFilter.GaussianBlur(5)); stg = stg.filter(ImageFilter.GaussianBlur(2.2))
    layers = (sky, stg, fg_layer(s["bg"], seed), vignette())
    fp = f"{wd}/s{i:02d}.mp4"
    render_shot(s, int(round(dur * FPS)), layers, fp, i * 31, title, caption_chunks(s["text"], dur))
    return fp

def main():
    global STYLE
    story = json.load(open(sys.argv[1])); out = sys.argv[2]; adir = sys.argv[3]
    STYLE = story.get("style", "classic")
    wd = os.path.splitext(out)[0] + "_work"; os.makedirs(wd, exist_ok=True)
    durs, wavs = [], []
    single = sorted(glob.glob(f"{adir}/voice.*"))
    if single:
        pth = f"{wd}/voice_full.wav"
        sh(f'ffmpeg -y -loglevel error -i "{single[0]}" -af "silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
           f'silenceremove=start_periods=1:start_threshold=-45dB,areverse,adelay=150|150,apad=pad_dur=0.8" -ar 44100 -ac 1 "{pth}"')
        with wave.open(pth) as w_: total = w_.getnframes() / w_.getframerate()
        durs = split_shots(pth, total, [s["text"] for s in story["shots"]]); wavs = [pth]
    elif not glob.glob(f"{adir}/a00.*"):   # no narration: music + captions only, timed for reading
        for i, s in enumerate(story["shots"]):
            dur = float(s.get("dur", 1.4 + 0.36 * len(s["text"].split())))
            pth = f"{wd}/v{i:02d}.final.wav"; wav_write(pth, np.zeros(int(dur * 44100))); durs.append(dur); wavs.append(pth)
        total = sum(durs)
    else:
        for i, s in enumerate(story["shots"]):
            src = sorted(glob.glob(f"{adir}/a{i:02d}.*"))[0]
            pth = f"{wd}/v{i:02d}.final.wav"; durs.append(prep_voice(src, pth)); wavs.append(pth)
        total = sum(durs)
    print(f"narration {total:.1f}s shots " + " ".join(f"{d:.1f}" for d in durs), flush=True)
    from multiprocessing import Pool
    jobs = [(i, s, d, wd, story["title"] if i == 0 else "") for i, (s, d) in enumerate(zip(story["shots"], durs))]
    with Pool(min(8, os.cpu_count() or 2)) as pool: files = pool.map(render_one, jobs)
    open(f"{wd}/list.txt", "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in files))
    open(f"{wd}/alist.txt", "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in wavs))
    sh(f'ffmpeg -y -loglevel error -f concat -safe 0 -i "{wd}/list.txt" -c copy "{wd}/video.mp4"')
    sh(f'ffmpeg -y -loglevel error -f concat -safe 0 -i "{wd}/alist.txt" -c pcm_s16le "{wd}/voice.wav"')
    starts = list(np.cumsum([0] + durs[:-1]))
    music(total, f"{wd}/music.wav", len(story["title"])); sfx(starts, total, f"{wd}/sfx.wav")
    sh(f'ffmpeg -y -loglevel error -i "{wd}/voice.wav" -i "{wd}/music.wav" -i "{wd}/sfx.wav" -filter_complex '
       f'"[1]volume=0.15[m];[2]volume=0.12[s];[0][m][s]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5[o]" -map "[o]" -ar 44100 -c:a aac -b:a 192k "{wd}/mix.m4a"')
    sh(f'ffmpeg -y -loglevel error -i "{wd}/video.mp4" -i "{wd}/mix.m4a" -map 0:v -map 1:a -c copy -shortest -movflags +faststart "{out}"')
    print("done", out, flush=True)

if __name__ == "__main__":
    main()
