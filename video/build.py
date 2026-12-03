#!/usr/bin/env python3
"""KlarityOps intro video build.

Reads raw/clipA.mov + raw/clipB.mov, writes final_16x9.mp4 (1920x1080).
The speaker is cut out of the original room and placed on an office background.
Everything about the edit lives in EDL below: to drop in a pickup, add the new
clip to SRC, add a "clip" entry (on camera) or a "card" entry with vo=... (voice
over a branded card) to EDL, and re-run.

    python3 build.py

Needs: ffmpeg (libass, libx264), python: pillow numpy soundfile pyloudnorm
opencv-python-headless onnxruntime fonttools brotli.
"""
import json, subprocess, sys
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
WORK = ROOT / "work"
FONTS = WORK / "fonts"
FPS = 30
SR = 48000
SPF = SR // FPS  # audio samples per video frame

NAVY, BLUE, YELLOW, WHITE = "#0A1A3F", "#2F5BFF", "#FFE14D", "#FFFFFF"

# Source clips. rotate: the phone recorded sideways, so turn 90 degrees clockwise.
# grade: light subject-only correction before she is placed on the new background
#        (gain per RGB channel pulls the tungsten cast back, then mild contrast).
# matte: source frame range that needs cutting out (None = whole clip).
SRC = {
    "A": dict(file="raw/clipA.mov", rotate="transpose=1", matte=None,
              grade=dict(gain=(0.975, 1.0, 1.07), contrast=1.06, lift=0.000)),
    "B": dict(file="raw/clipB.mov", rotate="transpose=1", matte=(195, 455),
              grade=dict(gain=(0.975, 1.0, 1.07), contrast=1.06, lift=0.012)),
}

# Replacement background: stock office photo (Unsplash licence, free for commercial use),
# fitted over the 1280x720 source frame, then softened like a shallow depth of field.
BG = dict(url="https://images.unsplash.com/photo-1497366754035-f200968a6e72?w=2400&q=85&fm=jpg&fit=max",
          zoom=1.05, x=0.50, y=0.10, blur=5.0, gain=0.96)
MATTE_MODEL = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50_fp32.onnx"

# Edit decision list, in final order. Times are source seconds.
#   clip: on camera. t0/t1 = picture in/out (snapped to frames). zoom = punch-in.
#         caps = caption chunks (source time the chunk appears, text); *word* = yellow.
#   card / endcard: branded card. vo = voice from a source clip played over it
#         (a0/a1 = audio in/out, at = seconds into the card where it starts).
EDL = [
    dict(kind="clip", line=0, src="A", t0=0.85, t1=4.65, zoom=1.00, cap_end=4.55, caps=[
        (0.85, "This is exactly why"), (1.94, "you're still"), (2.36, "*stuck running*"),
        (2.90, "your business"), (3.40, "instead of"), (3.96, "growing it.")]),
    dict(kind="clip", line=1, src="A", t0=4.83, t1=8.57, zoom=1.15, cap_end=8.47, caps=[
        (4.83, "You've hit *10 million,*"), (5.90, "your team is"), (6.56, "getting bigger,"),
        (7.22, "and your sales"), (7.80, "are going up.")]),
    dict(kind="clip", line=2, src="A", t0=8.69, t1=11.37, zoom=1.25, cap_end=11.27, caps=[
        (8.69, "So why is"), (9.62, "every decision"), (10.12, "still waiting"), (10.66, "on *you?*")]),
    # line 3 (the "I'm ..." intro) is cut
    dict(kind="clip", line=4, src="B", t0=7.08, t1=11.06, zoom=1.00, cap_end=11.00, caps=[
        (7.08, "And honestly,"), (7.96, "it's the *same storyline*"), (9.40, "every single time.")]),
    dict(kind="clip", line=5, src="A", t0=11.37, t1=13.90, zoom=1.15, cap_end=13.80, caps=[
        (11.37, "Launches, approvals,"), (12.68, "quick questions.")]),
    dict(kind="clip", line=6, src="B", t0=11.24, t1=14.92, zoom=1.00, cap_end=14.85, caps=[
        (11.24, "So your business"), (12.36, "can only move"), (13.42, "*as fast*"), (14.02, "*as you can.*")]),
    # lines 7-9 are not recorded: left out until there is voice for them (see pickups.txt)
    # close: the recorded "Hop on and book a call with KlarityOps" as voiceover on the end card
    dict(kind="endcard", dur=4.5, head="Book a *free~20-min~call*", url="klarityops.com",
         vo=dict(src="B", a0=15.43, a1=18.50, at=0.25)),
]

