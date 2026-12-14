"""Original soundtrack + sound design for the KlarityOps reel.

Modelled on the reference reel's feel (about 120 BPM, bright groove in G,
quiet intro, bass drop at the collage, a whoosh or pop on every cut), but
every sound is synthesised here, so nothing is copied from the reference.

    python3 promo/make_audio.py   ->  promo/klarityops-reel-audio.wav
"""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
import wave, os

SR = 48000
DUR = 19.5
BPM = 120
BEAT = 60 / BPM
S16 = BEAT / 4
N = int(SR * DUR)
rs = np.random.default_rng(3)

L = np.zeros(N); R = np.zeros(N)
music_bus = np.zeros((2, N)); sfx_bus = np.zeros((2, N)); duck = np.ones(N)


def midi(m): return 440 * 2 ** ((m - 69) / 12)


def place(bus, sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    sig = sig[: N - i] * gain
    bus[0, i:i + len(sig)] += sig * np.sqrt((1 - pan) / 2) * 1.414
    bus[1, i:i + len(sig)] += sig * np.sqrt((1 + pan) / 2) * 1.414


def env(n, a=0.002, d=0.2, curve=1.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-5)) * np.exp(-t / d * curve)
    return e


def filt(x, kind, f, order=2):
    if isinstance(f, (list, tuple)):
        sos = butter(order, [f[0] / (SR / 2), f[1] / (SR / 2)], kind, output='sos')
    else:
        sos = butter(order, f / (SR / 2), kind, output='sos')
    return sosfilt(sos, x)


def noise(sec): return rs.standard_normal(int(sec * SR))


# ---------------- drums ----------------
def kick(sec=0.45):
    n = int(sec * SR); t = np.arange(n) / SR
    f = 46 + 110 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.22)
    click = filt(noise(sec), 'highpass', 2500) * np.exp(-t / 0.004) * 0.35
    return np.tanh((body + click) * 1.6) * 0.9


def clap():
    sec = 0.35; n = int(sec * SR); t = np.arange(n) / SR
    nz = filt(noise(sec), 'bandpass', [900, 5000])
    e = np.zeros(n)
    for k, off in enumerate([0, 0.010, 0.021, 0.031]):
        i = int(off * SR); e[i:] += np.exp(-(t[: n - i]) / (0.008 if k < 3 else 0.11))
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05) * 0.3
    return (nz * e * 0.55 + tone) * 0.8


def hat(open_=False):
    sec = 0.32 if open_ else 0.06
    n = int(sec * SR); t = np.arange(n) / SR
    x = filt(noise(sec), 'highpass', 7500)
    return x * np.exp(-t / (0.09 if open_ else 0.014)) * 0.35


def shaker():
    sec = 0.08; t = np.arange(int(sec * SR)) / SR
    return filt(noise(sec), 'bandpass', [4000, 9000]) * np.sin(np.pi * t / sec) ** 2 * 0.16


def crash():
    sec = 2.2; t = np.arange(int(sec * SR)) / SR
    x = filt(noise(sec), 'highpass', 4000)
    return x * np.exp(-t / 0.7) * 0.3


# ---------------- tonal ----------------
def ep_note(m, sec, vel=1.0):
    """Soft electric-piano: FM tine + warm body."""
    n = int(sec * SR) + int(0.4 * SR); t = np.arange(n) / SR
    f = midi(m)
    idx = 1.6 * np.exp(-t / 0.08)
    tine = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
    body = 0.5 * np.sin(2 * np.pi * f * t) + 0.12 * np.sin(2 * np.pi * 2 * f * t)
    e = env(n, 0.003, 0.9)
    rel = np.ones(n); k = int(sec * SR); rel[k:] = np.exp(-np.arange(n - k) / SR / 0.06)
    return (tine * 0.45 + body) * e * rel * vel * 0.13


