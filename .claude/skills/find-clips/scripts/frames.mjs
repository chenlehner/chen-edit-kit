#!/usr/bin/env node
// Saves still pictures from a recording, so Claude can see what was on screen without watching it.
// Used to check for private screens (sign-ins, bank pages, a client's dashboard, a call window)
// and to see whether a moment shows proof on screen.
//
// Usage:
//   node frames.mjs "<recording>" --out "<folder>" --every 5          one picture every 5 minutes
//   node frames.mjs "<recording>" --out "<folder>" --at 12:10,12:40   pictures at these times
// Pictures are small (640 px wide) and named by their time, like 12-10.jpg.
// It only reads the recording. It never changes it.
import { mkdirSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { die, run, clock, seconds, duration } from './lib.mjs';

const args = process.argv.slice(2);
const opt = (n) => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : undefined; };
const input = args[0];
const out = opt('--out');
if (!input || input.startsWith('--') || !out) die('Usage: node frames.mjs "<recording>" --out "<folder>" (--every 5 | --at 12:10,12:40)');
if (!existsSync(input)) die(`Not found: ${input}`);
mkdirSync(out, { recursive: true });

const total = duration(input);
let times = [];
if (opt('--at')) times = opt('--at').split(',').map((t) => seconds(t));
else { const step = Number(opt('--every') || 5) * 60; for (let t = 0; t < total; t += step) times.push(t); }

for (const t of times.filter((t) => t < total)) {
  const file = join(out, `${clock(t).replace(/:/g, '-')}.jpg`);
  run('ffmpeg', ['-v', 'error', '-y', '-ss', String(t), '-i', input, '-frames:v', '1', '-vf', 'scale=640:-2', '-q:v', '4', file]);
  console.log(file);
}