FORMATS = {
    # base_w: crop width at zoom 1.0. floor: lowest usable source row (below it the laptop
    # lid hid her, so the cut-out stops there). face_y: face centre in the crop, from the top.
    "16x9": dict(W=1920, H=1080, base_w=1096, floor=618, face_y=0.42, cap_y=0.800, cap_size=78, cap_outline=7),
}


def run(cmd, **kw):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"FAILED: {' '.join(str(c) for c in cmd)[:400]}\n{r.stderr[-3000:]}")
    return r


def fr(t):
    return int(round(t * FPS))


# ---------------------------------------------------------------- prep
def prep_fonts():
    FONTS.mkdir(parents=True, exist_ok=True)
    (FONTS / "ass").mkdir(exist_ok=True)
    from fontTools.ttLib import TTFont
    for n in ("CabinetGrotesk-800", "Satoshi-700"):
        out = FONTS / f"{n}.ttf"
        if not out.exists():
            f = TTFont(REPO / "assets/fonts" / f"{n}.woff2"); f.flavor = None; f.save(out)
    dst = FONTS / "ass/CabinetGrotesk-800.ttf"
    if not dst.exists():
        dst.write_bytes((FONTS / "CabinetGrotesk-800.ttf").read_bytes())


def prep_sources():
    """Upright, constant 30 fps lossless picture + cleaned 48 kHz voice per clip."""
    for k, s in SRC.items():
        up = WORK / f"up{k}.mp4"
        if not up.exists():
            run(["ffmpeg", "-y", "-v", "error", "-i", ROOT / s["file"], "-vf", f"{s['rotate']},fps={FPS}",
                 "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-an", up])
        # Step 5a: 80 Hz high-pass + light FFT noise reduction on the whole clip
        run(["ffmpeg", "-y", "-v", "error", "-i", ROOT / s["file"], "-ac", "1", "-ar", SR,
             "-af", "highpass=f=80:poles=2,afftdn=nr=8:nf=-52:tn=0", WORK / f"voice{k}.wav"])


def face_tracks():
    """Face centre per sampled frame (position only, used to centre the crop)."""
    p = WORK / "faces.json"
    if p.exists():
        return json.loads(p.read_text())
    import cv2
    det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    res = {}
    for k in SRC:
        cap = cv2.VideoCapture(str(WORK / f"up{k}.mp4")); i = 0; rows = []
        while True:
            ok, f = cap.read()
            if not ok:
                break
            if i % 3 == 0:
                fs = det.detectMultiScale(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), 1.1, 6, minSize=(120, 120))
                if len(fs):
                    x, y, w, h = [int(v) for v in max(fs, key=lambda r: r[2] * r[3])]
                    rows.append([i / FPS, x + w / 2, y + h / 2, w, h])
            i += 1
        res[k] = rows
    p.write_text(json.dumps(res))
    return res


# ---------------------------------------------------------------- background replacement
def fetch(url, path):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        run(["curl", "-sS", "-L", "--fail", "-m", "600", "-o", path, url])
    return path


def office_plate():
    """The office photo fitted to the 1280x720 source frame and softened (float RGB 0-1)."""
    import cv2
    im = cv2.imread(str(fetch(BG["url"], WORK / "bg/office.jpg")))
    sc = max(1280 / im.shape[1], 720 / im.shape[0]) * BG["zoom"]
    im = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    x = int((im.shape[1] - 1280) * BG["x"]); y = int((im.shape[0] - 720) * BG["y"])
    im = cv2.GaussianBlur(im[y:y + 720, x:x + 1280], (0, 0), BG["blur"])
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32) / 255 * BG["gain"]


def pipe_writer(path, pix):
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", pix, "-s", "1280x720",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264rgb" if pix == "rgb24" else "libx264",
                             "-qp", "0", "-preset", "ultrafast", str(path)], stdin=subprocess.PIPE)


