#!/usr/bin/env python3
"""The score for the campus flight: 170.0 s, 96 bpm, 68 bars of 2.5 s, D major. All of it is synthesised here.

    python3 video/music.py [out.wav]      (default: video/work/music.wav)

Order of the file: score (chords, melodies, patterns) -> instruments -> arrangement -> rooms and master.
Every part plays into its own bus, so that levels can move by section (LEVELS).
Bars: 1 campus from above, 5 road, 14 through the gate (32.5 s), 18 summer, 20 autumn, 22 snow, 26 spring,
28 skates, 33 bicycle, 38 skateboard, 43 everything, 45 inside the houses (ten rooms of two bars, no beat), 65 dusk, 67 last chord.
"""
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, lfilter, resample_poly, sosfilt

SR, BPM, BARS, DUR = 48000, 96, 68, 170.0
BEAT, BAR = 60 / BPM, 240 / BPM
N, TAIL = int(SR * DUR), int(SR * 4)
rng = np.random.default_rng(1911)

# ------------------------------------------------------------------ score
# name: (bass, pad voices from low to high). Voicings lie close together, so the inner parts move by step.
CHORDS = {
    "D":     (38, [57, 62, 64, 66]),
    "D/F#":  (42, [57, 62, 64, 66]),
    "G":     (43, [55, 59, 62, 66]),
    "G/D":   (38, [55, 59, 62, 66]),
    "Bm7":   (35, [54, 57, 62, 66]),
    "Asus":  (33, [57, 59, 62, 64]),
    "A":     (33, [57, 59, 61, 64]),
    "A7sus": (33, [55, 57, 62, 64]),
    "Em7":   (40, [55, 59, 62, 64]),
    "C":     (36, [55, 60, 62, 64]),
}
# One entry per bar; two chords share a bar half and half.
HARMONY = """D | G/D | D | G/D A7sus |
D | Bm7 | G | Asus A | D/F# | G | Em7 | Bm7 | C A7sus |
D | G | Bm7 | Em7 A7sus |
G | D/F# | Bm7 | G |
Em7 | Bm7 | C | A7sus | D/F# | G A7sus |
D | G | Bm7 | Asus A | Em7 A7sus |
G | D/F# | Em7 | A7sus | D |
Bm7 | G | D/F# | Em7 | C A7sus |
G D/F# | Em7 A7sus |
D | G/D | Bm7 | G | D/F# | G | Em7 | Asus A |
Bm7 | G | D/F# | Em7 | G | D/F# | C | A7sus |
Bm7 | G | Em7 | A7sus |
D | G/D | D | D""".replace("\n", " ").split("|")
HARMONY = [h.split() for h in HARMONY]
assert len(HARMONY) == BARS

# Melodies: part -> {bar: "note:beats ..."} ; r is a rest.
OPEN = {1: "A4:1 D5:1 E5:1.5 F#5:.5", 2: "D5:3 A4:1", 3: "A4:1 D5:1 E5:1.5 F#5:.5", 4: "A5:3 r:1",
        7: "r:2 B4:1 A4:1", 8: "E5:3 r:1", 9: "A4:1 D5:1 E5:2", 10: "F#5:1 D5:3", 11: "E5:1 G5:1 E5:2", 12: "F#5:3 r:1", 13: "E5:1 G5:1 A5:2",
        65: "A4:1 D5:1 E5:1.5 F#5:.5", 66: "D5:2 B4:1 A4:1", 67: "D5:8"}
SONG = {14: "A4:1 D5:1 E5:1.5 F#5:.5", 15: "D5:2 B4:1 A4:1", 16: "B4:1 D5:1 F#5:1.5 E5:.5",
        17: "E5:2 G5:.5 E5:.5 A5:1", 18: "B5:1.5 A5:.5 F#5:1 A5:1", 19: "F#5:1.5 E5:.5 D5:2",
        26: "F#5:1 A5:1 B5:1.5 A5:.5", 27: "D6:1.5 B5:.5 A5:1 E5:1"}
RIDE = {28: "A4:1 D5:1 E5:.75 F#5:1.25", 29: "D5:1.5 B4:.5 D5:.5 B4:.5 A4:1", 30: "B4:1 D5:1 F#5:.75 E5:1.25",
        31: "E5:1.5 A5:.5 E5:1.5 r:.5", 32: "E5:.5 G5:.5 F#5:.5 E5:.5 D5:.5 E5:.5 F#5:.5 A5:.5",
        33: "B5:1.5 A5:.5 F#5:1 A5:1", 34: "F#5:1.5 E5:.5 D5:1.5 r:.5", 35: "E5:1 G5:.5 F#5:.5 E5:1 B4:1",
        36: "D5:1.5 E5:.5 A4:1.5 r:.5", 37: "D5:1 F#5:.5 E5:.5 D5:1 A5:1",
        38: "F#5:.75 F#5:.75 D5:.5 E5:.75 D5:.75 B4:.5", 39: "D5:.75 D5:.75 B4:.5 A4:1 B4:.5 D5:.5",
        40: "F#5:.75 F#5:.75 E5:.5 F#5:.75 A5:.75 F#5:.5", 41: "E5:1.5 D5:.5 B4:1 D5:1",
        42: "E5:.75 G5:.75 E5:.5 D5:.5 E5:.5 F#5:.5 A5:.5",
        43: "B5:1.5 A5:.5 F#5:1.5 E5:.5", 44: "E5:.5 G5:.5 F#5:.5 E5:.5 D5:1 E5:1"}
CELLO = {14: "F#3:2 A3:2", 15: "B3:3 A3:1", 16: "D4:2 B3:2", 17: "B3:2 D4:2", 18: "D4:3 B3:1", 19: "A3:3 r:1",
         20: "F#3:1 B3:1 D4:1.5 E4:.5", 21: "D4:1 B3:1 A3:1 G3:1", 22: "E3:3 r:1",
         33: "B3:2 D4:2", 34: "A3:2 F#3:2", 35: "G3:2 B3:2", 36: "A3:4", 37: "F#3:2 A3:2",
         41: "G3:2 B3:2", 42: "C4:2 D4:2", 43: "D4:2 A3:2", 44: "B3:2 D4:1 r:1"}
