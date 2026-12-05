#!/usr/bin/env node
// Finds the places where the transcriber got stuck, and transcribes just those places again.
//
// The problem: over a long quiet stretch, whisper often stops listening and starts repeating
// itself ("Thank you. Thank you. Thank you." for twenty minutes, or one sentence over and over).
// Sometimes it gives up and leaves a long hole where people were talking.
//
// What this does, with fixed rules (no guessing):
//   1. Reads the transcript and marks every stretch that looks stuck:
//        - the same words repeated back to back 3 or more times ("and then we and then we and then we"),
//        - the same sentence 3 or more times within 10 sentences,
//        - 4 or more filler lines in a row ("Thank you.", "Okay.", "Bye.") or filler covering a minute or more,
//        - one "word" that lasts longer than 10 seconds,
//        - a hole of 2 minutes or more with no words, when the sound there is not quiet.
//   2. If you give it the recording, it cuts each stuck stretch into 3-minute pieces and transcribes
//      each piece on its own, with whisper's memory of earlier text turned off (that memory is what loops).
//      A piece that is really quiet gets no words at all. A piece that still loops is tried again in
//      1-minute pieces. If it still loops after that, the repeats are removed and only the first copy is kept.
//   3. It puts the new words in place of the stuck ones and leaves everything else as it was.
//
// It writes two new files and never changes the original transcript or the recording:
//   <name>.fixed.json   same shape as the original, plus a list of what was fixed
//   <name>.fixed.txt    the whole thing as readable lines, each with its start and end time to a
//                       tenth of a second, like [12:00.4–12:07.9]
//
// Usage:
//   node fix-loops.mjs "<transcript.json>" --check                     only list the stuck stretches
//   node fix-loops.mjs "<transcript.json>" --recording "<recording>"   find and fix them
// Optional: --piece 180 (seconds per piece), --noise -40 (how quiet counts as silence, in dB)
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { resolve, join, dirname, basename } from 'node:path';
import { die, clock, toLines, transcribeStretch, silentSeconds, duration as probeDuration } from './lib.mjs';

