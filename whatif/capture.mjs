import { createServer } from 'node:http';
import { createReadStream } from 'node:fs';
import { stat, mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { once } from 'node:events';
import { spawn } from 'node:child_process';
import { chromium } from 'playwright';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PORT = Number(process.env.WHATIF_PORT || 8765);
const FPS = 12;
const DURATION = 12;
const FRAME_COUNT = FPS * DURATION;
const OUTPUT = path.join(ROOT, 'preview', 'what_if_time_stopped_silent.mp4');
const mime = {
  '.css': 'text/css', '.gltf': 'model/gltf+json', '.glb': 'model/gltf-binary',
  '.html': 'text/html', '.jpeg': 'image/jpeg', '.jpg': 'image/jpeg',
  '.js': 'text/javascript', '.mjs': 'text/javascript', '.png': 'image/png',
  '.woff2': 'font/woff2', '.bin': 'application/octet-stream',
};

const server = createServer(async (req, res) => {
  try {
    const pathname = decodeURIComponent(new URL(req.url, `http://127.0.0.1:${PORT}`).pathname);
    const target = path.resolve(ROOT, `.${pathname}`);
    if (target !== ROOT && !target.startsWith(ROOT + path.sep)) {
      res.writeHead(403).end('Forbidden');
      return;
    }
    const info = await stat(target);
    if (!info.isFile()) throw new Error('Not a file');
    res.writeHead(200, { 'content-type': mime[path.extname(target).toLowerCase()] || 'application/octet-stream' });
    createReadStream(target).pipe(res);
  } catch {
    res.writeHead(404).end('Not found');
  }
});

await mkdir(path.dirname(OUTPUT), { recursive: true });
await new Promise((resolve, reject) => {
  server.once('error', reject);
  server.listen(PORT, '127.0.0.1', resolve);
});

let browser;
try {
  browser = await chromium.launch({
    headless: true,
    ...(process.env.CHROME_BIN ? { executablePath: process.env.CHROME_BIN } : {}),
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
  });
  const page = await browser.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 1 });
  page.on('pageerror', error => console.error('Scene error:', error));
  await page.goto(`http://127.0.0.1:${PORT}/whatif/index.html`);
  await page.waitForFunction(() => window.ready === true, null, { timeout: 120000 });

  const encoder = spawn('ffmpeg', [
    '-hide_banner', '-loglevel', 'warning', '-y',
    '-f', 'image2pipe', '-framerate', String(FPS), '-vcodec', 'mjpeg', '-i', 'pipe:0',
    '-vf', 'minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=720:1280:flags=lanczos,setsar=1',
    '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUTPUT,
  ], { stdio: ['pipe', 'inherit', 'inherit'] });
  const completed = once(encoder, 'exit');

  for (let i = 0; i < FRAME_COUNT; i++) {
    const time = i / FPS;
    await page.evaluate(({ time, duration }) => window.draw(time, duration), { time, duration: DURATION });
    const frame = await page.screenshot({ type: 'jpeg', quality: 93 });
    if (!encoder.stdin.write(frame)) await once(encoder.stdin, 'drain');
    if (i % 24 === 0) console.log(`Captured frame ${i + 1}/${FRAME_COUNT}`);
  }
  encoder.stdin.end();
  const [code] = await completed;
  if (code !== 0) throw new Error(`FFmpeg exited with code ${code}`);
  console.log(`Wrote ${OUTPUT}`);
} finally {
  await browser?.close();
  await new Promise(resolve => server.close(resolve));
}
