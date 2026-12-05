// Gets one Short ready for Remotion. Built for the kit's Remotion engine.
// Usage: node tools/prepare.mjs <short-folder>
// Reads <short-folder>/short.json, the theme it names (from themes/, or the kit's styles/ folder),
// and cam.mp4, voice.wav and words.js
// (or words.json) from its assets folder. Copies the picture and the voice into
// public/<short-folder>/, writes public/<short-folder>/props.json, and prints when each beat
// happens and how the pacing compares with the theme.
import fs from 'node:fs';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const name = (process.argv[2] || '').replace(/\/+$/, '');
const stop = (msg) => {
  console.error(msg);
  process.exit(1);
};
if (!name) stop('Usage: node tools/prepare.mjs <short-folder>');
const dir = path.join(ROOT, name);
const specPath = path.join(dir, 'short.json');
if (!fs.existsSync(specPath)) stop(`${name}/short.json not found. Copy example-short/short.json into a folder named ${name} and change it.`);
let spec;
try {
  spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
} catch (e) {
  stop(`${name}/short.json is not valid JSON: ${e.message}`);
}

// the assets made by cut.py and words.py
const assets = path.resolve(dir, spec.assets || 'assets');
const need = (f) => {
  const p = path.join(assets, f);
  return fs.existsSync(p) ? p : null;
};
const cam = need('cam.mp4');
const voice = need('voice.wav');
const wordsFile = need('words.json') || need('words.js');
if (!cam || !voice || !wordsFile) {
  stop(
    `Missing files in ${assets}: ${[!cam && 'cam.mp4', !voice && 'voice.wav', !wordsFile && 'words.js'].filter(Boolean).join(', ')}.\n` +
      `Run cut.py and words.py for this Short (they are in the HyperFrames engine's folder), then copy\n` +
      `cam.mp4, voice.wav and words.js from that Short's assets folder into ${name}/assets/,\n` +
      `or set "assets" in short.json to that folder's path.`,
  );
}
let raw = fs.readFileSync(wordsFile, 'utf8').trim();
raw = raw.replace(/^window\.WORDS\s*=\s*/, '').replace(/;\s*$/, '');
const words = JSON.parse(raw);
if (!words.words || !words.words.length || !(words.dur > 0)) stop(`${wordsFile} has no words in it. Run words.py again.`);

// the theme: a name from this engine's themes/ folder, a style name from the kit's styles/ folder
// (styles/<name>/theme.json, made by the copy-a-style skill), or a path to a .json file.
// The kit's top folder is the first folder above the Short that holds safe-zones/.
const kitTop = (from) => {
  for (let d = path.resolve(from); ; d = path.dirname(d)) {
    if (fs.existsSync(path.join(d, 'safe-zones'))) return d;
    if (path.dirname(d) === d) return null;
  }
};
const t = spec.theme || 'default';
let themePath;
if (t.endsWith('.json')) {
  themePath = path.resolve(dir, t);
  if (!fs.existsSync(themePath)) stop(`Theme not found: ${themePath}`);
} else {
  const kit = kitTop(dir) || kitTop(ROOT);
  const places = [path.join(ROOT, 'themes', `${t}.json`)];
  if (kit) places.push(path.join(kit, 'styles', t, 'theme.json'));
  themePath = places.find((p) => fs.existsSync(p));
  if (!themePath) stop(`Theme not found. Looked for:\n  ${places.join('\n  ')}${kit ? '' : '\n(The kit\'s top folder, the one with safe-zones/ in it, was not found above this Short.)'}`);
}
const theme = JSON.parse(fs.readFileSync(themePath, 'utf8'));
const missing = [];
for (const [k, subs] of Object.entries({
  colors: ['background', 'text', 'accent', 'punch'],
  fonts: ['headline', 'body'],
  headline: ['size', 'case', 'weight'],
  captions: ['position', 'wordsPerCaption', 'case', 'highlightColor', 'box'],
  pacing: ['cutsPer10s', 'wordsPerSecond'],
  faceWindow: ['width', 'height', 'radius'],
})) {
  for (const s of subs) if (theme[k]?.[s] === undefined) missing.push(`${k}.${s}`);
}
if (missing.length) stop(`The theme ${path.basename(themePath)} is missing: ${missing.join(', ')}`);

