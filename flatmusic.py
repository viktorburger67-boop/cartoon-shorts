"""flatmusic.py - original background music, synthesised in code (no samples, nothing to copyright-claim).

make(duration, mood, seed) -> mono float32 numpy array at 44.1 kHz, peak ~0.9
moods: "playful" (bouncy major, 116 bpm), "mystery" (minor pizzicato, 98 bpm), "warm" (soft major, 92 bpm),
       "hype" (punchy minor-ish pop, 124 bpm)
"""
import math
import numpy as np

SR = 44100
NOTE = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def hz(n): return 440.0 * 2 ** ((n - 69) / 12)   # midi -> Hz


MOODS = {
    "playful": dict(bpm=116, prog=[(60, "maj"), (57, "min"), (53, "maj"), (55, "maj")], scale=[0, 2, 4, 7, 9], drums=1.0, lead="marimba"),
    "mystery": dict(bpm=98, prog=[(57, "min"), (53, "maj"), (48, "maj"), (52, "maj")], scale=[0, 3, 5, 7, 10], drums=0.55, lead="pizz"),
    "warm":    dict(bpm=92, prog=[(60, "maj"), (55, "maj"), (57, "min"), (53, "maj")], scale=[0, 2, 4, 7, 9], drums=0.45, lead="bell"),
    "hype":    dict(bpm=124, prog=[(57, "min"), (53, "maj"), (60, "maj"), (55, "maj")], scale=[0, 3, 5, 7, 10], drums=1.2, lead="pluck"),
}


def _env(n, a=0.004, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(t / a, 1.0) * np.exp(-t / d)


def _tone(f, dur, kind):
    n = int(dur * SR); t = np.arange(n) / SR
    if kind == "marimba":
        y = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t / 0.04)
        return y * _env(n, 0.002, 0.28)
    if kind == "pizz":
        y = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) + 0.25 * np.sin(2 * np.pi * 3 * f * t)
        return y * _env(n, 0.002, 0.16)
    if kind == "bell":
        y = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t / 0.3)
        return y * _env(n, 0.003, 0.7)
    if kind == "pluck":
        y = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 6))
        return y * _env(n, 0.002, 0.18) * 0.8
    if kind == "keys":
        y = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3 * f * t)
        return y * _env(n, 0.01, 0.55)
    if kind == "bass":
        y = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t)
        return y * _env(n, 0.004, 0.22)
    return np.zeros(n)


def _kick(rng):
    n = int(0.35 * SR); t = np.arange(n) / SR
    ph = 2 * np.pi * (48 * t + 130 * 0.035 * (1 - np.exp(-t / 0.035)))
    return np.sin(ph) * np.exp(-t / 0.13)


def _snare(rng):
    n = int(0.25 * SR); t = np.arange(n) / SR
    nz = rng.normal(0, 1, n); nz = np.diff(nz, prepend=0)
    return (0.55 * nz * np.exp(-t / 0.07) + 0.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05)) * 0.7


def _hat(rng):
    n = int(0.08 * SR); t = np.arange(n) / SR
    nz = np.diff(np.diff(rng.normal(0, 1, n + 2)))
    return nz[:n] * np.exp(-t / 0.018) * 0.22


def _clap(rng):
    n = int(0.2 * SR); t = np.arange(n) / SR
    nz = np.diff(rng.normal(0, 1, n), prepend=0)
    env = np.exp(-t / 0.06) * (1 + 0.6 * np.exp(-((t - 0.012) / 0.004) ** 2))
    return nz * env * 0.45


def _add(buf, x, at):
    i = int(at * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(x)); buf[i:j] += x[:j - i]


def make(duration, mood="playful", seed=1):
    cfg = MOODS.get(mood, MOODS["playful"])
    rng = np.random.default_rng(seed)
    beat = 60.0 / cfg["bpm"]; bar = 4 * beat
    total = int((duration + 1.0) * SR)
    mus = np.zeros(total, np.float32); drm = np.zeros(total, np.float32)
    nbars = int(duration / bar) + 2
    # a 2-bar melodic motif (8 eighth-note slots per bar), reused with variation
    slots = 16
    rhythm = [1 if rng.random() < 0.55 else 0 for _ in range(slots)]; rhythm[0] = 1; rhythm[8] = 1
    degrees = [int(rng.integers(0, 5)) for _ in range(slots)]
    for b in range(nbars):
        root, q = cfg["prog"][b % len(cfg["prog"])]
        t0 = b * bar
        third = 3 if q == "min" else 4
        chord = [root, root + third, root + 7]
        # bass: root on 1, fifth on the "and" of 2, root on 3, octave on 4-and
        for k, (pos, iv) in enumerate(((0, 0), (1.5, 7), (2, 0), (3.5, 12))):
            _add(mus, 0.34 * _tone(hz(root - 24 + iv), 0.45, "bass"), t0 + pos * beat)
        # off-beat chord stabs
        for pos in (0.5, 1.5, 2.5, 3.5):
            st = sum(_tone(hz(n), 0.4, "keys") for n in chord) * 0.07
            _add(mus, st, t0 + pos * beat)
        # lead motif (bars 1-2 motif, bars 3-4 same rhythm moved to the new chord, every 8 bars a rest bar)
        if b % 8 != 7:
            half = (b % 2) * 8
            for k in range(8):
                if not rhythm[half + k]: continue
                deg = cfg["scale"][(degrees[half + k] + (b // 2) % 2) % len(cfg["scale"])]
                n_ = root + 12 + deg if deg < 7 else root + deg
                _add(mus, 0.16 * _tone(hz(n_ + 12), 0.5, cfg["lead"]), t0 + k * beat / 2)
        # drums
        dv = cfg["drums"]
        for k in range(8):
            _add(drm, dv * 0.9 * _hat(rng), t0 + k * beat / 2)
        for pos in ((0, 2) if mood != "hype" else (0, 1.5, 2, 3.5 if b % 2 else 2.75)):
            _add(drm, dv * 0.55 * _kick(rng), t0 + pos * beat)
        for pos in (1, 3):
            _add(drm, dv * 0.32 * (_clap(rng) if mood in ("playful", "hype") else _snare(rng)), t0 + pos * beat)
    y = mus + drm
    y = y[:int(duration * SR)]
    # gentle fade in/out
    fi = int(0.15 * SR); fo = int(1.2 * SR)
    y[:fi] *= np.linspace(0, 1, fi)
    if len(y) > fo: y[-fo:] *= np.linspace(1, 0, fo)
    y = np.tanh(y * 1.4) / 1.4
    peak = np.max(np.abs(y)) or 1.0
    return (y / peak * 0.9).astype(np.float32)


def duck(music, voice, sr=SR, depth=0.55, level=0.16):
    """lower the music under the voice (simple sidechain) and set its level relative to full scale"""
    n = min(len(music), len(voice))
    hop = int(sr * 0.02)
    v = np.abs(voice[:n])
    env = np.array([v[i:i + hop].mean() for i in range(0, n, hop)])
    act = np.clip(env / (env.max() * 0.15 + 1e-9), 0, 1)
    # smooth: fast attack, slow release
    sm = np.zeros_like(act); a = 0.0
    for i, x in enumerate(act):
        a = x if x > a else a * 0.92 + x * 0.08
        sm[i] = a
    g = np.repeat(1 - depth * sm, hop)[:n]
    if len(g) < n: g = np.pad(g, (0, n - len(g)), constant_values=g[-1] if len(g) else 1)
    out = np.zeros(len(music), np.float32)
    out[:n] = music[:n] * g * level
    out[n:] = music[n:] * level
    return out