def pad_chord(ms, sec):
    n = int(sec * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for m in ms:
        for det in (-0.08, 0.08):
            f = midi(m) * 2 ** (det / 12)
            x += 2 * ((t * f) % 1) - 1   # saw
    x = filt(x, 'lowpass', 1400)
    a = np.minimum(1, t / 0.25) * np.minimum(1, (sec - t) / 0.3)
    return x * a * 0.018


def bass808(m, sec, glide_to=None):
    n = int((sec + 0.05) * SR); t = np.arange(n) / SR
    f0 = midi(m)
    f = np.full(n, f0)
    if glide_to is not None:
        g = np.clip((t - sec * 0.55) / (sec * 0.35), 0, 1)
        f = f0 * (midi(glide_to) / f0) ** g
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.25 * np.sin(2 * ph)
    e = np.minimum(1, t / 0.004) * np.exp(-t / 0.9) * np.clip((sec + 0.05 - t) / 0.05, 0, 1)
    return np.tanh(x * e * 2.2) * 0.42


def pluck(m, vel=1.0):
    sec = 0.35; n = int(sec * SR); t = np.arange(n) / SR
    f = midi(m)
    x = 2 * ((t * f) % 1) - 1
    x = filt(x, 'lowpass', 3200) * np.exp(-t / 0.09)
    return x * 0.09 * vel


# ---------------- sfx ----------------
def whoosh(sec=0.45, f0=400, f1=5000, gain=1.0, rev=False):
    n = int(sec * SR); t = np.arange(n) / SR
    x = noise(sec)
    out = np.zeros(n); blk = 512
    for i in range(0, n, blk):
        p = i / n
        fc = f0 * (f1 / f0) ** (p if not rev else 1 - p)
        seg = x[max(0, i - 2048): i + blk]
        y = filt(seg, 'bandpass', [max(60, fc * 0.6), min(20000, fc * 1.6)])
        out[i:i + blk] = y[-len(out[i:i + blk]):]
    shape = np.sin(np.pi * np.clip(t / sec, 0, 1)) ** 1.6
    if rev: shape = (t / sec) ** 2.2 * np.exp(-(np.maximum(0, t / sec - .92)) * 40)
    return out * shape * 0.5 * gain


def pop(f=900, gain=1.0):
    sec = 0.12; t = np.arange(int(sec * SR)) / SR
    fr = f * (1 + 1.6 * np.exp(-t / 0.012))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.03) * 0.4 * gain


def blip(f, gain=1.0):
    sec = 0.09; t = np.arange(int(sec * SR)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t / 0.025) * 0.22 * gain


def chime(m, gain=1.0):
    sec = 1.2; t = np.arange(int(sec * SR)) / SR
    f = midi(m)
    x = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.15) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / 0.06)
    return x * np.exp(-t / 0.35) * 0.1 * gain


def impact(gain=1.0):
    sec = 1.6; t = np.arange(int(sec * SR)) / SR
    f = 38 + 70 * np.exp(-t / 0.06)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.45)
    nz = filt(noise(sec), 'lowpass', 2500) * np.exp(-t / 0.12) * 0.5
    return np.tanh((sub + nz) * 1.5) * 0.6 * gain


def riser(sec):
    n = int(sec * SR); t = np.arange(n) / SR
    p = t / sec
    f = 180 * (2 ** (p * 3))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.15
    nz = filt(noise(sec), 'highpass', 1500) * 0.35
    return (tone + nz) * p ** 2.2 * 0.5


def swish(sec=0.48, gain=1.0):
    """Paint brush stroke: bristly bandpassed noise with grainy flutter."""
    n = int(sec * SR); t = np.arange(n) / SR
    x = filt(noise(sec), 'bandpass', [1200, 7000])
    grain = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 37 * t + 3 * np.sin(2 * np.pi * 5 * t)))
    shape = np.sin(np.pi * t / sec) ** 0.8
    low = filt(noise(sec), 'bandpass', [250, 900]) * 0.4
    return (x * grain + low) * shape * 0.45 * gain


def click():
    sec = 0.03; t = np.arange(int(sec * SR)) / SR
    return filt(noise(sec), 'bandpass', [2000, 6000]) * np.exp(-t / 0.004) * 0.3


# ---------------- arrangement ----------------
# chords per bar (2 s): Gmaj9, Em9, Cmaj9, D6/9
CH = [[55, 59, 62, 66, 69], [52, 55, 59, 62, 66], [48, 52, 55, 59, 62], [50, 54, 57, 59, 64]]
ROOT = [31, 28, 36, 38]          # 808 roots
COMP = [(0, 3), (3, 1), (6, 2), (10, 2), (12, 1), (14, 2)]   # (16th, length)
KICK = [0, 6, 10]                # hip-hop-ish bounce
KICK_B = [0, 6, 10, 13]


