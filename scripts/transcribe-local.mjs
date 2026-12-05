#!/usr/bin/env node
// Local, free transcription with whisper.cpp (Homebrew `whisper-cli`).
// Built by Chen Lehner as an add-on for Nate Herk's Herk Edit Kit, so transcription is free
// and local instead of the kit's paid ElevenLabs default. Copy it into the kit's scripts/ folder.
// Writes the kit's word-level JSON ({ text, audio_duration_secs, words:[{text,start,end}] })
// next to the input, the same shape scripts/transcribe-elevenlabs.mjs writes.
//
// Usage: node scripts/transcribe-local.mjs <input> [--output path] [--model path]
// Default model: ~/.whisper-models/ggml-large-v3-turbo.bin (falls back to ggml-base.en.bin)
import { spawnSync } from 'node:child_process';
import { existsSync, readFileSync, writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir, homedir } from 'node:os';
import { join, resolve, parse } from 'node:path';
import { argv, exit } from 'node:process';

const die = (m) => { console.error(m); exit(1); };
const args = argv.slice(2);
let input, output, model;
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === '--output') output = args[++i];
  else if (a === '--model') model = args[++i];
  else if (a === '--help' || a === '-h') input = a;
  else if (a.startsWith('--')) die(`unknown option: ${a}`);
  else input = a;
}
if (!input || input === '--help' || input === '-h') { console.log('Usage: node scripts/transcribe-local.mjs <input> [--output path] [--model path]'); exit(input ? 0 : 1); }
if (!input) die('Usage: node scripts/transcribe-local.mjs <input> [--output path] [--model path]');
input = resolve(input);
if (!existsSync(input)) die(`not found: ${input}`);
const models = join(homedir(), '.whisper-models');
model = model || [join(models, 'ggml-large-v3-turbo.bin'), join(models, 'ggml-base.en.bin')].find(existsSync);
if (!model) die('No whisper model found in ~/.whisper-models');
const p = parse(input);
output = resolve(output || join(p.dir, `${p.name}.json`));

const run = (cmd, a) => {
  const r = spawnSync(cmd, a, { encoding: 'utf8', maxBuffer: 1 << 28 });
  if (r.error || r.status !== 0) die(`${cmd} failed: ${r.error?.message || r.stderr?.slice(-800)}`);
  return r.stdout;
};

const duration = Number(run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', input]).trim());
const tmp = mkdtempSync(join(tmpdir(), 'herk-transcribe-'));
try {
  const wav = join(tmp, 'audio.wav');
  run('ffmpeg', ['-v', 'error', '-y', '-i', input, '-ac', '1', '-ar', '16000', wav]);
  const base = join(tmp, 'out');
  // -ml 1 + -sow: one segment per word, so offsets are word timestamps.
  run('whisper-cli', ['-m', model, '-f', wav, '-ml', '1', '-sow', '-oj', '-of', base, '-np']);
  const raw = JSON.parse(readFileSync(`${base}.json`, 'utf8'));
  const words = (raw.transcription || [])
    .map((s) => ({ text: s.text.trim(), start: s.offsets.from / 1000, end: s.offsets.to / 1000 }))
    .filter((w) => w.text && !/^\[.*\]$/.test(w.text));
  const text = words.map((w) => w.text).join(' ');
  writeFileSync(output, JSON.stringify({ text, audio_duration_secs: duration, words, engine: `whisper.cpp ${parse(model).name}` }, null, 2));
  console.log(`Wrote ${words.length} words (${duration.toFixed(1)} s) to ${output}`);
} finally {
  rmSync(tmp, { recursive: true, force: true });
}
