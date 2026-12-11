"""Original procedural score + SFX for the ORAKSER explainer (no third-party audio).

Writes audio/music/score_bed.wav and audio/sfx/sfx_track.wav (48 kHz stereo, 120 s).
Harmony: D minor colour (Dm9 - Bbmaj7 - Gm9 - A7sus) resolving to D major / Fmaj at the
logo reveal. Textures: soft additive pad, sub pulse, FM bell motif, rising air at cuts.
"""
import json, os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
DUR = 120.0
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)
HERE = os.path.dirname(os.path.abspath(__file__))

# scene boundaries (s) — from shot table
CUTS = [10, 22, 38, 62, 78, 96, 101, 113]
BPM = 84
BEAT = 60 / BPM


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env_adsr(n, a, d, s, r):
    e = np.ones(n) * s
    A, D, R = int(a * SR), int(d * SR), int(r * SR)
    A = min(A, n); e[:A] = np.linspace(0, 1, A)
    D = min(D, n - A); e[A:A + D] = np.linspace(1, s, D)
    if R and R < n:
        e[-R:] *= np.linspace(1, 0, R)
    return e


def lp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'low', fs=SR, output='sos'), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'high', fs=SR, output='sos'), x)


def place(buf, sig, start):
    i = int(start * SR)
    j = min(N, i + len(sig))
    if j > i:
        buf[:, i:j] += sig[:, :j - i] if sig.ndim == 2 else sig[:j - i]


def pad_voice(freq, n, bright=1.0):
    tt = np.arange(n) / SR
    out = np.zeros(n)
    for k, amp in enumerate([1, .5, .28, .16, .09, .05], 1):
        for det in (-0.07, 0.07):
            f = freq * k * 2 ** (det / 12)
            out += amp * bright ** (k - 1) * np.sin(2 * np.pi * f * tt + rng.uniform(0, 6.28))
    return out


# --- chord timeline (start, end, midi notes, level)
DM9 = [50, 57, 60, 64, 65]       # D A C E F
BBM7 = [46, 53, 57, 62, 65]      # Bb F A D F
GM9 = [43, 50, 57, 58, 62]       # G D A Bb D
A7S = [45, 52, 55, 59, 62]       # A E G B D
FMAJ = [41, 53, 57, 60, 64]      # F F A C E
DMAJ = [50, 57, 62, 66, 69]      # D A D F# A
prog = [DM9, BBM7, GM9, A7S]
chords = []
tcur = 0.0
i = 0
seg = 8 * BEAT * 1.0  # two bars per chord
while tcur < 101:
    chords.append((tcur, tcur + seg, prog[i % 4]))
    tcur += seg
    i += 1
chords = [(a, min(b, 101), c) for a, b, c in chords if a < 101]
chords += [(101, 107, BBM7), (107, 113, FMAJ), (113, 120, DMAJ)]

# overall intensity curve (0..1) by scene
key_t = [0, 6, 10, 22, 38, 50, 62, 78, 96, 101, 109.5, 113, 118, 120]
key_v = [.0, .35, .45, .55, .6, .7, .62, .66, .72, .5, .95, .7, .55, .0]
inten = np.interp(t, key_t, key_v)

music = np.zeros((2, N))

# Pad
pad = np.zeros(N)
for a, b, notes in chords:
    n = int((b - a + 2.5) * SR)
    e = env_adsr(n, 1.8, 1.0, .85, 2.5)
    s = sum(pad_voice(hz(m), n, .55) for m in notes) / len(notes)
    seg_ = s * e
    i0 = int(a * SR); j0 = min(N, i0 + n)
    pad[i0:j0] += seg_[:j0 - i0]
pad = lp(pad, 1800)
pad_l = pad
pad_r = np.roll(pad, int(0.011 * SR))
music[0] += 0.22 * pad_l * (0.5 + 0.5 * inten)
music[1] += 0.22 * pad_r * (0.5 + 0.5 * inten)

# Sub pulse on each beat from 10s (soft heartbeat), stops at 101 and returns at 109.5
sub = np.zeros(N)
bt = 10.0
while bt < 120:
    if not (101 <= bt < 109.5):
        root = next(c for a, b, c in chords if a <= bt < b)[0] - 12
        n = int(0.55 * SR)
        tt = np.arange(n) / SR
        f = hz(root) * (1 + 0.6 * np.exp(-tt * 40))
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 6)
        i0 = int(bt * SR); j0 = min(N, i0 + n)
        sub[i0:j0] += s[:j0 - i0]
    bt += BEAT
music += 0.16 * sub * inten

# FM bell motif: D5 A4 F5 E5 ... on bar starts, every 2 bars, from 22s
def bell(freq, dur=2.6, idx=2.2):
    n = int(dur * SR); tt = np.arange(n) / SR
    mod = idx * np.exp(-tt * 3) * np.sin(2 * np.pi * freq * 3.5 * tt)
    return np.sin(2 * np.pi * freq * tt + mod) * np.exp(-tt * 2.2)