def matte_sources():
    """Cut the speaker out of every needed frame (Robust Video Matting), cached in work/."""
    import cv2, onnxruntime as ort
    sess = None
    for k, s in SRC.items():
        fg_p, a_p = WORK / f"fg{k}.mkv", WORK / f"alpha{k}.mkv"
        if fg_p.exists() and a_p.exists():
            continue
        if sess is None:
            so = ort.SessionOptions(); so.log_severity_level = 3
            sess = ort.InferenceSession(str(fetch(MATTE_MODEL, WORK / "models/rvm_resnet50_fp32.onnx")), so,
                                        providers=["CPUExecutionProvider"])
        cap = cv2.VideoCapture(str(WORK / f"up{k}.mp4"))
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        lo, hi = s["matte"] or (0, n)
        fgw, aw = pipe_writer(fg_p, "rgb24"), pipe_writer(a_p, "gray")
        rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4
        blank = np.zeros((720, 1280, 3), np.uint8)
        for i in range(n):
            ok, f = cap.read()
            if not ok:
                break
            if not lo <= i < hi:  # keep frame numbering, skip the work
                fgw.stdin.write(blank.tobytes()); aw.stdin.write(blank[..., 0].tobytes()); continue
            src = cv2.cvtColor(f, cv2.COLOR_BGR2RGB).astype(np.float32).transpose(2, 0, 1)[None] / 255
            fgr, pha, *rec = sess.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3],
                                             "downsample_ratio": np.array([0.375], np.float32)})
            fgw.stdin.write((fgr[0].transpose(1, 2, 0) * 255).clip(0, 255).astype(np.uint8).tobytes())
            aw.stdin.write((pha[0, 0] * 255).clip(0, 255).astype(np.uint8).tobytes())
        for w in (fgw, aw):
            w.stdin.close(); w.wait()


def composite_sources():
    """Graded speaker over the office plate -> work/comp{A,B}.mp4 (lossless, 1280x720)."""
    import cv2
    plate = office_plate()
    for k, s in SRC.items():
        fg, al = cv2.VideoCapture(str(WORK / f"fg{k}.mkv")), cv2.VideoCapture(str(WORK / f"alpha{k}.mkv"))
        out = pipe_writer(WORK / f"comp{k}.mp4", "rgb24")
        g = s["grade"]; gain = np.array(g["gain"], np.float32)
        while True:
            ok, f = fg.read(); ok2, a = al.read()
            if not (ok and ok2):
                break
            f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
            f = ((f * gain - 0.5) * g["contrast"] + 0.5 + g["lift"]).clip(0, 1)
            a = a[..., 0].astype(np.float32) / 255
            a = cv2.GaussianBlur(((a - 0.06) / 0.90).clip(0, 1), (0, 0), 0.7)[..., None]  # pull the edge in a touch
            out.stdin.write(((f * a + plate * (1 - a)) * 255 + 0.5).astype(np.uint8).tobytes())
        out.stdin.close(); out.wait()


# ---------------------------------------------------------------- cards
def font(name, size):
    return ImageFont.truetype(str(FONTS / f"{name}.ttf"), size)


def parse_markup(text):
    """'a *b c* d' -> [(word, highlighted)]; '~' is a space that never wraps."""
    out, hl = [], False
    for tok in text.split():
        start = tok.startswith("*")
        if start:
            hl = True; tok = tok[1:]
        end = tok.endswith("*")
        if end:
            tok = tok[:-1]
        out.append((tok.replace('~', ' '), hl))
        if end:
            hl = False
    return out


def wrap(words, fnt, max_w, draw):
    space = draw.textlength(" ", font=fnt)
    lines, cur, cur_w = [], [], 0
    for w, hl in words:
        ww = draw.textlength(w, font=fnt)
        if cur and cur_w + space + ww > max_w:
            lines.append(cur); cur, cur_w = [], 0
        cur_w += (space if cur else 0) + ww
        cur.append((w, hl, ww))
    lines.append(cur)
    return lines, space