SNOW = {22: "B5:1.5 F#6:1.5 E6:1", 23: "D6:2 A5:1 B5:1", 24: "G6:1.5 D6:1 E6:1.5", 25: "A5:1 D6:1 E6:2"}
# Inside the houses: the theme taken slowly, by the piano, then by the flute over a cello, then both with strings.
ROOMS = {45: "F#5:2 A5:1 E5:1", 46: "D5:3 B4:1", 47: "D5:1 F#5:1 E5:1.5 D5:.5", 48: "B4:3 r:1", 49: "A4:1 D5:1 F#5:2", 50: "E5:1 D5:1 B4:2", 51: "B4:1 D5:1 G5:1.5 E5:.5", 52: "E5:3 r:1",
         53: "F#5:2 A5:1 B5:1", 54: "A5:1 F#5:1 D5:2", 55: "F#5:1.5 E5:.5 D5:2", 56: "E5:1 G5:1 B4:2", 57: "D5:1 F#5:1 B5:2", 58: "A5:3 F#5:1", 59: "E5:1 G5:1 D5:2", 60: "E5:3 r:1",
         61: "B5:2 A5:1 F#5:1", 62: "D5:1 F#5:1 B5:2", 63: "B5:1 A5:1 G5:1 E5:1", 64: "D5:1 E5:2 r:1"}
UNDER = {53: "D4:2 B3:2", 54: "B3:2 G3:2", 55: "A3:4", 56: "G3:2 B3:2", 57: "B3:2 D4:2", 58: "A3:2 F#3:2", 59: "G3:2 C4:2", 60: "D4:2 B3:1 r:1", 61: "D4:2 B3:2", 62: "B3:4", 63: "G3:2 B3:2", 64: "D4:3 r:1"}
LAMPS = {65: "r:.5 A5:1 D6:1 E6:1.5", 66: "r:.5 F#6:1.5 D6:2", 67: "r:.5 A5:.5 D6:.5 E6:.5 A6:2"}

NAMES = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
def midi(s): return NAMES[s[:-1]] + 12 * (int(s[-1]) + 1)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def bar_t(bar, beat=0.0): return (bar - 1) * BAR + beat * BEAT

def tune(part, bars=None):
    """-> [(time, seconds, midi, bar, beat)]"""
    out = []
    for bar, text in part.items():
        if bars and bar not in bars: continue
        beat = 0.0
        for tok in text.split():
            name, d = tok.split(":"); d = float(d)
            if name != "r": out.append((bar_t(bar, beat), d * BEAT, midi(name), bar, beat))
            beat += d
        assert beat == 4 or bar == 67, (bar, beat)
    return out

def chord_at(bar, beat=0.0):
    h = HARMONY[bar - 1]
    return h[0] if len(h) == 1 or beat < 2 else h[1]

# The plucks keep clear of the pad: no G beside its F sharp, no D before a C sharp.
ARP = {"G": (2, 6, 9, 11), "G/D": (2, 6, 9, 11), "Asus": (4, 9, 11), "A": (1, 4, 9, 11)}
def tones(chord, lo, hi):
    pcs = ARP.get(chord) or {n % 12 for n in CHORDS[chord][1]}
    return [n for n in range(lo, hi + 1) if n % 12 in pcs]

# ------------------------------------------------------------------ buses
# send = (room, hall); LEVELS are (bar, dB) points, straight lines between them.
SENDS = {"piano": (.25, .30), "pad": (.05, .35), "pluck": (.30, .22), "cello": (.20, .34), "violin": (.15, .42), "flute": (.22, .34),
         "bell": (.15, .60), "marimba": (.32, .20), "bass": (.05, .02), "kick": (.08, .02), "perc": (.28, .10), "cymbal": (.10, .35), "air": (0, .2)}
DRIVE = {"pluck": 2.2, "marimba": 1.5, "piano": 1.2}      # soft saturation: rounds the tips of sharp attacks
ARC = [(1, -1.2), (4.9, -1.2), (5.2, .5), (7, .5), (9, -1), (13, -1), (13.9, -.6), (14, .4), (16.5, .2), (18, -.1), (19.9, -.1), (20, 0), (21.9, -1.2),
       (22.1, -3), (25, -3), (26, -1.8), (27.9, -.8), (28, 0), (33, .2), (38, -.3), (42.9, -.5), (43, 1.2), (44.95, 1.2), (45.05, .6), (52.7, .4), (53.2, -1.6), (60.9, -1.4), (63.9, -1), (65, -1)]   # the whole band, dB
LEVELS = {
    "piano":  [(1, 0), (4, 0), (7, -1), (13.5, 1), (14, -3), (20, -2), (28, -5), (44.9, -4), (45, 0), (52.8, 0), (53.1, -3), (64.9, -2), (65, 0)],
    "pad":    [(1, -3), (4, 0), (5, -3), (11, -2), (13, 0), (13.9, 4), (14, 1), (17, 1.5), (18, 3), (20, 0), (21.5, -1), (22.2, -7), (25, -5), (25.9, -1),
               (26, 0), (28, -2), (33, -1), (38, -2.5), (42, 0), (43, 3), (44.8, 2), (45, -3), (53, -1.5), (61, 0), (64.8, 0), (65, -2), (67, 0)],
    "pluck":  [(5, -2), (7, 0), (13, 1), (14, -1), (18, 0), (20, -5), (26, -3), (27.9, 1), (28, 0), (43, 1), (44.9, 1), (45, -6), (53, -5), (61, -4)],
    "marimba": [(28, 0), (33, -2), (38, 0), (43, 0)],
    "flute":  [(14, -.8), (18, .2), (26, -.8), (33, -1.2), (38, -4.5), (42.5, -3), (43, 0), (52, -1.5)],
    "cello":  [(14, -4), (17, -3), (19.9, -3), (20, 2), (21.5, 1), (22.7, -4), (33, -4), (43, -2), (52, -1)],
    "bass":   [(14, 0), (18, 1), (20, -3), (28, 0), (43, 1.2)],
}
BUS = {}
SCORE = []                                       # (time, seconds, midi, bus), read by checks from outside

def put(bus, sig, t, gain=1.0, pan=0.0):
    """Mono or stereo signal into a bus; mono is panned at equal power."""
    if bus not in BUS: BUS[bus] = np.zeros((N + TAIL, 2), np.float32)
    i = max(0, int(round(t * SR)))
    if sig.ndim == 1:
        a = (pan + 1) * np.pi / 4
        sig = sig[:, None] * np.array([np.cos(a), np.sin(a)]) * 1.4142
    sig = sig[:N + TAIL - i]
    BUS[bus][i:i + len(sig)] += (sig * gain).astype(np.float32)

