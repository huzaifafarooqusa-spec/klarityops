"""Synthesises the reel's soundtrack to audio.wav (no samples, all generated).

 0.0  low drone, heartbeat, rumble as the crowd appears
 2.4  chase: 150 bpm drums, bass, a rising siren lead, phone pings, whooshes
11.9  thud when he hits the ground
12.95 record scratch into near silence
13.6  soft pad under "What if it didn't all come back to you?"
15.6  bright chime, then a calm, warm groove with little "done" ticks
20.8  end card chord
"""
import wave
import numpy as np

SR = 44100
DUR = 24.5
N = int(SR * DUR)
L = np.zeros(N)
R = np.zeros(N)
rng = np.random.default_rng(4)


def t_arr(d):
    return np.arange(int(SR * d)) / SR


def place(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N:
        return
    sig = sig[: N - i]
    L[i : i + len(sig)] += sig * gain * (1 - max(0, pan))
    R[i : i + len(sig)] += sig * gain * (1 + min(0, pan))


def env(n, a=0.005, r=0.1):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def lowpass(x, k):
    # one pole; k in (0, 1], smaller is darker
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += k * (v - acc)
        y[i] = acc
    return y


def kick(d=0.35, f0=150, f1=45):
    t = t_arr(d)
    f = f1 + (f0 - f1) * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9)


def snare(d=0.22):
    t = t_arr(d)
    n = rng.standard_normal(len(t)) * np.exp(-t * 18)
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)
    return (n * 0.6 + tone * 0.5)


def hat(d=0.05):
    t = t_arr(d)
    n = rng.standard_normal(len(t))
    n = n - lowpass(n, 0.5)
    return n * np.exp(-t * 70)


def tone(f, d, kind="sine", a=0.01, r=0.2):
    t = t_arr(d)
    if kind == "saw":
        s = 2 * ((t * f) % 1) - 1
    elif kind == "square":
        s = np.sign(np.sin(2 * np.pi * f * t))
    elif kind == "tri":
        s = 2 * np.abs(2 * ((t * f) % 1) - 1) - 1
    else:
        s = np.sin(2 * np.pi * f * t)
    return s * env(len(t), a, r)


def ping(at, f=1760):
    t = t_arr(0.5)
    s = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.5 * t)) * np.exp(-t * 9)
    s2 = np.sin(2 * np.pi * f * 1.26 * t) * np.exp(-t * 9)
    place(s, at, 0.16, 0.3)
    place(s2, at + 0.09, 0.13, 0.3)


def whoosh(at, d=0.45, up=True):
    t = t_arr(d)
    n = rng.standard_normal(len(t))
    shape = np.sin(np.pi * t / d) ** 2
    k = np.linspace(0.02, 0.3, len(t)) if up else np.linspace(0.3, 0.02, len(t))
    y = np.empty_like(n)
    acc = 0.0
    for i in range(len(n)):
        acc += k[i] * (n[i] - acc)
        y[i] = acc
    place(y * shape, at - d * 0.6, 0.9)


def midi(m):
    return 440 * 2 ** ((m - 69) / 12)


# ---- 0 to 2.4: drone, heartbeat, rumble ----
t = t_arr(2.6)
drone = (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.4 * t)) * env(len(t), 0.4, 0.3)
place(drone, 0, 0.18)
for b in (0.25, 0.5, 1.05, 1.3):
    place(kick(0.3, 90, 40), b, 0.55)
rum = lowpass(rng.standard_normal(int(SR * 1.3)), 0.02)
rum *= np.linspace(0, 1, len(rum)) ** 1.5
place(rum, 1.15, 5.0)
place(kick(0.6, 120, 30), 1.27, 0.7)  # hit as his eyes go wide

