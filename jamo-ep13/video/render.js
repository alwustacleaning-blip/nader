// Usage: node render.js <lang> <out.mp4|--stills> [t1 t2 ...]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const http = require('http'), fs = require('fs'), path = require('path');
const [lang, out, ...ts] = process.argv.slice(2);
const dir = __dirname;
const srv = http.createServer((q, r) => { const f = path.join(dir, decodeURIComponent(q.url.split('?')[0])); 
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200); r.end(d); } }); }).listen(0);
(async () => {
  const port = srv.address().port;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto(`http://127.0.0.1:${port}/episode.html`);
  const dur = await p.evaluate(l => init(l), lang);
  if (out === '--stills') {
    for (const t of ts) { await p.evaluate(t => render(t), +t); await p.screenshot({ path: `still_${lang}_${t}.png` }); }
  } else {
    const fps = 30, n = Math.ceil(Math.min(dur, process.env.MAXSEC ? +process.env.MAXSEC : dur) * fps);
    const ff = spawn('ffmpeg', ['-v','error','-y','-f','image2pipe','-framerate',`${fps}`,'-c:v','mjpeg','-i','-',
      '-c:v','libx264','-preset','medium','-crf','22','-pix_fmt','yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let i = 0; i < n; i++) {
      await p.evaluate(t => render(t), i / fps);
      const buf = await p.screenshot({ type: 'jpeg', quality: 92 });
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (i % 480 === 0) console.log(`${lang}: ${i}/${n}`);
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r));
  }
  await b.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