def note(bus, m, t, d): SCORE.append((t, d, m, bus))
def human(t, ms=6): return max(0.0, t + float(np.clip(rng.normal(0, ms), -2 * ms, 2 * ms)) / 1000)
def touch(v, spread=.06): return float(np.clip(v * (1 + rng.normal(0, spread)), .05, 1))
def automation(bus):
    pts = LEVELS.get(bus)
    if not pts: return 1.0
    x = np.arange(N + TAIL, dtype=np.float32) / SR
    db = np.interp(x, [bar_t(p[0]) for p in pts], [p[1] for p in pts])
    return uniform_filter1d(10 ** (db / 20), int(.03 * SR))[:, None]

# ------------------------------------------------------------------ helpers for sound
def ramp(n, sec): return np.minimum(1, np.arange(n) / max(1, sec * SR))
def ease(n, a, r):
    """Raised-cosine fade in and out, so that no note starts or stops with a step."""
    e = .5 - .5 * np.cos(np.pi * ramp(n, a)); k = min(n, max(2, int(r * SR)))
    e[-k:] *= .5 + .5 * np.cos(np.pi * np.arange(1, k + 1) / k)
    return e
def filt(x, lo=None, hi=None, order=2):
    if lo and hi: sos = butter(order, [lo, hi], "bandpass", fs=SR, output="sos")
    elif lo: sos = butter(order, lo, "highpass", fs=SR, output="sos")
    else: sos = butter(order, hi, "lowpass", fs=SR, output="sos")
    return sosfilt(sos, x, axis=0)
def level(x, sec=.35):
    """Same energy for each note of an instrument, measured where the ear judges it: at the start."""
    k = x[:int(sec * SR)]
    return x * (.1 / (np.sqrt(np.mean(k ** 2)) + 1e-9))
def wander(n, rate):
    """Slow random curve, about -1..1."""
    k = max(4, int(n / SR * rate) + 4)
    return np.interp(np.linspace(0, k - 1, n), np.arange(k), np.clip(rng.normal(0, .5, k), -1, 1))

# ------------------------------------------------------------------ instruments
@lru_cache(None)
def piano(m, vel10, sec):
    """Felt piano: stiff-string partials, two strings a hair apart, brighter when played harder, a soft knock."""
    v, n = vel10 / 10, int(sec * SR)
    t, f0 = np.arange(n) / SR, hz(m)
    B = 1.6e-4 * 2 ** ((m - 48) / 9)
    bright = (650 + 1900 * v ** 1.4) * 2 ** ((m - 60) / 30)
    base = .42 * 2 ** ((m - 60) / 17)
    out = np.zeros((n, 2))
    for k in range(1, 30):
        f = k * f0 * np.sqrt(1 + B * k * k)
        if f > 7500: break
        a = np.exp(-(f - f0) / bright) * (.25 + abs(np.sin(np.pi * k / 7.6))) / k ** .55
        if a < 6e-4: continue
        env = .72 * np.exp(-t * base * (2.6 + .55 * k)) + .28 * np.exp(-t * base * (.75 + .16 * k))
        p, det = rng.uniform(0, 2 * np.pi), 1 + .00022 * rng.uniform(.6, 1.2)
        s1, s2 = np.sin(2 * np.pi * f * t + p), np.sin(2 * np.pi * f * det * t + p + .4)
        out[:, 0] += a * env * (.62 * s1 + .38 * s2); out[:, 1] += a * env * (.38 * s1 + .62 * s2)
    out = level(out)
    knock = filt(rng.normal(size=int(.09 * SR)), 90, 420) * np.exp(-np.arange(int(.09 * SR)) / SR * 60)
    k = min(n, len(knock)); out[:k] += (knock[:k] * .05 * (.4 + v))[:, None]
    return out * ease(n, .0045 - .002 * v, .28)[:, None]

def play_piano(m, t, d, v, ring=.5):
    t = human(t); v = touch(v); note("piano", m, t, d)
    x = piano(m, round(v * 10), round(min(7.0, d + ring) * 4) / 4)
    p = np.clip((m - 66) / 60, -.35, .35)
    put("piano", x * np.array([1 - p, 1 + p]), t, 1.0 * v ** 1.2)

BODY = [(104, 14, .5), (198, 18, .6), (392, 30, .35), (720, 60, .2)]
@lru_cache(None)
def pluck(m, vel4, sec, soft=0, take=0):
    """Karplus-Strong string: noise burst, picked near the bridge, loop filter tuned to the cent, small wooden body."""
    v, n, f = vel4 / 4, int(sec * SR), hz(m)
    b = (.10 + .09 * soft) * np.clip(1.15 - (m - 60) / 70, .5, 1.3)   # loop low-pass [b, 1-2b, b], delay 1 sample
    period = SR / f - 1; d = int(period); fr = period - d
    if fr < .12: d -= 1; fr += 1
    al = (1 - fr) / (1 + fr)                                         # first-order all-pass: exact delay, no extra loss
    t60 = (2.6 - .5 * soft) * 2 ** (-(m - 62) / 26)
    g = 10 ** (-3 / (f * t60))
    burst = np.tile(rng.uniform(-1, 1, d + 2), 3)
    burst = filt(burst, hi=1500 + 4200 * v * (1 - .5 * soft))[d + 2:2 * d + 4]
    burst = burst - burst.mean(); burst = burst - .8 * np.roll(burst, max(1, int(d * .17)))
    x = np.zeros(n); x[:len(burst)] = burst * ease(len(burst), .0014, .0008)
    # y = x + g * z^-d * lowpass * allpass * y, written out as one recursive filter
    loop = np.convolve([b, 1 - 2 * b, b], [al, 1.0]) * g
    den = np.zeros(d + 5); den[0], den[1] = 1.0, al
    den[d:d + 4] -= loop
    y = lfilter([1.0, al], den, x)
    tt = np.arange(int(.12 * SR)) / SR
    box = sum(a * np.sin(2 * np.pi * q * tt) * np.exp(-tt * w) for q, w, a in BODY)
    y = y + .02 * fftconvolve(y, box)[:n]
    return level(filt(y, 70), .25) * ease(n, .0006, .12)

def play_pluck(m, t, v, pan=0.0, sec=1.4, soft=0, bus="pluck", gain=1.0, ms=5):
    t = human(t, ms); v = touch(v, .09); note(bus, m, t, min(sec, .6))
    put(bus, pluck(m, max(1, round(v * 4)), sec, soft, int(rng.integers(2))), t, gain * v, pan)

