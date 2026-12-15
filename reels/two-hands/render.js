// Renders reel.html to an MP4, frame by frame.
//   node render.js                 -> two-hands.mp4 (video, plus audio.wav if present)
//   node render.js --stills 1,3,5  -> PNG stills of those seconds into ./stills
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

const FPS = 30;
const dir = __dirname;
const args = process.argv.slice(2);
const stillsArg = args.indexOf('--stills');

(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(dir, 'reel.html'));
  await page.evaluate(() => window.ready);
  const grab = async t => {
    const url = await page.evaluate(t => { window.renderFrame(t); return document.getElementById('c').toDataURL('image/png'); }, t);
    return Buffer.from(url.split(',')[1], 'base64');
  };

  if (stillsArg >= 0) {
    const out = path.join(dir, 'stills'); fs.mkdirSync(out, { recursive: true });
    for (const s of args[stillsArg + 1].split(',').map(Number)) fs.writeFileSync(path.join(out, `t${s.toFixed(2)}.png`), await grab(s));
    await browser.close(); return;
  }

  const ev = await page.evaluate(() => window.events ? window.events() : null);
  if (ev) fs.writeFileSync(path.join(dir, 'events.json'), JSON.stringify(ev));
  const dur = await page.evaluate(() => window.DUR);
  const frames = Math.round(dur * FPS);
  const silent = path.join(dir, 'video-only.mp4');
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'slow', '-crf', '18', '-movflags', '+faststart', silent], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < frames; i++) {
    const buf = await grab(i / FPS);
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 60 === 0) process.stdout.write(`frame ${i}/${frames}\n`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();

  const wav = path.join(dir, 'audio.wav'), final = path.join(dir, 'two-hands.mp4');
  if (fs.existsSync(wav)) {
    await new Promise(r => spawn('ffmpeg', ['-y', '-v', 'error', '-i', silent, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', final], { stdio: 'inherit' }).on('close', r));
    fs.unlinkSync(silent);
  } else fs.renameSync(silent, final);
  console.log('wrote', final);
})();
