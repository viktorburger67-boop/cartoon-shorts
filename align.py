#!/usr/bin/env python3
"""align.py - estimate word timestamps from the narration audio when ElevenLabs returns none.

usage: python3 align.py story.json voice.mp3 words.json
Finds the pauses in the audio, matches them to the punctuation in the story text (in order), and spreads
the words of each phrase over its speech by their length. Accurate to roughly a syllable - good enough for
1-2 word captions and shot cuts.
"""
import json, re, subprocess, sys, wave
import numpy as np


def load(path):
    tmp = path + ".align.wav"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", path, "-ac", "1", "-ar", "16000", tmp], check=True)
    with wave.open(tmp) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x, 16000


def main():
    story, voice, out = sys.argv[1:4]
    words = " ".join(s["text"] for s in json.load(open(story))["shots"]).split()
    x, sr = load(voice)
    hop = int(sr * 0.01)
    rms = np.array([np.sqrt(np.mean(x[i:i + hop] ** 2)) for i in range(0, len(x) - hop, hop)])
    db = 20 * np.log10(rms + 1e-9)
    thr = max(-45, np.percentile(db, 90) - 30)
    sil = db < thr
    # silence runs (>= 60 ms) as candidate pauses
    runs, i = [], 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]: j += 1
            if j - i >= 6: runs.append((i * 0.01, j * 0.01))
            i = j
        else: i += 1
    speech_start = next((b for a, b in runs if a == 0), 0.0)
    speech_end = len(db) * 0.01
    if runs and runs[-1][1] >= speech_end - 0.02: speech_end = runs[-1][0]
    inner = [(a, b) for a, b in runs if a > speech_start and b < speech_end]
    # phrases split at punctuation
    def wl(w): return len(re.sub(r"[^A-Za-z0-9]", "", w)) + 1.5
    phrases, cur = [], []
    for k, w in enumerate(words):
        cur.append(k)
        if re.search(r'[.,!?;:]["”]?$', w): phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    weights = [sum(wl(words[k]) for k in p) for p in phrases]
    n, m = len(phrases), len(inner)
    total_sil = sum(b_ - a_ for a_, b_ in inner)
    rate = (speech_end - speech_start - total_sil * 0.6) / sum(weights)

    def seg_cost(k, t0, t1):
        # phrase k spoken between t0 and t1 (inner unassigned pauses count as half speech)
        sil_in = sum(min(b_, t1) - max(a_, t0) for a_, b_ in inner if a_ < t1 and b_ > t0)
        d = max(0.05, (t1 - t0) - 0.5 * sil_in)
        return (np.log(d / (weights[k] * rate))) ** 2 + 0.8 * sil_in

    # DP: boundary k (after phrase k) -> pause index j (strictly increasing)
    INF = 1e18
    starts = [speech_start] + [b_ for a_, b_ in inner]
    ends = [a_ for a_, b_ in inner]
    cost = np.full((n, m + 1), INF); back = np.zeros((n, m + 1), int)
    for j in range(m):
        cost[0][j] = seg_cost(0, speech_start, ends[j])
    for k in range(1, n - 1):
        for j in range(k, m):
            best, arg = INF, -1
            for i in range(k - 1, j):
                if cost[k - 1][i] >= INF: continue
                c = cost[k - 1][i] + seg_cost(k, inner[i][1], ends[j])
                if c < best: best, arg = c, i
            cost[k][j], back[k][j] = best, arg
    best, arg = INF, -1
    for i in range(n - 2, m):
        if cost[n - 2][i] >= INF: continue
        c = cost[n - 2][i] + seg_cost(n - 1, inner[i][1], speech_end)
        if c < best: best, arg = c, i
    sel = [arg]
    for k in range(n - 2, 0, -1): sel.append(back[k][sel[-1]])
    sel = sel[::-1]
    res = []
    for k, p in enumerate(phrases):
        st = speech_start if k == 0 else inner[sel[k - 1]][1]
        en = speech_end if k == n - 1 else inner[sel[k]][0]
        # speech intervals inside the phrase (split at inner pauses)
        cuts = [(a_, b_) for a_, b_ in inner if a_ > st and b_ < en]
        ivs, t = [], st
        for a_, b_ in cuts: ivs.append((t, a_)); t = b_
        ivs.append((t, en))
        tot = sum(y - x_ for x_, y in ivs)
        ws = [wl(words[q]) for q in p]; tw = sum(ws)

        def at(f):   # position f in [0, tot] of speech -> time
            for x_, y in ivs:
                if f <= y - x_: return x_ + f
                f -= y - x_
            return en
        acc = 0.0
        for q, w_ in zip(p, ws):
            s0 = at(tot * acc / tw); acc += w_; s1 = at(tot * acc / tw)
            res.append({"text": words[q], "start": round(s0, 3), "end": round(s1, 3)})
    json.dump(res, open(out, "w"))
    print(f"aligned {len(res)} words, {len(phrases)} phrases, {len(inner)} pauses, speech {speech_start:.2f}-{speech_end:.2f}s")


if __name__ == "__main__":
    main()