@lru_cache(None)
def celesta(m, sec, warm=0):
    n = int(sec * SR); t, f = np.arange(n) / SR, hz(m)
    k = 2 ** ((m - 84) / 24)
    modes = ((1, 1, 1.5), (1.0018, .5, 1.9), (2.003, .10, 3.2), (3.01, .05, 5), (4.08, .16 - .08 * warm, 9), (6.7, .05 - .03 * warm, 17))
    x = sum(a * np.sin(2 * np.pi * f * r * t + r) * np.exp(-t * q * k) for r, a, q in modes if f * r < 9500)
    return x * .11 * ease(n, .002, .3)

def play_bell(m, t, v, pan=0.0, sec=3.2, warm=0, bus="bell"):
    t = human(t, 5); v = touch(v); note(bus, m, t, min(sec, 1.2)); put(bus, celesta(m, sec, warm), t, v, pan)

@lru_cache(None)
def marimba(m):
    n = int(.9 * SR); t, f = np.arange(n) / SR, hz(m); k = 2 ** ((m - 72) / 20)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 6.2 * k) + .22 * np.sin(2 * np.pi * f * 3.93 * t + 1) * np.exp(-t * 21 * k) \
        + .05 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 50) * (f * 9.2 < 9000)
    mallet = filt(rng.normal(size=n), 300, 1600) * np.exp(-t * 160) * .22
    return level(x + mallet, .25) * ease(n, .0018, .15)

@lru_cache(None)
def bass(m, sec):
    """Round electric bass: fundamental, a warm second and third partial, a finger at the front."""
    n = int(sec * SR); t, f = np.arange(n) / SR, hz(m)
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * .9)
    for k, a, q in ((2, .55, 2.0), (3, .26, 3.4), (4, .10, 5), (5, .05, 7)): x += a * np.sin(2 * np.pi * k * f * t + .3 * k) * np.exp(-t * q)
    x += filt(rng.normal(size=n), 150, 900) * np.exp(-t * 90) * .15
    return level(np.tanh(.9 * x)) * ease(n, .006, min(.09, sec / 3))

def play_bass(m, t, beats, v):
    t = human(t, 4); d = round(beats * BEAT * .94, 3); note("bass", m, t, d); put("bass", bass(m, d), t, 1.35 * touch(v, .04))

# Pad: wavetables of a mellow saw, dark and open, mixed by a slow curve; six voices per note, spread left to right.
TW = 4096
def table(cut):
    ph = 2 * np.pi * np.arange(TW + 1) / TW
    return sum(np.sin(k * ph + .7 * k * k) / k * np.exp(-(k - 1) / cut) for k in range(1, 26))
DARK, OPENED = table(1.5), table(5.5)
def pad_note(m, t, d, gain=1.0, attack=.8, release=1.3, voices=6, shine=0.0):
    n = int((d + release) * SR); f = hz(m); note("pad", m, t, d)
    mv = np.clip(.38 + shine + .22 * np.sin(2 * np.pi * np.arange(n) / SR / rng.uniform(7, 11) + rng.uniform(0, 6)) - (m - 60) * .012, .02, 1)
    out = np.zeros((n, 2))
    for i in range(voices):
        cents = (i - (voices - 1) / 2) * 3.4 + rng.normal(0, .6) + 2.2 * wander(n, 1.3)
        ph = (rng.uniform() + np.cumsum(f * 2 ** (cents / 1200)) / SR) % 1.0 * TW
        j = np.minimum(ph.astype(np.int32), TW - 1); fr = ph - j
        s = (DARK[j] * (1 - fr) + DARK[j + 1] * fr) * (1 - mv) + (OPENED[j] * (1 - fr) + OPENED[j + 1] * fr) * mv
        a = (((i * 2.0) % (voices - .5)) / (voices - 1) * 1.5 - .75 + 1) * np.pi / 4
        out[:, 0] += s * np.cos(a); out[:, 1] += s * np.sin(a)
    put("pad", out * ease(n, min(attack, d * .7), release)[:, None] * .034 * 2 ** (-(m - 60) / 40), t, gain)

BOX = {  # resonances of the bodies: frequency, gain
    "cello": ([0, 60, 110, 180, 260, 400, 600, 900, 1500, 2300, 3300, 5000, 9000], [.3, .6, 1, 1.15, .9, 1.05, .8, .5, .42, .34, .14, .04, 0]),
    "violin": ([0, 200, 290, 420, 560, 800, 1150, 1800, 2600, 3400, 5000, 9000], [.2, .6, 1.1, .9, 1.1, .7, .75, .4, .38, .2, .06, 0])}
def line(notes, kind, gain=1.0, pan=0.0, desks=1):
    """One player's phrase: pitch glides from note to note, vibrato arrives late, the bow or breath never quite stops."""
    phrases, cur = [], []
    for x in notes:
        if cur and x[0] - (cur[-1][0] + cur[-1][1]) > .02: phrases.append(cur); cur = []
        cur.append(x)
    phrases.append(cur)
    rel = {"flute": .22, "cello": .45, "violin": .5}[kind]
    for ph in phrases:
        t0, end = ph[0][0], ph[-1][0] + ph[-1][1]
        n = int((end - t0 + rel) * SR)
        for desk in range(desks):
            pitch, amp, vib = np.zeros(n), np.zeros(n), np.zeros(n)
            for i, (t, d, m, bar, beat) in enumerate(ph):
                if desk == 0: note(kind, m, t, d)
                a = 0 if i == 0 else int((human(t, 7) - t0) * SR)
                pitch[a:] = m
                s = np.arange(n - a) / SR
                peak = (1.0 if beat in (0, 2) else .88) * touch(.92, .05) * (1 + .010 * (m - 74))
                swell = peak * (.80 + .20 * np.sin(np.pi * np.clip(s / max(d, .3), 0, 1)) ** .8)
                if i: swell *= 1 - .30 * np.exp(-((s - .012) / .028) ** 2)
                amp[a:] = swell
                vib[a:] = np.clip((s - .16) / .45, 0, 1) if d > .4 else 0
            w = int({"flute": .030, "cello": .060, "violin": .05}[kind] * SR)
            pitch = uniform_filter1d(uniform_filter1d(pitch, w), w); amp = uniform_filter1d(amp, int(.03 * SR))
            vib = uniform_filter1d(vib, int(.1 * SR))
            rate, depth = {"flute": (4.9, .10), "cello": (5.1, .16), "violin": (5.5, .14)}[kind]
            wob = np.sin(2 * np.pi * np.cumsum(rate * (1 + .07 * wander(n, 2))) / SR + desk * 2.1)
            f = hz(pitch + depth * vib * wob + .035 * wander(n, 4) + (desk - (desks - 1) / 2) * .07)
            phase = 2 * np.pi * np.cumsum(f) / SR + rng.uniform(0, 6)
            env = amp * ease(n, {"flute": .07, "cello": .13, "violin": .16}[kind], rel)
            if kind == "flute":
                s = np.sin(phase) + .40 * env * np.sin(2 * phase + .5) + .20 * env ** 2 * np.sin(3 * phase + 1) + .06 * env ** 2 * np.sin(4 * phase)
                breath = filt(rng.normal(size=n), 700, 3800) * .035
                s = (s * (1 + .09 * vib * wob) + breath) * env * .125
            else:
                xs, ys = BOX[kind]; s = np.zeros(n)
                for h in range(1, 23):
                    if h * f.min() > 7000: break
                    s += np.sin(h * phase + .9 * h * h) / h ** .9 * np.interp(h * f, xs, ys) * (.55 + .45 * env) ** (h * .35)
                s = (s * (1 + .05 * wander(n, 9)) + filt(rng.normal(size=n), 900, 3500) * .012) * env * .10
            put(kind, s, t0, gain / desks ** .5, pan + (desk - (desks - 1) / 2) * .35)