def draw_lines(draw, lines, space, fnt, cx, top, line_h):
    for i, ln in enumerate(lines):
        total = sum(w[2] for w in ln) + space * (len(ln) - 1)
        x = cx - total / 2
        for w, hl, ww in ln:
            draw.text((x, top + i * line_h), w, font=fnt, fill=YELLOW if hl else WHITE)
            x += ww + space


def card_bg(W, H):
    im = Image.new("RGB", (W, H), NAVY)
    glow = Image.new("RGB", (W, H), NAVY)
    g = ImageDraw.Draw(glow)
    r = int(max(W, H) * 0.42)
    g.ellipse([W - r, H - int(r * 0.9), W + r, H + int(r * 1.1)], fill="#17338F")
    g.ellipse([-r, -int(r * 1.2), int(r * 0.6), int(r * 0.4)], fill="#11276B")
    return Image.blend(im, glow.filter(ImageFilter.GaussianBlur(max(W, H) // 7)), 0.75)


def paste_logo(im, width, cx, y):
    logo = Image.open(REPO / "assets/brand/klarityops-logo-white.png").convert("RGBA")
    h = int(logo.height * width / logo.width)
    logo = logo.resize((width, h), Image.LANCZOS)
    im.paste(logo, (int(cx - width / 2), int(y)), logo)
    return h


def render_card(seg, fmt, path):
    F = FORMATS[fmt]; W, H = F["W"], F["H"]
    tall = H > W
    im = card_bg(W, H); d = ImageDraw.Draw(im)
    if seg["kind"] == "card":
        size = 96 if tall else 100
        fnt = font("CabinetGrotesk-800", size)
        lines, space = wrap(parse_markup(seg["text"]), fnt, W * (0.80 if tall else 0.72), d)
        line_h = int(size * 1.14)
        block = line_h * len(lines)
        cy = H * (0.44 if tall else 0.48)
        top = cy - block / 2
        d.rounded_rectangle([W / 2 - 44, top - 64, W / 2 + 44, top - 52], radius=6, fill=YELLOW)
        draw_lines(d, lines, space, fnt, W / 2, top, line_h)
        paste_logo(im, 300 if tall else 280, W / 2, H * (0.74 if tall else 0.86))
    else:  # end card
        size = 124 if tall else 132
        fnt = font("CabinetGrotesk-800", size)
        lines, space = wrap(parse_markup(seg["head"]), fnt, W * (0.84 if tall else 0.80), d)
        line_h = int(size * 1.10)
        block = line_h * len(lines)
        logo_w = 440 if tall else 420
        logo_h = int(336 * logo_w / 1258)
        ufnt = font("Satoshi-700", 58 if tall else 56)
        uw = d.textlength(seg["url"], font=ufnt)
        pill_w, pill_h = uw + 110, 118
        gap1, gap2 = 84, 70
        total = logo_h + gap1 + block + gap2 + pill_h
        top = H * (0.45 if tall else 0.50) - total / 2
        paste_logo(im, logo_w, W / 2, top)
        ty = top + logo_h + gap1
        draw_lines(d, lines, space, fnt, W / 2, ty, line_h)
        py = ty + block + gap2
        d.rounded_rectangle([W / 2 - pill_w / 2, py, W / 2 + pill_w / 2, py + pill_h], radius=24, fill=BLUE)
        d.text((W / 2, py + pill_h / 2 - 4), seg["url"], font=ufnt, fill=WHITE, anchor="mm")
    im.save(path)


# ---------------------------------------------------------------- timeline
def build_timeline():
    """Snap every EDL entry to frames and place it on the output timeline."""
    tl, f = [], 0
    for i, seg in enumerate(EDL):
        s = dict(seg, idx=i, out_f=f)
        if seg["kind"] == "clip":
            s["f0"], s["f1"] = fr(seg["t0"]), fr(seg["t1"])
            s["n"] = s["f1"] - s["f0"]
        else:
            s["n"] = fr(seg["dur"])
        f += s["n"]
        tl.append(s)
    return tl, f


def crop_for(seg, fmt, faces):
    """Static crop for a clip: zoomed by seg['zoom'], centred on the median face position."""
    F = FORMATS[fmt]
    cw = int(round(F["base_w"] / seg["zoom"] / 2)) * 2
    ch = int(round(cw * F["H"] / F["W"] / 2)) * 2
    rows = np.array([r for r in faces[seg["src"]] if seg["t0"] <= r[0] <= seg["t1"]])
    cx, cy = np.median(rows[:, 1]), np.median(rows[:, 2])
    x = int(max(0, min(1280 - cw, round(cx - cw / 2))))
    y = int(max(0, min(F["floor"] - ch, round(cy - F["face_y"] * ch))))
    return cw, ch, x, y


# ---------------------------------------------------------------- captions
def ass_time(t):
    cs = int(round(t * 100))
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def write_ass(tl, fmt, path):
    F = FORMATS[fmt]; W, H = F["W"], F["H"]
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Cabinet Grotesk Extrabold,{F['cap_size']},&H00FFFFFF,&H00FFFFFF,&H00200E05,&H96000000,0,0,0,0,100,100,0,0,1,{F['cap_outline']},3,5,40,40,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for s in tl:
        if s["kind"] != "clip":
            continue
        base = s["out_f"] / FPS - s["f0"] / FPS  # source time -> output time
        seg_end = (s["out_f"] + s["n"]) / FPS
        for j, (t, text) in enumerate(s["caps"]):
            a = max(s["out_f"] / FPS, t + base)
            b = s["caps"][j + 1][0] + base if j + 1 < len(s["caps"]) else min(seg_end, s["cap_end"] + base)
            body = ""
            for w, hl in parse_markup(text):
                body += ("{\\c&H4DE1FF&}" if hl else "{\\c&HFFFFFF&}") + w + " "
            pop = "{\\pos(%d,%d)\\fscx86\\fscy86\\t(0,90,\\fscx100\\fscy100)}" % (W // 2, int(H * F["cap_y"]))
            ev.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Cap,,0,0,0,,{pop}{body.strip()}")
    Path(path).write_text(head + "\n".join(ev) + "\n")


# ---------------------------------------------------------------- audio
def build_audio(tl, total_f):
    import pyloudnorm as pyln
    meter = pyln.Meter(SR)
    voice = {}
    for k in SRC:  # level-match the two recordings before cutting between them
        y, _ = sf.read(WORK / f"voice{k}.wav")
        voice[k] = y * 10 ** ((-23.0 - meter.integrated_loudness(y)) / 20)
    mix = np.zeros(total_f * SPF + SR)
    fade = int(0.012 * SR)
    def place(src, a0, a1, at_sample):
        chunk = voice[src][a0:a1].copy()
        ramp = np.linspace(0, 1, fade)
        chunk[:fade] *= ramp; chunk[-fade:] *= ramp[::-1]
        mix[at_sample:at_sample + len(chunk)] += chunk

    for s in tl:
        if s["kind"] == "clip":
            place(s["src"], s["f0"] * SPF, s["f1"] * SPF, s["out_f"] * SPF)
        elif "vo" in s:
            v = s["vo"]
            place(v["src"], int(round(v["a0"] * SR)), int(round(v["a1"] * SR)),
                  s["out_f"] * SPF + int(round(v.get("at", 0) * SR)))
    mix = mix[: total_f * SPF]
    sf.write(WORK / "voice_cut.wav", mix, SR, subtype="PCM_24")

    # Step 5b: gentle compression, then (optional) music bed ducked under the voice
    comp = "acompressor=threshold=-26dB:ratio=2.5:attack=8:release=140:knee=6:makeup=1"
    dur = total_f / FPS
    music = ROOT / "music.mp3"
    pre = WORK / "premaster.wav"
    if music.exists():
        fc = (f"[0:a]{comp},asplit=2[v][key];"
              f"[1:a]aformat=channel_layouts=stereo,volume=-24dB,afade=t=in:d=0.6,afade=t=out:st={dur - 1.2:.2f}:d=1.2[m];"
              f"[m][key]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[duck];"
              f"[v]pan=stereo|c0=c0|c1=c0[vs];[vs][duck]amix=inputs=2:normalize=0:duration=first[out]")
        run(["ffmpeg", "-y", "-v", "error", "-i", WORK / "voice_cut.wav", "-stream_loop", "-1", "-i", music,
             "-filter_complex", fc, "-map", "[out]", "-t", f"{dur:.3f}", "-ar", SR, "-c:a", "pcm_s24le", pre])
    else:
        run(["ffmpeg", "-y", "-v", "error", "-i", WORK / "voice_cut.wav",
             "-af", f"{comp},pan=stereo|c0=c0|c1=c0", "-ar", SR, "-c:a", "pcm_s24le", pre])

    # Step 5c: two-pass loudness normalise to -14 LUFS, -1 dBTP ceiling
    tgt = "I=-14:TP=-1.2:LRA=11"
    r = run(["ffmpeg", "-v", "info", "-i", pre, "-af", f"loudnorm={tgt}:print_format=json", "-f", "null", "-"])
    m = json.loads(r.stderr[r.stderr.rindex("{"):])
    ln = (f"loudnorm={tgt}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run(["ffmpeg", "-y", "-v", "error", "-i", pre, "-af", f"{ln},alimiter=limit=-1.3dB:level=false:attack=3:release=60",
         "-ar", SR, "-c:a", "pcm_s24le", WORK / "master.wav"])
    return WORK / "master.wav"


# ---------------------------------------------------------------- render
def render(fmt, tl, total_f, faces, master):
    F = FORMATS[fmt]; W, H = F["W"], F["H"]
    ass = WORK / f"captions_{fmt}.ass"
    write_ass(tl, fmt, ass)
    inputs, chains, labels = [], [], []
    for n, s in enumerate(tl):
        dur = s["n"] / FPS
        if s["kind"] == "clip":
            inputs += ["-ss", f"{max(0, (s['f0'] - 0.25) / FPS):.4f}", "-t", f"{dur + 0.2:.4f}", "-i", WORK / f"comp{s['src']}.mp4"]
            cw, ch, x, y = crop_for(s, fmt, faces)
            # mild unsharp because the 720p source is upscaled
            chains.append(f"[{n}:v]setpts=PTS-STARTPTS,trim=end_frame={s['n']},crop={cw}:{ch}:{x}:{y},"
                          f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5:5:5:0,"
                          f"setsar=1,format=yuv420p[v{n}]")
        else:
            png = WORK / f"card_{fmt}_{s['idx']}.png"
            render_card(s, fmt, png)
            inputs += ["-loop", "1", "-framerate", FPS, "-t", f"{dur:.4f}", "-i", png]
            chains.append(f"[{n}:v]trim=end_frame={s['n']},fade=t=in:st=0:d=0.2:color=0x0A1A3F,"
                          f"setsar=1,format=yuv420p[v{n}]")
        labels.append(f"[v{n}]")
    a_idx = len(tl)
    fc = ";".join(chains) + ";" + "".join(labels) + f"concat=n={len(tl)}:v=1:a=0[cat];" \
        f"[cat]ass='{ass}':fontsdir='{FONTS / 'ass'}',format=yuv420p[vout]"
    out = ROOT / f"final_{fmt}.mp4"
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-i", master, "-filter_complex", fc,
         "-map", "[vout]", "-map", f"{a_idx}:a", "-r", FPS, "-frames:v", total_f,
         "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p",
         "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-c:a", "aac", "-b:a", "192k", "-ar", SR, "-shortest",
         "-map_metadata", "-1", "-movflags", "+faststart", out])  # -map_metadata -1 drops the phone's GPS tag
    return out


def main():
    WORK.mkdir(exist_ok=True)
    prep_fonts(); prep_sources()
    faces = face_tracks()
    matte_sources(); composite_sources()
    tl, total_f = build_timeline()
    master = build_audio(tl, total_f)
    for s in tl:
        what = f"{s['src']} {s['f0'] / FPS:6.2f}-{s['f1'] / FPS:6.2f} z{s['zoom']}" if s["kind"] == "clip" else s["kind"]
        print(f"  {s['out_f'] / FPS:6.2f}s  +{s['n'] / FPS:5.2f}s  line {s.get('line', '-'):>2}  {what}")
    print(f"  total {total_f / FPS:.2f}s")
    for fmt in FORMATS:
        print("wrote", render(fmt, tl, total_f, faces, master))


if __name__ == "__main__":
    main()
