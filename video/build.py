#!/usr/bin/env python3
"""KlarityOps intro video build.

Reads raw/clipA.mov + raw/clipB.mov, writes final_16x9.mp4 + final_9x16.mp4.
Everything about the edit lives in EDL below: to drop in a pickup, add the new
clip to SRC, replace the matching "card" entry with a "clip" entry, and re-run.

    python3 build.py            # both formats
    python3 build.py 16x9       # one format

Needs: ffmpeg (libass, libx264), python: pillow numpy soundfile pyloudnorm
opencv-python-headless fonttools brotli.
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
# eq: light per-clip colour correction (footage is already warm tungsten).
SRC = {
    "A": dict(file="raw/clipA.mov", rotate="transpose=1",
              eq="eq=contrast=1.06:brightness=0.005:saturation=1.05:gamma=1.00"),
    "B": dict(file="raw/clipB.mov", rotate="transpose=1",
              eq="eq=contrast=1.06:brightness=0.010:saturation=1.05:gamma=1.03"),
}

# Edit decision list, in final order. Times are source seconds.
#   clip: t0/t1 = picture in/out (snapped to frames). a0 = audio in if the voice should
#         start a hair after the picture; a1 = audio out if it runs on under the next shot. zoom = punch-in (1.0 / 1.15 / 1.25).
#         caps = caption chunks (source time the chunk appears, text); *word* = yellow.
#   card: on-screen text for a line that was not recorded.
EDL = [
    dict(kind="clip", line=0, src="A", t0=0.85, t1=4.65, zoom=1.00, cap_end=4.55, caps=[
        (0.85, "This is exactly why"), (1.94, "you're still"), (2.36, "*stuck running*"),
        (2.90, "your business"), (3.40, "instead of"), (3.96, "growing it.")]),
    dict(kind="clip", line=1, src="A", t0=4.83, t1=8.57, zoom=1.15, cap_end=8.47, caps=[
        (4.83, "You've hit *10 million,*"), (5.90, "your team is"), (6.56, "getting bigger,"),
        (7.22, "and your sales"), (7.80, "are going up.")]),
    dict(kind="clip", line=2, src="A", t0=8.69, t1=11.37, zoom=1.25, cap_end=11.27, caps=[
        (8.69, "So why is"), (9.62, "every decision"), (10.12, "still waiting"), (10.66, "on *you?*")]),
    dict(kind="clip", line=3, src="B", t0=2.19, t1=7.08, zoom=1.00, cap_end=6.98, caps=[
        (2.19, "I'm Amna,"), (3.06, "and I've spent"), (3.98, "the last *6 years*"),
        (5.02, "fixing ops"), (5.80, "for DTC brands.")]),
    dict(kind="clip", line=4, src="B", t0=7.08, t1=11.06, zoom=1.15, cap_end=11.00, caps=[
        (7.08, "And honestly,"), (7.96, "it's the *same storyline*"), (9.40, "every single time.")]),
    dict(kind="clip", line=5, src="A", t0=11.37, t1=13.90, zoom=1.00, cap_end=13.80, caps=[
        (11.37, "Launches, approvals,"), (12.68, "quick questions.")]),
    dict(kind="clip", line=6, src="B", t0=11.24, t1=14.92, zoom=1.15, cap_end=14.85, caps=[
        (11.24, "So your business"), (12.36, "can only move"), (13.42, "*as fast*"), (14.02, "*as you can.*")]),
    # line 7 not recorded: skipped (see pickups.txt)
    dict(kind="card", line=8, dur=2.3, text="That's what we fix at *KlarityOps.*"),
    dict(kind="card", line=8, dur=3.0, text="We set up one system where your team and AI handle the day-to-day, *not~you.*"),
    dict(kind="card", line=9, dur=2.6, text="Our goal is to give you *20~hours* of your week back."),
    dict(kind="card", line=9, dur=3.0, text="If you don't get *at~least~10,* we keep going till you do."),
    # line 10 stand-in: she leans right into the lens while saying it, so the crop follows
    # her face and the punch-in is kept to 115% (her lean does the rest). Picture cuts to the
    # end card at 17.70, just before she reaches for the phone; "...KlarityOps" finishes under it.
    dict(kind="clip", line=10, src="B", t0=15.40, t1=17.70, a0=15.43, a1=18.56, zoom=1.15, zoom_9x16=1.00,
         track=True, cap_end=17.70, caps=[
        (15.40, "Hop on and"), (16.54, "book a call"), (17.22, "with *KlarityOps.*")]),
    dict(kind="endcard", dur=2.6, head="Book a *free~20-min~call*", url="klarityops.com"),
]

FORMATS = {
    # base_w: crop width at zoom 1.0 (a touch under full frame so the face can be centred)
    # face_y: where the face centre sits in the crop (fraction from top)
    "16x9": dict(W=1920, H=1080, base_w=1230, face_y=0.40, cap_y=0.800, cap_size=78, cap_outline=7),
    "9x16": dict(W=1080, H=1920, base_w=405, face_y=0.365, cap_y=0.655, cap_size=92, cap_outline=8),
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
        elif seg["kind"] == "card":
            s["n"] = fr(seg["dur"])
        else:  # end card: starts under the tail of the previous clip's voice
            prev = tl[-1]
            tail = max(0.0, prev.get("a1", prev["t1"]) - prev["f1"] / FPS) if prev["kind"] == "clip" else 0.0
            s["n"] = fr(tail + seg["dur"])
        f += s["n"]
        tl.append(s)
    return tl, f


def crop_for(seg, fmt, faces):
    F = FORMATS[fmt]
    z = seg.get(f"zoom_{fmt}", seg["zoom"])
    cw = int(round(F["base_w"] / z / 2)) * 2
    ch = int(round(cw * F["H"] / F["W"] / 2)) * 2
    ch = min(ch, 720)
    rows = np.array([r for r in faces[seg["src"]] if seg["t0"] <= r[0] <= seg["t1"]])
    clampx = lambda v: f"max(0,min({1280 - cw},{v}))"
    clampy = lambda v: f"max(0,min({720 - ch},{v}))"
    if seg.get("track") and len(rows) > 6:
        # smooth cubic path through the detected face centres, time local to the segment
        t = rows[:, 0] - seg["f0"] / FPS
        tmax = float(t.max())
        px, py = np.polyfit(t, rows[:, 1], 3), np.polyfit(t, rows[:, 2], 3)
        poly = lambda p: "(" + "+".join(f"({c:.5f})*pow(T,{3 - i})" for i, c in enumerate(p)) + ")"
        T = f"min(t,{tmax:.3f})"
        x = clampx(f"{poly(px)}-{cw / 2}").replace("T", T)
        y = clampy(f"{poly(py)}-{F['face_y'] * ch:.1f}").replace("T", T)
        return cw, ch, f"'{x}'", f"'{y}'"
    cx, cy = np.median(rows[:, 1]), np.median(rows[:, 2])
    x = int(max(0, min(1280 - cw, round(cx - cw / 2))))
    y = int(max(0, min(720 - ch, round(cy - F["face_y"] * ch))))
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
    for s in tl:
        if s["kind"] != "clip":
            continue
        a0 = int(round(s["a0"] * SR)) if "a0" in s else s["f0"] * SPF
        a1 = int(round(s["a1"] * SR)) if "a1" in s else s["f1"] * SPF
        chunk = voice[s["src"]][a0:a1].copy()
        ramp = np.linspace(0, 1, fade)
        chunk[:fade] *= ramp; chunk[-fade:] *= ramp[::-1]
        o = s["out_f"] * SPF + (a0 - s["f0"] * SPF)
        mix[o:o + len(chunk)] += chunk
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
            inputs += ["-ss", f"{max(0, (s['f0'] - 0.25) / FPS):.4f}", "-t", f"{dur + 0.2:.4f}", "-i", WORK / f"up{s['src']}.mp4"]
            cw, ch, x, y = crop_for(s, fmt, faces)
            # Step 7 look: light eq per clip; mild unsharp because 720p source is upscaled
            chains.append(f"[{n}:v]setpts=PTS-STARTPTS,trim=end_frame={s['n']},crop={cw}:{ch}:{x}:{y},"
                          f"scale={W}:{H}:flags=lanczos,{SRC[s['src']]['eq']},unsharp=5:5:0.5:5:5:0,"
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
    tl, total_f = build_timeline()
    master = build_audio(tl, total_f)
    for s in tl:
        what = f"{s['src']} {s['f0'] / FPS:6.2f}-{s['f1'] / FPS:6.2f} z{s['zoom']}" if s["kind"] == "clip" else s["kind"]
        print(f"  {s['out_f'] / FPS:6.2f}s  +{s['n'] / FPS:5.2f}s  line {s.get('line', '-'):>2}  {what}")
    print(f"  total {total_f / FPS:.2f}s")
    for fmt in (sys.argv[1:] or list(FORMATS)):
        print("wrote", render(fmt, tl, total_f, faces, master))


if __name__ == "__main__":
    main()