# ---- 2.4 to 12.95: the chase ----
bpm = 150
beat = 60 / bpm
start = 2.4
end_chase = 11.9
n_beats = int((end_chase - start) / beat)
bass_notes = [40, 40, 43, 40, 38, 38, 41, 38]  # E minor-ish riff
for i in range(n_beats):
    at = start + i * beat
    place(kick(), at, 0.75)
    if i % 2 == 1:
        place(snare(), at, 0.42, -0.1)
    for h in (0, 0.5):
        place(hat(), at + h * beat, 0.18, 0.25)
    if i % 4 == 3:
        place(hat(0.12), at + 0.75 * beat, 0.12, 0.25)
    m = bass_notes[(i // 2) % len(bass_notes)]
    b = tone(midi(m), beat * 0.9, "saw", 0.005, 0.05)
    place(lowpass(b, 0.08), at, 0.32)
# rising siren lead over the chase
t = t_arr(end_chase - start)
f = 440 + 120 * np.sin(2 * np.pi * 1.25 * t) + 140 * (t / t[-1])
lead = np.sin(2 * np.pi * np.cumsum(f) / SR)
lead = np.sign(lead) * np.abs(lead) ** 0.6
lead *= env(len(t), 0.6, 0.2) * np.linspace(0.4, 1, len(t))
place(lowpass(lead, 0.12), start, 0.08, -0.2)
# crowd roar: filtered noise that swells
roar = lowpass(rng.standard_normal(int(SR * (end_chase - start + 1))), 0.05)
roar *= np.linspace(0.3, 1, len(roar)) * env(len(roar), 0.5, 0.6)
place(roar, start, 1.4)
whoosh(2.4)
whoosh(9.0)
for at in (3.4, 4.6, 5.8, 7.0, 8.1):  # phone notifications
    ping(at)
for at in (3.2, 3.7, 4.3, 4.9, 5.4, 5.9, 6.5, 7.0, 7.5, 8.0):  # each "ask" pops
    place(tone(midi(84 + rng.integers(0, 5)), 0.08, "tri", 0.002, 0.06), at, 0.07, rng.uniform(-0.6, 0.6))
# the jump: a quick rising blip
t = t_arr(0.35)
place(np.sin(2 * np.pi * np.cumsum(300 + 900 * t / 0.35) / SR) * env(len(t), 0.005, 0.1), 9.5, 0.18)
# the trip: thud
place(kick(0.5, 110, 35), 11.88, 1.0)
place(lowpass(rng.standard_normal(int(SR * 0.4)), 0.1) * np.exp(-t_arr(0.4) * 10), 11.88, 2.0)

# ---- 12.95: record scratch, then quiet ----
t = t_arr(0.45)
f = 900 * np.exp(-t * 7) + 80
sc = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + rng.standard_normal(len(t)) * 0.4
sc = lowpass(sc, 0.25) * env(len(t), 0.003, 0.15)
place(sc, 12.95, 0.9)
# soft pad for the question
for m in (52, 59, 64, 67):  # E minor add
    place(lowpass(tone(midi(m), 2.3, "saw", 0.6, 0.8), 0.03), 13.45, 0.08)

# ---- 15.6: KlarityOps, calm groove ----
for k, m in enumerate((72, 76, 79, 84)):  # C major chime
    t = t_arr(1.6)
    place(np.sin(2 * np.pi * midi(m) * t) * np.exp(-t * 3), 15.6 + k * 0.06, 0.16)
bpm2 = 96
b2 = 60 / bpm2
chords = [(48, 55, 64, 67), (45, 52, 60, 64), (41, 48, 57, 64), (43, 50, 59, 62)]  # C Am F G
n2 = int((20.8 - 15.6) / b2)
for i in range(n2):
    at = 15.6 + i * b2
    if i % 2 == 0:
        place(kick(0.3, 110, 45), at, 0.45)
    else:
        place(snare(0.15), at, 0.15)
    place(hat(), at + b2 / 2, 0.1, 0.3)
    if i % 4 == 0:
        ch = chords[(i // 4) % 4]
        for m in ch[1:]:
            place(lowpass(tone(midi(m), b2 * 4, "tri", 0.05, 0.6), 0.2), at, 0.07, rng.uniform(-0.4, 0.4))
        place(tone(midi(ch[0] - 12 + 12), b2 * 3.6, "sine", 0.01, 0.4), at, 0.25)
# "done" ticks as cards check off
for i in range(4):
    for j in range(3):
        at = 15.6 + 1.7 + i * 0.25 + j * 0.3
        place(tone(midi(88 + j * 2), 0.09, "sine", 0.002, 0.07), at, 0.12, -0.5 + i * 0.33)
# scorecard sparkle
for k in range(4):
    place(tone(midi(91 + k * 2), 0.2, "sine", 0.002, 0.15), 15.6 + 3.6 + k * 0.12, 0.1)

# ---- 20.8: end card ----
whoosh(20.8, 0.4, False)
for m in (48, 55, 60, 64, 67, 72):
    place(lowpass(tone(midi(m), 3.6, "tri", 0.02, 2.2), 0.25), 20.85, 0.11)
place(kick(0.5, 100, 40), 20.85, 0.6)
t = t_arr(1.2)
place(np.sin(2 * np.pi * midi(84) * t) * np.exp(-t * 4), 22.25, 0.12)  # button pops in

# ---- master ----
mix = np.stack([L, R], axis=1)
fade = int(0.6 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix = np.tanh(mix * 1.4) / np.tanh(1.4)
mix /= np.max(np.abs(mix)) + 1e-9
mix *= 0.89
pcm = (mix * 32767).astype(np.int16)
with wave.open(__file__.replace("audio.py", "audio.wav"), "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("wrote audio.wav")