def section(t):
    if t < 1.5: return 'intro'
    if t < 3.0: return 'build'
    if t < 6.0: return 'groove'
    if t < 8.5: return 'break'
    if t < 17.0: return 'drop'
    if t < 19.0: return 'end'
    return 'tail'


bar = 0
while bar * 2 < 19.0:
    bt = bar * 2.0
    ch = CH[bar % 4]
    # pad underneath everything
    place(music_bus, pad_chord(ch, 2.0), bt, 1.0)
    for s in range(16):
        t = bt + s * S16
        if t >= 19.0: break
        sec = section(t)
        # keys comp
        for pos, ln in COMP:
            if s == pos and sec in ('groove', 'break', 'drop', 'end', 'build'):
                v = 0.8 if sec == 'build' else 1.0
                for m in ch: place(music_bus, ep_note(m, ln * S16, v), t, 1.0, -0.15)
            if s == pos and sec == 'intro':
                for m in ch: place(music_bus, filt(ep_note(m, ln * S16, 0.7), 'lowpass', 900), t, 1.0)
        # drums
        if sec in ('groove', 'drop', 'end'):
            pat = KICK_B if (bar % 2 and sec == 'drop') else KICK
            if s in pat:
                place(music_bus, kick(), t, 1.0)
                i = int(t * SR); k = np.minimum(1, np.arange(int(.18 * SR)) / (.18 * SR)) * 0.55 + 0.45
                duck[i:i + len(k)] = np.minimum(duck[i:i + len(k)], k[: max(0, min(len(k), N - i))])
            if s in (4, 12): place(music_bus, clap(), t, 0.9, 0.05)
            if s % 2 == 0: place(music_bus, hat(open_=(s == 14)), t, 0.9 if s % 4 else 0.6, 0.3)
            else: place(music_bus, shaker(), t, 0.8, -0.3)
        elif sec == 'build':
            if s in (0, 8): place(music_bus, kick(), t, 0.8)
            if s % 2 == 0: place(music_bus, hat(), t, 0.6, 0.3)
        elif sec == 'break':
            if s % 2 == 0: place(music_bus, hat(), t, 0.7, 0.3)
            if s in (4, 12): place(music_bus, clap(), t, 0.5)
        # 808 in the drop
        if sec in ('drop', 'end') and s in KICK:
            nxt = [p for p in KICK if p > s]
            ln = ((nxt[0] if nxt else 16) - s) * S16
            glide = ROOT[bar % 4] + 12 if (s == 10 and bar % 2) else None
            place(music_bus, bass808(ROOT[bar % 4], ln * 0.95, glide), t, 1.0)
        # funky plucks in the drop
        if sec == 'drop' and s in (3, 7, 11, 15) and bar % 2 == 0:
            place(music_bus, pluck(ch[(s // 4) % len(ch)] + 12, 0.9), t, 1.0, 0.35)
    bar += 1

# snare roll + riser into the drop
for k in range(16):
    t = 7.5 + k * (1.0 / 16)
    place(music_bus, clap(), t, 0.15 + 0.5 * k / 16, 0.0)
place(sfx_bus, riser(2.0), 6.5, 1.0)
place(music_bus, crash(), 8.5, 1.0)
place(music_bus, crash(), 15.0, 0.7)
# end hit
place(music_bus, kick(), 19.0, 1.2); place(music_bus, crash(), 19.0, 0.9)
for m in [43, 55, 59, 62, 66, 69, 74]: place(music_bus, ep_note(m, 1.2, 1.1), 19.0, 1.0)

# ---------------- sound design, synced to the picture ----------------
fx = [
    (0.00, whoosh(0.5, 300, 3000, 0.8)), (0.06, pop(700, 1.2)), (0.14, whoosh(0.45, 500, 4000, 0.6)),
    (1.05, whoosh(0.35, 3000, 600, 0.6)), (1.22, whoosh(0.3, 800, 6000, 0.9)),
    (1.50, pop(600, 1.1)), (1.55, whoosh(1.2, 300, 1800, 0.5)), (2.55, whoosh(0.45, 400, 3000, 0.5)),
    (2.98, whoosh(0.35, 6000, 500, 0.9)), (3.06, pop(820, 1.2)), (4.05, whoosh(0.45, 300, 7000, 1.0)),
    (4.50, impact(0.55)), (4.50, whoosh(0.3, 5000, 400, 0.8)), (4.58, pop(650, 1.2)),
    (4.66, blip(1568, .6)), (4.74, blip(1760, .6)), (4.82, blip(1976, .6)), (4.90, blip(2349, .5)), (4.96, blip(2637, .5)), (5.02, blip(2960, .5)),
    (5.05, whoosh(0.3, 5000, 900, 0.8)), (5.25, chime(79, 1.0)), (5.30, pop(1100, 1.0)),
    (6.00, whoosh(0.3, 6000, 300, 0.9)), (6.30, whoosh(0.22, 400, 6000, 0.9)),
    (6.50, chime(86, 0.8)), (6.56, chime(83, 0.7)), (6.62, chime(79, 0.7)), (6.68, chime(74, 0.6)),
    (8.25, whoosh(0.28, 500, 8000, 0.9)), (8.50, impact(1.0)),
    (10.10, whoosh(0.4, 600, 6000, 0.7)), (10.25, whoosh(0.4, 4000, 500, 0.6)), (11.20, whoosh(0.32, 500, 7000, 0.9)),
    (11.50, impact(0.6)), (11.50, whoosh(0.35, 6000, 600, 0.9)), (12.78, whoosh(0.25, 400, 5000, 0.8)),
    (13.00, whoosh(0.3, 5000, 400, 0.8)),
    (13.18, swish(0.46, 1.1)), (13.72, swish(0.46, 1.1)), (14.26, swish(0.46, 1.1)),
    (14.72, chime(86, 1.0)), (14.78, chime(91, 0.8)), (14.84, chime(93, 0.6)),
    (15.00, impact(0.7)), (15.30, whoosh(0.3, 600, 5000, 0.8)),
    (15.85, whoosh(0.25, 400, 6000, 0.8)), (16.00, impact(0.5)), (16.78, whoosh(0.25, 600, 6000, 0.8)),
    (17.00, impact(0.6)), (17.75, pop(900, 1.2)), (18.0, chime(79, 0.7)), (18.08, chime(83, 0.6)),
]
for t, s in fx: place(sfx_bus, s, t, 1.0, float(rs.uniform(-.25, .25)))
# drop sparkle blips on the F letter bounces (one per beat)
for k, t in enumerate(np.arange(6.85, 7.95, 0.5)):
    place(sfx_bus, blip([1175, 1319, 1568][k % 3], 0.5), t)
for k in range(11): place(sfx_bus, blip(1568 + k * 120, 0.35), 7.95 + k * 0.018)
# card whooshes as the collage lands
for k in range(10): place(sfx_bus, whoosh(0.25, 800, 4000, 0.25), 8.5 + k * 0.06, 1.0, (k % 2) * .6 - .3)
# typing the URL
for k in range(14): place(sfx_bus, click(), 11.75 + k * (0.45 / 14), 1.0, 0.2)

# ---------------- mix ----------------
music = music_bus * duck
# simple stereo reverb
ir_t = np.arange(int(1.4 * SR)) / SR
irL = rs.standard_normal(len(ir_t)) * np.exp(-ir_t / 0.35); irR = rs.standard_normal(len(ir_t)) * np.exp(-ir_t / 0.35)
irL /= np.sqrt((irL ** 2).sum()); irR /= np.sqrt((irR ** 2).sum())
wet = np.stack([fftconvolve(music[0] + sfx_bus[0] * .5, irL)[:N], fftconvolve(music[1] + sfx_bus[1] * .5, irR)[:N]])
mix = music + sfx_bus * 0.9 + wet * 0.16
mix[:, :] = np.stack([filt(mix[0], 'highpass', 25), filt(mix[1], 'highpass', 25)])
# glue: soft clip + normalise
mix = np.tanh(mix * 1.3) / np.tanh(1.3)
fade = np.ones(N); fn = int(0.3 * SR); fade[-fn:] = np.linspace(1, 0, fn)
mix *= fade
mix /= np.abs(mix).max() / 0.7
pcm = (mix.T * 32767).astype(np.int16)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'klarityops-reel-audio.wav')
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('wrote', out)