# Drums: all small and soft.
def noise(sec): return rng.normal(size=int(sec * SR)), np.arange(int(sec * SR)) / SR
def kick(v):
    t = np.arange(int(.32 * SR)) / SR
    return (np.sin(2 * np.pi * (50 * t + 62 * (1 - np.exp(-t * 30)) / 30)) * np.exp(-t * 11) + .05 * np.sin(2 * np.pi * 900 * t) * np.exp(-t * 260)) * ease(len(t), .0015, .08) * .5 * v
def shaker(v, sec=.075):
    x, t = noise(sec); return filt(x, 4000, 8200) * np.sin(np.pi * np.clip(t / sec, 0, 1) ** .6) ** 2 * .145 * v
def brush(v):
    x, t = noise(.26); return (filt(x, 900, 5200) * (np.exp(-t * 20) + .25 * np.exp(-t * 9)) * .15 + np.sin(2 * np.pi * 185 * t) * np.exp(-t * 32) * .12) * ease(len(t), .003, .06) * 1.3 * v
def rim(v):
    x, t = noise(.09); return (np.sin(2 * np.pi * 830 * t) + .6 * np.sin(2 * np.pi * 1420 * t + 1) + .25 * filt(x, 1500, 5000)) * np.exp(-t * 75) * ease(len(t), .0012, .02) * .16 * v
def clap(v):
    x, t = noise(.24)
    e = sum(np.exp(-np.clip(t - d, 0, None) * 120) * (t >= d) * .7 for d in (0, .010, .021)) + np.exp(-np.clip(t - .03, 0, None) * 22) * (t >= .03) * .75
    return filt(x, 850, 3600) * uniform_filter1d(e, 60) * ease(len(t), .001, .05) * .17 * v
def tom(m, v):
    t = np.arange(int(.4 * SR)) / SR
    return np.sin(2 * np.pi * hz(m) * (t + .010 * (1 - np.exp(-t * 28)))) * np.exp(-t * 10) * ease(len(t), .002, .1) * .28 * v
def cymbal(sec, rise=False):
    n = int(sec * SR); t = np.arange(n) / SR; out = np.zeros((n, 2))
    for c in (0, 1):
        out[:, c] = filt(rng.normal(size=n), 2600, 9000) + .14 * sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in rng.uniform(2300, 7000, 26))
    env = (t / sec) ** 2.6 * ease(n, .1, .06) if rise else (.65 * np.exp(-t * 3.2) + .35 * np.exp(-t * 1.2)) * ease(n, .006, sec * .4)
    return out * env[:, None] * .05