// when each beat happens (the same rule as src/timing.ts)
const norm = (s) => s.toLowerCase().replace(/[^a-z0-9%']/g, '');
const toks = words.words.map((w) => norm(w.t));
const at = (phrase, nth = 0) => {
  const ph = phrase.split(/\s+/).map(norm).filter(Boolean);
  for (let i = 0; i <= toks.length - ph.length; i++) {
    if (ph.every((p, j) => toks[i + j] === p) && nth-- === 0) return Math.max(0, words.words[i].s - 0.1);
  }
  return null;
};
console.log(`${name}: ${words.dur.toFixed(2)} s of voice, ${words.words.length} words`);
let cuts = 0;
for (const b of spec.beats || []) {
  const v = at(b.at, b.nth || 0);
  if (b.cut) cuts++;
  const what = [b.cut ? `cut ${b.cut}` : null, b.name].filter(Boolean).join(', ');
  console.log(
    v === null
      ? `  NOT FOUND "${b.at}": using the fallback ${b.fallback} s. Check the phrase against the printed words.`
      : `  ${v.toFixed(2)} s  "${b.at}"  (${what})`,
  );
}
// Words per second while talking, the same way the copy-a-style skill's analyze_style.py measures
// it, so the two numbers can be compared: the words, divided by the time from the first word's start
// to the last word's end, less every pause inside that time. A pause is 0.4 s or more quieter than
// -35 dB, found by ffmpeg in voice.wav. Without ffmpeg, gaps of 0.4 s or more between words count.
const first = words.words[0].s;
const last = words.words[words.words.length - 1].e;
let quiet = 0;
const sd = spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-i', voice, '-vn', '-af', 'silencedetect=noise=-35dB:d=0.4', '-f', 'null', '-'], {encoding: 'utf8'});
if (!sd.error && sd.status === 0) {
  const starts = [...sd.stderr.matchAll(/silence_start: (-?[0-9.]+)/g)].map((m) => Math.max(0, Number(m[1])));
  const ends = [...sd.stderr.matchAll(/silence_end: ([0-9.]+)/g)].map((m) => Number(m[1]));
  starts.forEach((a, i) => {
    const b = i < ends.length ? ends[i] : words.dur;
    quiet += Math.max(0, Math.min(b, last) - Math.max(a, first));
  });
} else {
  for (let i = 1; i < words.words.length; i++) {
    const gap = words.words[i].s - words.words[i - 1].e;
    if (gap >= 0.4) quiet += gap;
  }
  console.log('  (ffmpeg did not run, so pauses were taken from the gaps between words)');
}
const wps = words.words.length / Math.max(0.01, last - first - quiet);
console.log(
  `  pacing: ${((cuts / words.dur) * 10).toFixed(1)} cuts per 10 s (the theme aims for ${theme.pacing.cutsPer10s}), ` +
    `${wps.toFixed(2)} words per second while talking (the theme aims for ${theme.pacing.wordsPerSecond})`,
);

// copy into public/ and write the props
const pub = path.join(ROOT, 'public', name);
fs.mkdirSync(pub, {recursive: true});
fs.copyFileSync(cam, path.join(pub, 'cam.mp4'));
fs.copyFileSync(voice, path.join(pub, 'voice.wav'));
const props = {short: name, cam: `${name}/cam.mp4`, voice: `${name}/voice.wav`, words, spec, theme};
fs.writeFileSync(path.join(pub, 'props.json'), JSON.stringify(props));
console.log(`  ready: public/${name}/props.json`);
