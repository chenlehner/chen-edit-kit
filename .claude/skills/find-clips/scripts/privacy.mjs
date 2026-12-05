#!/usr/bin/env node
// Two jobs that keep private stretches out of the clip ideas.
//
// 1. flag: lists places in a transcript that sound private, so Claude looks at them first.
//    It searches for fixed phrases: the start or end of a call ("can you hear me", "talk soon"),
//    family and health words, passwords, bank and account words, and "confidential"-type words.
//    It only points. Claude still reads those stretches (and looks at the screen) and decides.
//    A recording can be private with none of these words in it, so a clean flag list proves nothing.
//
//      node privacy.mjs flag "<transcript.json>"
//
// 2. cut: removes the stretches Claude decided are off-limits and writes a clean copy to read from.
//    Each removed stretch is replaced by one line saying it was left out and why, so nobody reads
//    it later by mistake. Ideas are only ever taken from the clean copy.
//
//      node privacy.mjs cut "<transcript.json>" --off "12:00-18:30=private call" --off "56:50-end=personal search"
//
//    Writes <name>.clean.json and <name>.clean.txt next to the transcript. Never changes the original.
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { resolve, dirname, basename, join } from 'node:path';
import { die, clock, seconds, toLines } from './lib.mjs';

const PHRASES = {
  'a call starting or ending': ['can you hear me', "you're on mute", 'you are on mute', "you're muted", 'hear me now', 'talk soon',
    'talk to you later', 'nice to meet you', 'good to see you', 'how are you doing', "how's it going", 'let me share my screen',
    'can you see my screen', 'jump on a call', 'hop off', 'gotta run'],
  'family or health': ['mom', 'dad', 'mum', 'grandma', 'grandpa', 'honey', 'babe', 'sweetheart', 'my wife', 'my husband',
    'my partner', 'the kids', 'my son', 'my daughter', 'doctor', 'hospital', 'diagnosis', 'therapist', 'therapy',
    'medication', 'prescription', 'funeral', 'pregnant', 'surgery', 'hospice'],
  'passwords or accounts': ['password', 'passcode', 'log in', 'login', 'sign in', 'two factor', 'verification code',
    'security code', 'social security', 'credit card', 'card number', 'bank', 'account number', 'routing number',
    'pin number', 'salary', 'my taxes', 'invoice'],
  'secret or client-only': ['confidential', 'off the record', 'between us', "don't share", 'do not share', "don't tell",
    'nda', 'private', 'internal only', 'not public yet', 'under wraps'],
};
const norm = (t) => ` ${t.toLowerCase().replace(/[^a-z0-9' ]+/g, ' ').replace(/\s+/g, ' ').trim()} `;

const args = process.argv.slice(2);
const [job, input] = args;
if (!['flag', 'cut'].includes(job) || !input) die('Usage: node privacy.mjs flag "<transcript.json>"  |  node privacy.mjs cut "<transcript.json>" --off "12:00-18:30=reason"');
if (!existsSync(input)) die(`Not found: ${input}`);
const data = JSON.parse(readFileSync(input, 'utf8'));
const words = data.words || [];
const total = data.audio_duration_secs || words.at(-1)?.end || 0;

if (job === 'flag') {
  const hits = [];
  for (const l of toLines(words)) {
    const n = norm(l.text);
    for (const [kind, list] of Object.entries(PHRASES)) for (const p of list) if (n.includes(` ${p} `)) hits.push({ at: l.start, kind, phrase: p });
  }
  // Group hits into places to look: 90 seconds either side, joined when within 3 minutes.
  const places = [];
  for (const h of hits.sort((a, b) => a.at - b.at)) {
    const last = places.at(-1);
    if (last && h.at - 90 <= last.end + 180) { last.end = Math.min(total, h.at + 90); last.hits.push(h); }
    else places.push({ start: Math.max(0, h.at - 90), end: Math.min(total, h.at + 90), hits: [h] });
  }
  if (!places.length) console.log('No private-sounding words found. Still read the whole thing and look at the screen: this list only catches words.');
  for (const p of places) {
    const kinds = [...new Set(p.hits.map((h) => h.kind))].join(', ');
    const said = [...new Set(p.hits.map((h) => `"${h.phrase}" at ${clock(h.at)}`))].slice(0, 6).join(', ');
    console.log(`Look at ${clock(p.start)}–${clock(p.end)} · ${kinds} · ${said}`);
  }
  process.exit(0);
}

// cut
const offs = [];
args.forEach((a, i) => {
  if (a !== '--off') return;
  const m = (args[i + 1] || '').match(/^\s*([\d:.]+)\s*-\s*([\d:.]+|end)\s*=\s*(.+)$/);
  if (!m) die(`Write each stretch like this: --off "12:00-18:30=private call" (got: ${args[i + 1]})`);
  const start = seconds(m[1]), end = m[2] === 'end' ? Math.max(total, start) : seconds(m[2]);
  if (end <= start) die(`The end comes before the start: ${args[i + 1]}`);
  offs.push({ start, end, reason: m[3].trim() });
});
if (!offs.length) die('Say which stretches to leave out with --off "start-end=reason". To keep everything, read the transcript as it is.');
offs.sort((a, b) => a.start - b.start);

// A word is left out when its middle falls inside a stretch. A word that only touches the edge of a
// stretch stays, and a word that sits mostly inside it goes, so nothing leaks or drops at the edges.
// The .fixed.txt lines show each line's start and end to a tenth of a second, so a stretch given as
// "first line's start - last line's end" covers every word in those lines and none around them.
const mid = (w) => (w.start + w.end) / 2;
const inside = (w) => offs.some((o) => mid(w) >= o.start && mid(w) <= o.end);
const kept = words.filter((w) => !inside(w));
const stem = basename(input).replace(/\.json$/, '').replace(/\.(fixed|clean)$/, '');
const dir = dirname(resolve(input));
writeFileSync(join(dir, `${stem}.clean.json`), JSON.stringify({ ...data, text: kept.map((w) => w.text).join(' '), words: kept,
  off_limits: offs.map((o) => ({ start: o.start, end: o.end, reason: o.reason })) }, null, 2));

// Readable copy with a marker line where each stretch was. Each line shows its start and end, the
// same as the .fixed.txt. Lines never join across a removed stretch.
const tenths = (t, up) => { const n = up ? Math.ceil(t * 10 - 1e-6) : Math.floor(t * 10 + 1e-6); return `${clock(Math.floor(n / 10))}.${n % 10}`; };
const span = (l) => `[${tenths(l.start)}–${tenths(l.end, true)}]`;
const part = (w) => offs.filter((o) => o.start <= mid(w)).length;
const lines = [];
for (let i = 0; i < kept.length;) {
  let j = i;
  while (j < kept.length && part(kept[j]) === part(kept[i])) j++;
  for (const l of toLines(kept.slice(i, j))) lines.push({ at: l.start, t: `${span(l)} ${l.text}` });
  i = j;
}
for (const o of offs) lines.push({ at: o.start, t: `[${tenths(o.start)}–${tenths(o.end, true)}] [OFF-LIMITS: ${o.reason}. Left out. Do not use.]` });
lines.sort((a, b) => a.at - b.at);
writeFileSync(join(dir, `${stem}.clean.txt`), lines.map((l) => l.t).join('\n') + '\n');

console.log(`Left out ${offs.length} stretch(es), ${words.length - kept.length} words. Wrote ${stem}.clean.json and ${stem}.clean.txt.`);
console.log(`For the ledger: off-limits ${offs.map((o) => `${clock(o.start)}–${clock(o.end)} (${o.reason})`).join(', ')}`);