# ------------------------------------------------------------------ arrangement
def arrange():
    BUS.clear(); SCORE.clear()
    # -- pad: a voice that two neighbouring chords share is held, not struck again
    slots = [(bar_t(b + 1, 4 / len(h) * i), BAR / len(h), c) for b, h in enumerate(HARMONY) for i, c in enumerate(h)]
    breaks = {bar_t(b) for b in (14, 18, 20, 22, 26, 28, 33, 38, 43, 45, 53, 61, 65, 67)}
    held = {}
    for t, d, c in slots + [(DUR, 0, None)]:
        now = set(CHORDS[c][1]) if c else set()
        for m in list(held):
            if m not in now or t in breaks:
                s = held.pop(m); pad_note(m, s, t - s, attack=1.6 if s < .1 else .55)
        for m in now: held.setdefault(m, t)
    # high strings behind the open passages and thin ones over the snow
    for bar, m, k in ((13, 76, 1), (14, 78, 2), (18, 78, 1), (19, 81, 1), (43, 78, 1), (61, 78, 1), (62, 78, 1), (67, 78, 2)): pad_note(m, bar_t(bar), BAR * k, .55, .9, 1.4)
    for bar, m in ((22, 83), (24, 86)): pad_note(m, bar_t(bar), BAR * 2, .9, 1.8, 1.8)

    # -- piano
    def figure(bar, v):
        """The opening figure: a wide left hand in quavers, unhurried."""
        up = {"D": (50, 57, 64, 66), "G/D": (50, 55, 62, 66)}[chord_at(bar)]
        play_piano(38, bar_t(bar), BAR * (.5 if bar == 4 else 1.02), v * .8)
        for i, k in enumerate((None, 1, 2, 3, 2, 1, 2, 1)):
            if k is not None and not (bar == 4 and i >= 4): play_piano(up[k], bar_t(bar, i / 2), ((2 if bar == 4 else 4) - i / 2) * BEAT, v * (.62 if i % 2 else .7))
        if bar == 4:
            for i, m in enumerate((45, 57, 62, 64)): play_piano(m, bar_t(4, 2 + i / 2), (2 - i / 2) * BEAT, v * .66)
    for b in (1, 2, 3, 4): figure(b, .52)
    for b in (65, 66): figure(b, .46)
    for t, d, m, bar, beat in tune(ROOMS, range(45, 53)): play_piano(m, t, d + .3, .58 if beat == 0 else .5, .8)
    for b in range(5, 14):                                               # the road has no bass yet: soft low roots mark the chords
        for i, c in enumerate(HARMONY[b - 1]):
            r = CHORDS[c][0]; play_piano(r + 12 if r < 42 else r, bar_t(b, 2 * i), BAR / len(HARMONY[b - 1]), .5)
    for t, d, m, bar, beat in tune(OPEN):
        play_piano(m, t, d + .25, {0: .74, 1: .64, 2: .74}.get(beat, .6) * (.85 if bar >= 65 else 1), 3 if bar == 67 else .6)
        if bar == 13: play_piano(m - 12, t, d, .5)
    for i, m in enumerate((26, 38, 45, 57, 64, 66)): play_piano(m, bar_t(67) + .03 * i, 2 * BAR - .3, .52 - .02 * i, .3)
    for b in range(14, 20):                                              # broken chords under the singing
        for k, beat in enumerate((0, 1.5, 2.5, 3.5)):
            v = CHORDS[chord_at(b, beat)][1]; pick = (v[0], v[1]) if k == 0 else ((v[2],), (v[3],), (v[2],))[k - 1]
            for m in pick: play_piano(m, bar_t(b, beat), BEAT * 1.4 if beat != 1.5 else BEAT * .5, .5 if k == 0 else .42)
    for b, ms in ((20, (47, 54, 62)), (21, (43, 50, 59))):               # autumn: low and slow
        for i, m in enumerate(ms): play_piano(m, bar_t(b, i * .5), BAR - i * .3, .5)
    for b in range(33, 45):                                              # off-beat chords for the ride
        for beat in ((.5, 1.5, 2.5, 3.5) if b < 38 else (.75, 2.75) if b < 43 else (0, 1.5, 2.5, 3.5)):
            for m in CHORDS[chord_at(b, beat)][1][1:]: play_piano(m, bar_t(b, beat), BEAT * .3, .46, .15)

    # -- plucked pulse
    def arp(bar, steps, vel, lo=62, hi=81, soft=0):
        for s, k in steps:
            beat = s / 4; tn = tones(chord_at(bar, beat), lo, hi); m = tn[k % len(tn)]
            accent = 1.0 if s % 8 == 0 else .82 if s % 4 == 0 else .72 if s % 2 == 0 else .55
            play_pluck(m, bar_t(bar, beat) + (.012 if s % 2 else 0), vel * accent, -.38 if s % 4 < 2 else .30, 1.3, soft)
    A8 = [(0, 0), (2, 3), (4, 2), (6, 4), (8, 1), (10, 4), (12, 3), (14, 2)]
    A16 = [(0, 0), (2, 3), (3, 4), (4, 2), (6, 5), (7, 4), (8, 1), (10, 4), (11, 5), (12, 3), (14, 4), (15, 2)]
    A332 = [(0, 0), (3, 3), (4, 2), (6, 4), (8, 1), (11, 4), (12, 3), (14, 5)]
    for b in range(5, 20): arp(b, A8 if b < 7 else A16, .52 if b < 7 else .6 if b < 13 else .66 if b < 18 else .72, soft=1 if b < 7 else 0)
    for b in (20, 21): arp(b, [(0, 0), (4, 2), (8, 1), (12, 3)], .55, 57, 74, 1)
    arp(26, A8, .6, 66, 86); arp(27, A16, .68, 66, 86)
    for b in range(28, 45): arp(b, A332 if b < 33 else A16 if b < 38 else A332 if b < 43 else A16, .58, 62, 83)

    for b in range(45, 65):                                              # the rooms: one low note, then the chord opened slowly upwards
        c = HARMONY[b - 1]; r0 = CHORDS[c[0]][0]; play_piano(r0 + 12 if r0 < 36 else r0, bar_t(b), BAR * .98, .42)
        for i, k in enumerate((0, 1, 2, 3, 2, 1)):
            beat = .5 + i * .5 if b < 53 else (.5, 1, 1.5, 2, 2.5, 3)[i]
            play_piano(CHORDS[chord_at(b, beat)][1][k] - (12 if k == 0 and b % 2 else 0), bar_t(b, beat), ((2 if len(c) == 2 and beat < 2 else 4) - beat) * BEAT * .8, .30 if b < 53 else .27)
        if b >= 53: arp(b, [(0, 0), (4, 2), (8, 1), (12, 3)], .42, 62, 78, 1)

    # -- melodies
    def lead(part, bars, *insts):
        for t, d, m, bar, beat in tune(part, bars):
            v = 1.0 if beat in (0, 2) else .85
            if "string" in insts: play_pluck(m, t, .95 * v, .12, max(.5, round(d + .25, 2)), 0, "marimba", .85, 4)
            if "marimba" in insts: note("marimba", m, t, d); put("marimba", marimba(m), human(t, 4), .85 * touch(v), -.12)
            if "bell" in insts and beat % 1 == 0: play_bell(m + 12, t, .33 * v, .25, 2.0, 1)
    line(tune(SONG), "flute", 1.0, .06)
    line(tune(SONG, range(17, 20)), "violin", .55, -.15, 3)
    line(tune(CELLO), "cello", 1.0, -.16)
    line(tune(ROOMS, range(53, 65)), "flute", .8, .06); line(tune(UNDER), "cello", .8, -.16); line(tune(ROOMS, range(61, 65)), "violin", .45, -.15, 3)
    for k, m in enumerate((86, 78, 81, 83, 86, 81, 78, 83, 86, 81)): play_bell(m, bar_t(45 + 2 * k), .34, .3 * (-1) ** k, 4.0, 1)   # a small bell at each door
    lead(RIDE, range(28, 33), "string", "marimba")
    line(tune(RIDE, range(33, 45)), "flute", 1.0, .06); line(tune(RIDE, range(42, 45)), "violin", .6, -.15, 3)
    lead(RIDE, range(33, 38), "marimba"); lead(RIDE, range(38, 43), "string", "marimba")
    lead(RIDE, range(43, 45), "string", "marimba", "bell")

    # -- bells: snow, lamps, a few glints
    for i, (t, d, m, bar, beat) in enumerate(tune(SNOW)):
        play_bell(m, t, (.95 if beat == 0 else .78) * 2 ** (-max(0, m - 83) / 12), (-.3, .3, 0)[i % 3], 4.5)
        if beat == 0: play_bell(m - 12, t + .01, .45, .1, 4.5, 1)
    for t, d, m, bar, beat in tune(LAMPS): play_bell(m, t, .42 if bar < 67 else .36, .35 if m % 2 else -.35, 4.2, 1)
    for bar, beats, ms in ((14, (0, .25, .5), (78, 81, 86)), (18, (0, .25, .5, .75), (78, 83, 86, 90)), (43, (0, .25, .5), (83, 86, 90))):
        for k, m in zip(beats, ms): play_bell(m, bar_t(bar, k), .36, .3 * (-1) ** int(k * 4), 2.6, 1)
    for bar, g, run in ((18, .8, (69, 71, 74, 76, 78, 81)), (26, 1, (74, 76, 78, 81, 83, 86, 88))):   # runs up into summer and spring
        for i, m in enumerate(run): play_bell(m, bar_t(bar) - (len(run) - i) * BEAT / 4, g * (.18 + .035 * i), -.5 + i / 6, 1.6, 1)
    for k, g in ((0, .5), (.25, .34), (.5, .5), (.75, .28)):             # the bicycle's bell at 80 s
        for m, a in ((93, 1), (98, .5)): play_bell(m, bar_t(33, k), g * a, .45, 1.4)

    # -- bass
    for b in range(14, 20):
        for half in (0, 2):
            r = CHORDS[chord_at(b, half)][0]
            if half and len(HARMONY[b - 1]) == 1: play_bass(r + (12 if r < 38 else 7 if r < 40 else 0), bar_t(b, 2), 1.4, .62); play_bass(r, bar_t(b, 3.5), .5, .5)
            else: play_bass(r, bar_t(b, half), 1.9, .85)
    for b in (20, 21): play_bass(CHORDS[chord_at(b)][0], bar_t(b), 3.8, .8)
    for b in range(53, 65): play_bass(CHORDS[HARMONY[b - 1][0]][0], bar_t(b), 3.7, .5)
    play_bass(42, bar_t(26), 3.6, .6); play_bass(43, bar_t(27), 1.9, .7); play_bass(33, bar_t(27, 2), 1.9, .7)
    for b in range(28, 45):
        pat = [(0, 1.2, 0, .9), (1.5, .45, 0, .6), (2.5, .9, 1, .72), (3.5, .45, 0, .55)] if b < 33 else \
              [(0, .9, 0, .9), (1, .4, 2, .45), (2, .9, 1, .78), (3, .4, 2, .45), (3.5, .4, 0, .5)] if b < 38 else \
              [(0, .7, 0, .92), (.75, .6, 0, .6), (1.5, .45, 2, .62), (2, .7, 0, .85), (2.75, .6, 1, .6), (3.5, .45, 2, .6)] if b < 43 else \
              [(0, .95, 0, .95), (1, .45, 0, .6), (1.5, .45, 2, .66), (2, .95, 0, .9), (3, .45, 1, .62), (3.5, .45, 2, .66)]
        for beat, d, deg, v in pat:                                      # degree 0 root, 1 fifth, 2 octave
            c = chord_at(b, beat); r = CHORDS[c][0]
            m = (42, 45, 38)[deg] if c == "D/F#" else r + (0, 7 if r < 40 else -5, 12 if r < 41 else 0)[deg]
            play_bass(m, bar_t(b, beat), d, v)

    # -- drums
    def groove(b, kicks=(), backs=(), kind=None, shake=0.0, sixteenth=True):
        for beat, v in kicks: put("kick", kick(touch(v, .04)), human(bar_t(b, beat), 2))
        for beat, v in backs:
            for f in kind: put("perc", f(touch(v)), human(bar_t(b, beat) + .006, 3), 1, {rim: .28, clap: -.10, brush: .05}[f])
        if shake:
            for s in range(16 if sixteenth else 8):
                k = s if sixteenth else 2 * s
                put("perc", shaker(touch(shake * (1, .45, .8, .5)[k % 4], .12)), human(bar_t(b, k / 4) + (0 if k % 2 else -.012), 4), 1, -.34)
    for b in range(7, 13):
        groove(b, [(0, .55), (2.5, .35)] if b >= 9 else [], [(1, .4), (3, .5)] if b >= 10 else [(3, .35)] if b >= 8 else [], (rim,), .32 + .06 * (b - 7), b >= 9)
    groove(13, [], [], None, .3)                                         # the floor drops away in front of the gate
    for b in range(14, 20):
        groove(b, [(0, .8), (1.5, .4), (2, .65)] if b < 18 else [(0, .85), (1.5, .45), (2, .7), (3.5, .4)], [(1, .55), (3, .65)], (brush,), .6 if b < 18 else .7)
    groove(26, [], [], None, .3, False); groove(27, [(0, .5), (2, .55)], [(3, .4), (3.5, .5)], (rim,), .55)
    for b in range(28, 33): groove(b, [(0, .95), (1.5, .5), (2.5, .75)], [(1, .75), (3, .8)], (rim, brush), .75)
    for b in range(33, 38): groove(b, [(0, .95), (2, .85)], [(1, .7), (3, .75)] + [(k, .28) for k in (.5, 1.5, 2.5, 3.5)], (brush,), .85)
    for b in range(38, 43): groove(b, [(0, 1), (.75, .55), (2, .85), (2.75, .55)], [(1, .85), (3, .9)], (clap, rim), .8)
    for b in (43, 44): groove(b, [(0, 1), (1.5, .55), (2, .95), (3.5, .5)], [(1, .95), (3, 1)], (clap, brush), .95)
    for b, hits in ((13, ((3, 50, .4), (3.25, 50, .5), (3.5, 45, .6), (3.75, 45, .7))), (17, ((3, 50, .35), (3.5, 45, .5), (3.75, 45, .6))),
                    (37, ((3, 57, .6), (3.25, 54, .6), (3.5, 50, .75), (3.75, 45, .85))), (32, ((3.5, 54, .5), (3.75, 50, .6))),
                    (42, ((2.5, 57, .5), (3, 54, .65), (3.25, 54, .55), (3.5, 50, .75), (3.75, 45, .85)))):
        for k, m, v in hits: put("perc", tom(m, v), human(bar_t(b, k), 3), 1, (54 - m) * .05)
    for bar, sec, g in ((14, 3.75, 1.25), (18, 2.5, .9), (26, 1.25, .4), (28, 1.6, .55), (38, .9, .5), (43, 2.5, 1.1)): put("cymbal", cymbal(sec, True), bar_t(bar) - sec, g)
    for bar, g in ((14, .8), (18, .6), (28, .6), (33, .35), (38, .5), (43, .85), (45, .3), (65, .22)): put("cymbal", cymbal(4.0), bar_t(bar), g)

    # -- air: a breath of wind at the start, in the snow and at dusk
    x = np.stack([filt(rng.normal(size=N), 300, 1500, 1) for _ in range(2)], 1)
    env = np.interp(np.arange(N) / SR, [0, 2, 8, 13, 50, 54, 61, 64, 158, 162, 166, 169], [0, 1, .8, 0, 0, 1, .9, 0, 0, .8, .6, 0]) * (.75 + .25 * wander(N, .5))
    put("air", x * env[:, None] * .010, 0)

