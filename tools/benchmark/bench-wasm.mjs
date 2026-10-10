// usage: node bench-wasm.mjs <distDir> <tune.sid> <song> <seconds> <romdir> <engineLabel>
// Mirrors bench.cpp: 48 kHz stereo, RESAMPLE_INTERPOLATE (binding default), 20000-cycle render calls.
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { performance } from 'node:perf_hooks';

const [distDir, tunePath, songArg, secondsArg, romDir, label] = process.argv.slice(2);
const seconds = Number(secondsArg);
const song = Number(songArg);
const RATE = 48000;

const cpuMs = () => { const u = process.cpuUsage(); return (u.user + u.system) / 1000; };

const t0 = performance.now(), c0 = cpuMs();
const { default: create } = await import(pathToFileURL(`${distDir}/libsidplayfp.js`).href);
const mod = await create({ locateFile: (f) => `${distDir}/${f}` });
const moduleWallMs = performance.now() - t0;

const i0 = performance.now(), ic0 = cpuMs();
const ctx = new mod.SidPlayerContext();
if (!ctx.configure(RATE, true)) throw new Error(ctx.getLastError());
ctx.setSystemROMs(readFileSync(`${romDir}/kernal.901227-03.bin`), readFileSync(`${romDir}/basic.901226-01.bin`), readFileSync(`${romDir}/characters.901225-01.bin`));
if (!ctx.loadSidBuffer(readFileSync(tunePath))) throw new Error(ctx.getLastError());
ctx.selectSong(song);
const chips = ctx.getInstalledSids();
const initWallMs = performance.now() - i0, initCpuMs = cpuMs() - ic0;

const want = Math.floor(seconds * RATE);
let frames = 0, sumSq = 0, empties = 0;
const w0 = performance.now(), rc0 = cpuMs();
while (frames < want) {
  const pcm = ctx.render(20000);
  if (pcm === null) throw new Error(ctx.getLastError());
  if (pcm.length === 0) { if (++empties > 64) break; continue; }
  empties = 0;
  for (let i = 0; i < pcm.length; i++) { const v = pcm[i] / 32768; sumSq += 0.5 * v * v; }
  frames += pcm.length / 2;
}
const renderWallMs = performance.now() - w0, renderCpuMs = cpuMs() - rc0;
ctx.delete?.();
console.log(JSON.stringify({
  engine: label, mode: 'resample', chips, audioSec: frames / RATE,
  moduleWallMs, initWallMs, initCpuMs, renderWallMs, renderCpuMs,
  rms: Math.sqrt(sumSq / Math.max(1, frames)),
  maxRssMB: process.memoryUsage().rss / 1048576,
}));