motif = [74, 69, 77, 76, 74, 72, 69, 67]
bt = 22.0; k = 0
while bt < 100:
    for off, m in [(0, motif[k % 8]), (BEAT * 1.5, motif[(k + 1) % 8]), (BEAT * 3, motif[(k + 2) % 8])]:
        b = bell(hz(m)) * 0.09
        pan = 0.35 + 0.3 * ((k % 3) / 2)
        place(music, np.vstack([b * (1 - pan), b * pan]), bt + off)
    bt += 8 * BEAT; k += 3

# Arpeggio shimmer during lanes (38-62) and documents (78-96)
for a0, b0 in [(38, 62), (78, 96)]:
    bt = a0
    j = 0
    while bt < b0:
        notes = next(c for a, b, c in chords if a <= bt < b)
        m = notes[1:][j % 4] + 12
        b = bell(hz(m), 0.9, 1.0) * 0.035
        pan = 0.5 + 0.35 * np.sin(j * 0.9)
        place(music, np.vstack([b * (1 - pan), b * pan]), bt)
        bt += BEAT / 2; j += 1

# Reveal: big swell + bell chord at 109.5 (logo), soft tail for end card
for m in [62, 66, 69, 74, 78]:
    b = bell(hz(m), 6.0, 1.6) * 0.07
    place(music, np.vstack([b, b]), 109.5)

music = lp(music, 9000)
# gentle stereo room: short multi-tap delay
room = np.zeros_like(music)
for d, g in [(0.031, .25), (0.047, .2), (0.083, .15), (0.131, .1)]:
    sh = int(d * SR)
    room[0, sh:] += g * music[1, :-sh]
    room[1, sh:] += g * music[0, :-sh]
music += lp(room, 4000)
# fade in/out
fade = np.clip(t / 2.0, 0, 1) * np.clip((DUR - t) / 3.0, 0, 1)
music *= fade

# --- SFX
sfx = np.zeros((2, N))

def whoosh(dur=1.2, rise=True):
    n = int(dur * SR); tt = np.arange(n) / SR
    noise = rng.standard_normal(n)
    out = np.zeros(n)
    # sweeping band via moving lowpass approximation: blend of filtered layers
    layers = [lp(hp(noise, f * 0.5), f) for f in (400, 1200, 3500)]
    w = tt / dur if rise else 1 - tt / dur
    out = layers[0] * (1 - w) + layers[1] * (1 - abs(w - .5) * 2) + layers[2] * w
    e = np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 2
    return out * e

def tick(freq=2200, dur=0.12):
    n = int(dur * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * freq * tt) + .4 * np.sin(2 * np.pi * freq * 2.01 * tt)) * np.exp(-tt * 45)

def thump(freq=55, dur=1.2):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = freq * (1 + 1.5 * np.exp(-tt * 25))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 4)

def paper(dur=0.35):
    n = int(dur * SR); tt = np.arange(n) / SR
    return hp(rng.standard_normal(n), 2500) * np.exp(-tt * 12) * (1 + 0.5 * np.sin(2 * np.pi * 30 * tt))

events = []
for c in CUTS:
    events.append(('whoosh', c - 0.6, 0.10))
events += [('tick', 1.2, 0.12), ('thump', 3.0, 0.25)]           # capsule opens
events += [('thump', 10 + 262 / 30, .30), ('thump', 10 + 290 / 30, .30), ('thump', 10 + 318 / 30, .34)]
for i in range(5):                                               # products routes
    events.append(('tick', 22 + 1.5 + i * 2.6, .07))
for i in range(8):                                               # lanes
    events.append(('tick', 38 + (121 + 67.5 * i + 34) / 30, .09))
for i, f in enumerate([150, 200, 250, 300]):                     # device classes A-D
    events.append(('tick', 62 + f / 30, .08))
for i in range(4):                                               # documents
    events.append(('paper', 78 + 2.0 + i * 1.6, .10))
events += [('thump', 96.3, .18), ('thump', 109.5, .40), ('whoosh', 108.9, .12)]

timeline = []
for kind, at, g in events:
    if kind == 'whoosh':
        s = whoosh(); pan = .5
    elif kind == 'tick':
        s = tick(); pan = .35 + .3 * rng.random()
    elif kind == 'thump':
        s = thump(); pan = .5
    else:
        s = paper(); pan = .55
    s = s / (np.max(np.abs(s)) + 1e-9) * g
    place(sfx, np.vstack([s * (1 - pan) * 2, s * pan * 2]) * .5, at)
    timeline.append({'kind': kind, 'at': round(at, 2)})


def write(path, x):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    x = x / max(1e-9, np.max(np.abs(x))) * 0.89
    wavfile.write(path, SR, (x.T * 32767).astype(np.int16))

write(os.path.join(HERE, 'music', 'score_bed.wav'), music)
write(os.path.join(HERE, 'sfx', 'sfx_track.wav'), sfx)
json.dump(timeline, open(os.path.join(HERE, 'sfx', 'sfx_timeline.json'), 'w'), indent=1)
print('ok', len(timeline), 'sfx events')