# ------------------------------------------------------------------ rooms and master
def room(t60_low, t60_high, sec, predelay, early, seed):
    """Impulse response: a few early reflections, then noise whose bands decay at their own speed (highs die first)."""
    r = np.random.default_rng(seed); n = int(sec * SR); t = np.arange(n) / SR; ir = np.zeros((n, 2))
    edges = [120, 250, 500, 1000, 2000, 4000, 8000]
    for c in (0, 1):
        x = r.normal(size=n)
        for i in range(len(edges) - 1):
            t60 = t60_low + (t60_high - t60_low) * i / (len(edges) - 2)
            ir[:, c] += filt(x, edges[i], edges[i + 1]) * 10 ** (-3 * t / t60) * (1, 1, .95, .8, .55, .28)[i]
        ir[:, c] *= 1 - np.exp(-t / .012)
    ir /= np.sqrt((ir ** 2).sum(0))
    ir = np.concatenate([np.zeros((int(predelay * SR), 2)), ir])
    for k in range(9):
        d = int(r.uniform(.006, predelay + .045) * SR); ir[d, k % 2] += early * r.choice([-1, 1]) * .8 ** k
        ir[d + int(r.uniform(5, 25)), 1 - k % 2] += early * .5 * .8 ** k
    return ir

def k_weight(x):
    a = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0)
    return lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], a, axis=0)
