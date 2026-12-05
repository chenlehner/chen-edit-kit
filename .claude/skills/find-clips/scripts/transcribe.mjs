#!/usr/bin/env node
// Transcribes one recording on this Mac with whisper.cpp (free, nothing uploaded).
// Same output shape as the kit's transcribe-local.mjs: { text, audio_duration_secs, words:[{text,start,end}] }.
// It is here so the nightly run works even if this skill folder was copied on its own.
//
// Usage: node transcribe.mjs "<recording>" --output "<clips folder>/transcripts/<name>.json"
import { writeFileSync, existsSync, mkdirSync } from 'node:fs';
import { resolve, dirname, parse } from 'node:path';
import { die, duration, transcribeStretch, findModel } from './lib.mjs';

const args = process.argv.slice(2);
const o = args.indexOf('--output');
const output = o >= 0 ? resolve(args[o + 1]) : null;
const input = args.find((a, i) => !a.startsWith('--') && i !== o + 1);
if (!input || !output) die('Usage: node transcribe.mjs "<recording>" --output "<transcripts folder>/<name>.json"');
if (!existsSync(input)) die(`Not found: ${input}`);
mkdirSync(dirname(output), { recursive: true });

const secs = duration(input);
const words = transcribeStretch(resolve(input), {});
writeFileSync(output, JSON.stringify({
  text: words.map((w) => w.text).join(' '),
  audio_duration_secs: secs,
  words,
  engine: `whisper.cpp ${parse(findModel()).name}`,
}, null, 2));
console.log(`Wrote ${words.length} words (${secs.toFixed(1)} s) to ${output}`);
