# KlarityOps reel

A 19.5 second vertical (1080x1920, 60 fps) brand reel, built in code.

- `klarityops-reel.mp4`: the finished video with sound.
- `klarityops-reel.html`: the animation. Open it through a local server to preview it with sound. Every frame is worked out from the time, so the browser preview and the MP4 match exactly.
- `make_audio.py`: the soundtrack and sound effects. They are all synthesised: 120 BPM, Gmaj9, Em9, Cmaj9, D6/9, bass drop at 8.5 s.
- `render.js`: turns the HTML into the MP4.
- `shots/`: screenshots of klarityops.com used in the reel.

## Re-render

```bash
python3 -m http.server 8765          # from the repo root, keep running
python3 promo/make_audio.py          # writes promo/klarityops-reel-audio.wav
node promo/render.js 60              # writes promo/klarityops-reel.mp4
```

Preview: http://localhost:8765/promo/klarityops-reel.html, or add `?t=13.5` to stop on one moment.

## Timeline

| Time | Scene |
|---|---|
| 0.0 | "It's time" with waving hands (blue) |
| 1.5 | "for" with ribbons drawing on (white) |
| 3.0 | "more" circle wipe (yellow) |
| 4.5 | "klarity", then "ops" slides in to make the logo, with doodles (navy) |
| 6.0 | Logo in a frame, zoom through |
| 6.5 | Bouncing logo letters with sparkles |
| 8.5 | Bass drop: collage of klarityops.com pages in 3D, then the long homepage scrolls |
| 11.5 | "klarityops.com" typed into a browser, with the site behind |
| 13.0 | A blurry "klarity" brushed sharp in three strokes |
| 15.0 | Values grid |
| 16.0 | Wall of moving type |
| 17.0 | End card: headline, K on a parachute, klarityops.com |