def lufs(x):
    p = (k_weight(x) ** 2).sum(1); c = np.concatenate([[0], np.cumsum(p)]); w, h = int(.4 * SR), int(.1 * SR)
    i = np.arange(0, len(p) - w + 1, h); z = (c[i + w] - c[i]) / w; z = z[z > 10 ** ((-70 + .691) / 10)]
    z = z[z > z.mean() * .1]
    return -.691 + 10 * np.log10(z.mean())
def limit(x, ceiling):
    """Look-ahead limiter on the 4x oversampled peak."""
    pk = np.abs(resample_poly(x, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1)
    w = int(.006 * SR); g = np.minimum(1, ceiling / np.maximum(maximum_filter1d(pk, 2 * w + 1), 1e-9))
    s = uniform_filter1d(g, w)
    rel = np.exp(-1 / (.12 * SR)); slow = 1 - lfilter([1 - rel], [1, -rel], 1 - s)   # the way back up is slow
    return x * np.minimum(s, slow)[:, None]

def master(report=None):
    mix, r_in, h_in = (np.zeros((N + TAIL, 2)) for _ in range(3))
    for name, x in BUS.items():
        x = x * automation(name); r, h = SENDS[name]
        if name in DRIVE: x = np.tanh(x * DRIVE[name]) / DRIVE[name]
        mix += x; r_in += r * x; h_in += h * x
    r_in, h_in = filt(r_in, 180), filt(h_in, 220)
    for src, ir, g in ((r_in, room(.7, .4, .8, .008, .35, 3), .9), (h_in, room(3.0, 1.3, 3.4, .024, .22, 4), 1.0)):
        for c in (0, 1): mix[:, c] += g * fftconvolve(src[:, c], ir[:, c])[:N + TAIL]
    mix = filt(mix[:N], 32)
    mid, side = mix.mean(1), (mix[:, 0] - mix[:, 1]) / 2
    side = filt(side, 110, order=1)                                       # the low end stays in the middle
    mix = np.stack([mid + side, mid - side], 1)
    mix -= .20 * filt(mix, 230, 420, 1)                                   # less mud
    mix = filt(mix + .32 * filt(mix, 3500, order=1), hi=14000, order=1)    # a little light on top, no edge
    mix *= 10 ** ((-16 - lufs(mix)) / 20)
    e = np.sqrt(uniform_filter1d((mix ** 2).mean(1), int(.12 * SR)) + 1e-9)   # gentle bus compression, 1.6 : 1
    g = np.minimum(1, (e / 10 ** (-17 / 20)) ** (1 / 1.6 - 1)); mix *= uniform_filter1d(g, int(.08 * SR))[:, None]
    t = np.arange(N) / SR
    mix *= uniform_filter1d(10 ** (np.interp(t, [bar_t(b) for b, _ in ARC], [d for _, d in ARC]) / 20), int(.05 * SR))[:, None]
    fade = np.where(t < 167.4, 1, np.where(t < 169.8, .5 + .5 * np.cos(np.pi * (t - 167.4) / 2.4), 0)) * np.minimum(1, t / .01)
    mix *= fade[:, None]
    gain = 1.0
    for _ in range(4):
        out = limit(mix * gain, 10 ** (-1.5 / 20)); gain *= 10 ** ((-15 - lufs(out)) / 20)
    out = limit(mix * gain, 10 ** (-1.5 / 20))
    if report is not None: report["limiter dB"] = 20 * np.log10((np.abs(out) + 1e-4) / (np.abs(mix * gain) + 1e-4)).min(1)
    return out

def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "work" / "music.wav"
    arrange(); x = master()
    dither = (rng.uniform(-.5, .5, x.shape) + rng.uniform(-.5, .5, x.shape)) / 32768
    dither[int(169.8 * SR):] = 0
    out.parent.mkdir(parents=True, exist_ok=True)
    wavfile.write(out, SR, np.round(np.clip(x + dither, -1, 1) * 32767).astype(np.int16))
    print(f"{out}  {len(x) / SR:.1f} s  {lufs(x):.1f} LUFS  peak {20 * np.log10(np.abs(x).max()):.1f} dBFS")

if __name__ == "__main__":
    main()