// ---------- The rules ----------
const FILLER = new Set([
  'thank you', 'thanks', 'thank you very much', 'thank you so much', 'thank you for watching', 'thanks for watching',
  'you', 'bye', 'bye bye', 'okay', 'ok', 'all right', 'alright', 'so', 'um', 'uh', 'hmm', 'mm', 'yeah', 'yes', 'no',
  "i'm sorry", 'sorry', 'please subscribe', 'subscribe', 'see you next time', 'see you', 'music', 'applause', 'silence',
  'the end', 'thank you thank you',
]);
const norm = (t) => t.toLowerCase().replace(/[^a-z0-9' ]+/g, ' ').replace(/\s+/g, ' ').trim();
const isFiller = (text) => { const n = norm(text); return n === '' || FILLER.has(n); };

// Whisper's favourite made-up lines over silence. In a re-transcribed piece, a line that is only
// one of these is dropped. (A real "thank you" in a stuck stretch is no loss for finding clips.)
const MADE_UP = new Set(['thank you', 'thank you very much', 'thank you so much', 'thanks for watching',
  'thank you for watching', 'you', 'bye', 'bye bye', 'please subscribe', 'see you next time', 'music', 'applause', 'silence']);
function dropMadeUp(words) {
  const drop = new Set();
  for (const l of toLines(words)) if (MADE_UP.has(norm(l.text))) for (let x = l.first; x <= l.last; x++) drop.add(x);
  return words.filter((_, i) => !drop.has(i));
}

// Returns a list of { start, end, why } stretches (in seconds) that look stuck.
export function findLoops(words, { totalSeconds = 0, checkGaps = true, longWords = true } = {}) {
  const found = [];
  const add = (a, b, why) => found.push({ start: words[a].start, end: words[b].end, why });
  const tokens = words.map((w) => norm(w.text));

  // Rule 1: the same run of words repeated back to back.
  for (let i = 0; i < tokens.length; ) {
    let best = null;
    for (let k = 1; k <= 12 && i + k * 2 <= tokens.length; k++) {
      let r = 1;
      while (i + (r + 1) * k <= tokens.length && tokens.slice(i + r * k, i + (r + 1) * k).join(' ') === tokens.slice(i, i + k).join(' ')) r++;
      const ok = (k >= 2 && r >= 3 && k * r >= 6) || (k === 1 && r >= 6);
      if (ok && (!best || k * r > best.k * best.r)) best = { k, r };
    }
    if (best && tokens[i]) { add(i, i + best.k * best.r - 1, `the same ${best.k === 1 ? 'word' : `${best.k} words`} repeated ${best.r} times`); i += best.k * best.r; }
    else i++;
  }

  const lines = toLines(words).map((l) => ({ ...l, n: norm(l.text) }));

  // Rule 2: the same sentence (3 words or more) 3 or more times within 10 sentences.
  const counted = new Set();
  for (let i = 0; i < lines.length; i++) {
    if (counted.has(i) || lines[i].n.split(' ').length < 3) continue;
    const hits = [i];
    // Keep looking while each new copy is within 10 sentences of the last one.
    for (let j = i + 1; j < lines.length && j <= hits.at(-1) + 10; j++) if (lines[j].n === lines[i].n) hits.push(j);
    if (hits.length >= 3) {
      hits.forEach((h) => counted.add(h));
      found.push({ start: lines[i].start, end: lines[hits.at(-1)].end, why: `one sentence repeated ${hits.length} times` });
    }
  }

  // Rule 3: filler lines in a row.
  for (let i = 0; i < lines.length; ) {
    if (!isFiller(lines[i].text)) { i++; continue; }
    let j = i;
    while (j + 1 < lines.length && isFiller(lines[j + 1].text)) j++;
    const count = j - i + 1, span = lines[j].end - lines[i].start;
    if (count >= 4 || (count >= 2 && span >= 60)) found.push({ start: lines[i].start, end: lines[j].end, why: `${count} filler lines in a row ("${lines[i].text}")` });
    i = j + 1;
  }

  // Rule 4: one word stretched over more than 10 seconds.
  // (Not used when checking a freshly re-transcribed piece: there a long word is just a word after a pause.)
  if (longWords) words.forEach((w, i) => { if (w.end - w.start > 10) add(i, i, `one word lasting ${Math.round(w.end - w.start)} seconds`); });

  // Rule 5: holes of 2 minutes or more. Only a problem if the sound there is not quiet; fix() checks that.
  // Made-up lines don't count as words here, so a hole "filled" with one "Thank you." is still a hole.
  if (checkGaps) {
    const real = lines.filter((l) => !MADE_UP.has(l.n));
    const edges = [0, ...real.flatMap((l) => [l.start, l.end]), totalSeconds || (words.at(-1)?.end ?? 0)];
    for (let i = 0; i < edges.length - 1; i += 2) {
      if (edges[i + 1] - edges[i] >= 120) found.push({ start: edges[i], end: edges[i + 1], why: 'no words for 2 minutes or more', gap: true });
    }
  }
  return merge(found);
}

// Joins stretches that overlap or sit within 20 seconds of each other.
function merge(list) {
  const sorted = list.map((s) => ({ ...s })).sort((a, b) => a.start - b.start);
  const out = [];
  for (const s of sorted) {
    const last = out.at(-1);
    if (last && s.start <= last.end + 20) {
      last.end = Math.max(last.end, s.end);
      if (!last.why.includes(s.why)) last.why += `; ${s.why}`;
      last.gap = last.gap && s.gap;
    } else out.push({ ...s });
  }
  return out;
}

// Last resort for a piece that loops even in 1-minute pieces: keep the first copy, drop the repeats and filler.
function scrub(words) {
  const keep = new Array(words.length).fill(true);
  for (const s of findLoops(words, { checkGaps: false, longWords: false })) {
    const inside = words.map((w, i) => i).filter((i) => words[i].start >= s.start && words[i].end <= s.end);
    const seen = new Set();
    for (const l of toLines(inside.map((i) => words[i]))) {
      const key = norm(l.text);
      if (isFiller(l.text) || seen.has(key)) for (let x = l.first; x <= l.last; x++) keep[inside[x]] = false;
      seen.add(key);
    }
  }
  return words.filter((_, i) => keep[i]);
}

// Transcribes one stretch again in pieces. Returns { words, notes }.
function redo(recording, a, b, piece, noise, depth = 0) {
  const words = [], notes = [];
  for (let s = a; s < b - 0.5; s += piece) {
    const len = Math.min(piece, b - s);
    const sound = len - silentSeconds(recording, s, len, noise);
    if (sound < 0.5) { notes.push(`${clock(s)}–${clock(s + len)} quiet, no words`); continue; }
    // Whisper often glues the silence before a word onto the word. No word takes longer than 2 seconds to say.
    let got = dropMadeUp(transcribeStretch(recording, { start: s, length: len, strict: true }))
      .map((w) => ({ ...w, start: Math.max(w.start, w.end - 2) }));
    const still = findLoops(got, { checkGaps: false, longWords: false });
    if (still.length && piece > 60 && depth === 0) {
      const again = redo(recording, s, s + len, 60, noise, 1);
      words.push(...again.words); notes.push(...again.notes); continue;
    }
    if (still.length) { got = scrub(got); notes.push(`${clock(s)}–${clock(s + len)} still repeated itself; kept the first copy only`); }
    else notes.push(`${clock(s)}–${clock(s + len)} transcribed again (${got.length} words)`);
    words.push(...got);
  }
  return { words, notes };
}

// ---------- Run ----------
const isMain = process.argv[1] && resolve(process.argv[1]) === resolve(new URL(import.meta.url).pathname);
if (isMain) {
  const args = process.argv.slice(2);
  const opt = (n, d) => { const i = args.indexOf(n); return i >= 0 ? args[i + 1] : d; };
  const input = args.find((a, i) => !a.startsWith('--') && !['--recording', '--piece', '--noise', '--output'].includes(args[i - 1]));
  if (!input || args.includes('--help')) die('Usage: node fix-loops.mjs "<transcript.json>" [--check] [--recording "<recording>"]');
  if (!existsSync(input)) die(`Not found: ${input}`);
  const data = JSON.parse(readFileSync(input, 'utf8'));
  const words = data.words || [];
  const recording = opt('--recording');
  const total = data.audio_duration_secs || (recording ? probeDuration(recording) : 0);
  const piece = Number(opt('--piece', 180));
  const noise = Number(opt('--noise', -40));

  // A hole is only a problem if there is sound in it: 5 seconds or more that is not silence.
  const realHoles = (list) => (recording
    ? list.filter((s) => !s.gap || (s.end - s.start) - silentSeconds(recording, s.start, s.end - s.start, noise) >= 5)
    : list);
  let stretches = realHoles(findLoops(words, { totalSeconds: total }));

  if (!stretches.length) console.log('No stuck stretches found. The transcript looks fine.');
  for (const s of stretches) console.log(`Stuck: ${clock(s.start)}–${clock(s.end)} · ${s.why}${s.gap && !recording ? ' (may just be quiet; give --recording to check)' : ''}`);
  if (args.includes('--check')) process.exit(0);
  if (stretches.length && !recording) die('To fix them, add --recording "<the recording this transcript came from>".');
  if (recording && !existsSync(recording)) die(`Recording not found: ${recording}`);

  let out = words.slice();
  const fixes = [];
  // Two passes: removing a loop can open up a hole with speech in it, and the second pass fills that.
  for (let pass = 1; pass <= 2 && stretches.length; pass++) {
    for (const s of stretches) {
      // Redo everything between the last good word before the stretch and the first good word after it.
      // A loop often swallows the speech around it too, and cutting on word edges means no word is cut in half.
      const before = out.filter((w) => w.start < s.start);
      const after = out.filter((w) => w.start >= s.end);
      const a = Math.max(0, ...before.map((w) => w.end));
      const b = Math.min(...after.map((w) => w.start), total || Math.max(s.end, ...out.map((w) => w.end)));
      out = [...before, ...after];
      const { words: fresh, notes } = redo(resolve(recording), a, b, piece, noise);
      // At each join, a word heard twice (once in the old text, once in the new) is kept once.
      if (fresh.length && before.length && norm(fresh[0].text) === norm(before.at(-1).text)) fresh.shift();
      if (fresh.length && after.length && norm(fresh.at(-1).text) === norm(after[0].text)) fresh.pop();
      out.push(...fresh);
      fixes.push({ start: s.start, end: s.end, why: s.why, result: notes });
      console.log(`Fixed ${clock(s.start)}–${clock(s.end)}: ${notes.join('; ')}`);
    }
    out.sort((a, b) => a.start - b.start);
    const done = (x) => fixes.some((f) => x.start >= f.start - 1 && x.end <= f.end + 1);
    stretches = pass === 1 ? realHoles(findLoops(out, { totalSeconds: total, longWords: false })).filter((x) => !done(x)) : [];
    if (stretches.length) stretches.forEach((x) => console.log(`Stuck (found after the first fix): ${clock(x.start)}–${clock(x.end)} · ${x.why}`));
  }

  const stem = basename(input).replace(/\.json$/, '').replace(/\.fixed$/, '');
  const dir = dirname(resolve(input));
  const jsonOut = resolve(opt('--output', join(dir, `${stem}.fixed.json`)));
  writeFileSync(jsonOut, JSON.stringify({ ...data, text: out.map((w) => w.text).join(' '), words: out, loop_fixes: fixes }, null, 2));
  // Each line shows its start and end to a tenth of a second, so an off-limits stretch can be given
  // exactly: from the start of its first line to the end of its last line. The start is rounded down
  // and the end up, so the stretch covers every word in those lines and nothing from the lines around.
  const tenths = (t, up) => { const n = up ? Math.ceil(t * 10 - 1e-6) : Math.floor(t * 10 + 1e-6); return `${clock(Math.floor(n / 10))}.${n % 10}`; };
  writeFileSync(jsonOut.replace(/\.json$/, '.txt'), toLines(out).map((l) => `[${tenths(l.start)}–${tenths(l.end, true)}] ${l.text}`).join('\n') + '\n');
  console.log(`Wrote ${jsonOut} and the readable .txt next to it.`);
}
