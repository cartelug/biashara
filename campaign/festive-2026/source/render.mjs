// node render.mjs stills|print|video [filter]   (needs Playwright's Chromium and ffmpeg)
import { createRequire } from 'node:module'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const here = path.dirname(fileURLToPath(import.meta.url)), root = path.join(here, '..');
const [mode = 'stills', filter = ''] = process.argv.slice(2), FPS = 30;
const mime = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.png': 'image/png', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(here, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': mime[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0);
const base = `http://localhost:${srv.address().port}/studio.html`;
const B = { b: 'biashara', c: 'caretaker' }, O = { xmas: '1-christmas', box: '2-boxing-day', ny: '3-new-year' };
const SIZE = { post: [1080, 1350], square: [1080, 1080], story: [1080, 1920], wide: [1920, 1080] };
const br = await chromium.launch();
const open = async (qs, vp) => { const p = await br.newPage({ viewport: { width: vp[0], height: vp[1] } }); p.on('pageerror', e => console.error(qs, e.message)); await p.goto(`${base}?${qs}`); await p.waitForFunction(() => window.READY, null, { timeout: 60000 }); return p; };
const jobs = [];
for (const b in B) for (const o in O) {
  const dir = path.join(root, B[b], O[o]); const name = (f) => `${B[b]}-${O[o].slice(2)}-${f}`;
  const add = (f, fn) => { if (`${b}-${o}-${f}`.includes(filter)) { fs.mkdirSync(dir, { recursive: true }); jobs.push(fn); } };
  if (mode === 'stills') for (const f in SIZE) add(f, async () => { const p = await open(`brand=${b}&occ=${o}&fmt=${f}`, SIZE[f]); await p.screenshot({ path: path.join(dir, name(f) + '.png') }); await p.close(); });
  if (mode === 'print') for (const f of ['a4', 'flyer']) add(f, async () => { const p = await open(`brand=${b}&occ=${o}&fmt=${f}`, f === 'a4' ? [817, 1146] : [583, 817]);
    await p.pdf({ path: path.join(dir, name(f === 'a4' ? 'poster-A4-print' : 'flyer-A5-print') + '.pdf'), printBackground: true, preferCSSPageSize: true }); await p.close(); });
  if (mode === 'video' || mode === 'strip') for (const f of ['story', 'square']) add(f, async () => {
    const p = await open(`brand=${b}&occ=${o}&fmt=${f}&video=1`, SIZE[f]), D = await p.evaluate(() => window.DURATION);
    if (mode === 'strip') { for (const [i, t] of [.5, 1.3, 2, 4, 4.4, D - 6, D - 4, D - 3.4, D - .3].entries()) { await p.evaluate(t => window.seek(t), t); await p.screenshot({ path: path.join(process.env.STRIP, `${b}-${o}-${f}-${i}.jpg`), quality: 70, type: 'jpeg' }); } await p.close(); return; }
    const wav = path.join(here, 'audio', `${b}-${o}.wav`), out = path.join(dir, name(f === 'story' ? 'video-9x16' : 'video-1x1') + '.mp4');
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', FPS, '-c:v', 'mjpeg', '-i', '-', '-i', wav, '-map', '0:v', '-map', '1:a', '-vf', 'scale=in_range=pc:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-af', 'loudnorm=I=-14:TP=-1.5', '-ar', '48000', '-c:a', 'aac', '-b:a', '160k', '-t', D, '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = 0; i < D * FPS; i++) { await p.evaluate(t => window.seek(t), i / FPS); const s = await p.screenshot({ type: 'jpeg', quality: 93 }); if (!ff.stdin.write(s)) await new Promise(r => ff.stdin.once('drain', r)); }
    ff.stdin.end(); await new Promise((r, j) => ff.on('close', c => c ? j(new Error('ffmpeg ' + c)) : r())); await p.close(); console.log('done', path.basename(out)); });
}
const run = async () => { while (jobs.length) await jobs.shift()(); };
await Promise.all([run(), run(), run(), run()]); await br.close(); srv.close();
