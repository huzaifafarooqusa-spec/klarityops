"""Synthesises the reel's soundtrack to audio.wav (no samples, all generated).

Cues come from events.json, which render.js exports from the page itself,
so every throw, bounce and catch lands on the frame it belongs to.

 0.0  soft marimba plucks on each throw, a ticking clock that speeds up
 1.5+ an airy pop as each new ball joins, a tense drone that rises with the load
 6.0  "quick question?" ping
 7.0  everything drops: bounce thuds, a low hit, the drone cuts
 8.2  footsteps as the owners walk in, plucks as each takes a pair
10.6  VISION: a warm bell
11.4  calm chords, a rising tone under the growth curve, end chord at 15.6
"""
import json
import os
import wave
import numpy as np

SR = 44100
DUR = 18.0
N = int(SR * DUR)
L = np.zeros(N)
R = np.zeros(N)
rng = np.random.default_rng(7)
HERE = os.path.dirname(os.path.abspath(__file__))
EV = json.load(open(os.path.join(HERE, 'events.json')))


def t_arr(d):
    return np.arange(int(SR * d)) / SR


def place(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N or i < 0:
        return
    sig = sig[: N - i]
    L[i:i + len(sig)] += sig * gain * (1 - max(0, pan))
    R[i:i + len(sig)] += sig * gain * (1 + min(0, pan))


def hz(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def marimba(f, d=0.5):
    t = t_arr(d)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 40)
    return s * np.exp(-t * 9) * np.minimum(1, t / 0.002)


def bell(f, d=2.5):
    t = t_arr(d)
    s = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * k)
            for m, a, k in [(1, 1, 1.6), (2.01, .5, 2.4), (3.02, .25, 3.5), (4.17, .15, 5)])
    return s * np.minimum(1, t / 0.003)


def pad(freqs, d, a=0.6, r=1.0):
    t = t_arr(d)
    s = sum(np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 1.003 * t) for f in freqs) / len(freqs)
    e = np.minimum(1, t / a) * np.minimum(1, (d - t) / r)
    return s * np.clip(e, 0, 1)


def noise_burst(d, lp=0.9, decay=30):
    n = rng.standard_normal(int(SR * d))
    y = np.zeros_like(n)
    acc = 0
    for i in range(len(n)):  # one-pole low pass
        acc = lp * acc + (1 - lp) * n[i]
        y[i] = acc
    return y * np.exp(-t_arr(d) * decay)


def thud(v=1.0):
    t = t_arr(0.35)
    f = 90 + 60 * np.exp(-t * 30)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)
    return s + 0.3 * noise_burst(0.35, 0.8, 40)


SCALE = [60, 62, 64, 67, 69, 72, 74, 76]  # C major pentatonic-ish

# 1. throws: marimba, quieter as the load grows so it stays a texture
k = 0
for e in EV:
    if e['type'] == 'throw':
        n = e.get('n', 2)
        note = SCALE[(k * 3) % len(SCALE)] + (12 if k % 5 == 0 else 0)
        place(marimba(hz(note)), e['t'], 0.16 / (1 + 0.12 * n), e['pan'] * 0.6)
        k += 1

# 2. ball joins: airy pop
for e in EV:
    if e['type'] == 'enter':
        t = t_arr(0.25)
        f = 500 + 900 * t / 0.25
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18)
        place(s + 0.2 * noise_burst(0.25, 0.6, 25), e['t'] - 0.05, 0.12, e['pan'])

# 3. tension drone 1.5 to 7.0, rising in pitch and volume, plus a ticking clock
t = t_arr(5.5)
f = 55 * 2 ** (t / 5.5 * 0.5)
dr = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)
dr *= (t / 5.5) ** 1.5 * np.minimum(1, (5.5 - t) / 0.03)
place(dr, 1.5, 0.22)
tick = 0.0
while tick < 7.0:
    place(marimba(2400, 0.05), tick, 0.05, 0.3 if int(tick * 10) % 2 else -0.3)
    tick += 0.5 - 0.3 * (tick / 7.0)

# 4. quick question ping
place(bell(hz(83), 0.6), 6.0, 0.18, 0.5)
place(bell(hz(83), 0.6), 6.18, 0.14, 0.5)

# 5. the drop: low hit, bounces
place(thud(), 7.0, 0.5)
t = t_arr(1.2)
place(np.sin(2 * np.pi * 45 * t) * np.exp(-t * 3), 7.0, 0.35)
for e in EV:
    if e['type'] == 'bounce':
        place(thud(), e['t'], 0.35 * min(1, abs(e['v']) / 900 + 0.2), rng.uniform(-0.5, 0.5))

# 6. owners walk in (8.2 to 9.4): soft steps from both sides
for i in range(8):
    tt = 8.2 + i * 0.16
    place(noise_burst(0.08, 0.7, 60), tt, 0.12, -0.7 if i % 2 else 0.7)

# 7. catches: rising plucks per pair
for j, e in enumerate([e for e in EV if e['type'] == 'catch']):
    place(marimba(hz([67, 69, 72, 74, 76, 79, 81, 84][j % 8])), e['t'], 0.2, e['pan'] * 0.7)

# 8. pair labels pop
for j in range(4):
    place(marimba(hz(88), 0.15), 9.5 + j * 0.55, 0.06)

# 9. VISION bell
place(bell(hz(72), 3.0), 11.35, 0.32)
place(bell(hz(79), 3.0), 11.37, 0.18)

# 10. calm chords from 11.4, rising tone under the curve (13.1 to 14.5), end chord 15.6
chords = [(11.4, [48, 55, 64, 67]), (12.8, [45, 52, 60, 64]), (14.2, [41, 48, 57, 60])]
for at, notes in chords:
    place(pad([hz(m) for m in notes], 1.9, 0.4, 0.8), at, 0.16)
t = t_arr(1.6)
f = hz(60) * 2 ** (t / 1.6)
place(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.3) * np.minimum(1, (1.6 - t) / 0.2), 13.0, 0.06)
place(pad([hz(m) for m in [48, 55, 64, 67, 72]], 2.4, 0.05, 1.8), 15.6, 0.2)
place(bell(hz(84), 2.0), 15.6, 0.14)

# soft room: short feedback delay
for buf in (L, R):
    d = int(0.11 * SR)
    for _ in range(3):
        buf[d:] += buf[:-d] * 0.18

mix = np.stack([L, R], 1)
mix /= max(1e-9, np.abs(mix).max()) / 0.89
fade = np.minimum(1, (DUR - np.arange(N) / SR) / 0.5)
mix *= fade[:, None]
with wave.open(os.path.join(HERE, 'audio.wav'), 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print('audio.wav', DUR, 's,', len(EV), 'cues')
