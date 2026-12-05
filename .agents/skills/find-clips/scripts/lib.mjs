// Shared helpers for the find-clips scripts. You never run this file yourself.
// The other scripts in this folder use it for: running ffmpeg and whisper, reading the
// settings file, reading and writing the ledger, and turning seconds into 12:34 times.
//
// Everything here runs on your own Mac. Nothing is uploaded.
import { spawnSync } from 'node:child_process';
import { existsSync, readFileSync, writeFileSync, mkdtempSync, rmSync, statSync } from 'node:fs';
import { tmpdir, homedir } from 'node:os';
import { join, resolve } from 'node:path';

export const VIDEO_TYPES = ['.mov', '.mp4', '.mkv', '.m4v'];

// Stop with a plain message.
export function die(message) {
  console.error(message);
  process.exit(1);
}

// Run a program and hand back what it printed. Stops with the error if it fails.
export function run(cmd, args, { allowFail = false } = {}) {
  const r = spawnSync(cmd, args, { encoding: 'utf8', maxBuffer: 1 << 28 });
  if (!allowFail && (r.error || r.status !== 0)) {
    throw new Error(`${cmd} failed: ${r.error?.message || (r.stderr || '').slice(-800)}`);
  }
  return { out: r.stdout || '', err: r.stderr || '', status: r.status };
}

// "~/Movies" becomes "/Users/you/Movies".
export function expandHome(p) {
  if (!p) return p;
  return resolve(p.replace(/^~(?=$|\/)/, homedir()));
}

// 754.2 seconds becomes "12:34". Over an hour: "1:02:34".
export function clock(sec) {
  sec = Math.max(0, Math.floor(sec));
  const h = Math.floor(sec / 3600), m = Math.floor((sec % 3600) / 60), s = sec % 60;
  const mm = String(m).padStart(2, '0'), ss = String(s).padStart(2, '0');
  return h ? `${h}:${mm}:${ss}` : `${mm}:${ss}`;
}

// "12:34" or "1:02:34" or "754" becomes seconds.
export function seconds(text) {
  const parts = String(text).trim().split(':').map(Number);
  if (parts.some((n) => Number.isNaN(n))) throw new Error(`not a time: ${text}`);
  return parts.reduce((total, n) => total * 60 + n, 0);
}

export function today() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

// ---------- Settings ----------
// The project folder holds settings.txt, one "name = value" per line. Lines starting with # are notes.
export const DEFAULT_SETTINGS = {
  recordings_folder: '~/Movies',
  start_date: '', // only recordings made on or after this date; blank means "from the day you set it up"
  quiet_minutes: '30', // a file changed this recently may still be recording, so it waits a night
};

export function readSettings(project) {
  const file = join(project, 'settings.txt');
  const s = { ...DEFAULT_SETTINGS };
  if (existsSync(file)) {
    for (const line of readFileSync(file, 'utf8').split('\n')) {
      const m = line.match(/^\s*([a-z_]+)\s*=\s*(.*?)\s*$/);
      if (m && !line.trim().startsWith('#')) s[m[1]] = m[2];
    }
  }
  return s;
}

export function writeDefaultSettings(project) {
  const file = join(project, 'settings.txt');
  if (existsSync(file)) return false;
  writeFileSync(file, [
    '# Settings for the find-clips skill. Change a value after the = sign.',
    '# Where your screen recordings land.',
    `recordings_folder = ${DEFAULT_SETTINGS.recordings_folder}`,
    '# Only look at recordings made on or after this date (YYYY-MM-DD), so old ones are not dug up.',
    `start_date = ${today()}`,
    '# A recording changed in the last this-many minutes may still be running, so it waits.',
    `quiet_minutes = ${DEFAULT_SETTINGS.quiet_minutes}`,
    '',
  ].join('\n'));
  return true;
}

// ---------- Ledger ----------
// recordings-ledger.md has one line per recording:
//   - <file name> · <status> · <date checked> · <note>
// status is done, skipped or failed.
export const STATUSES = ['done', 'skipped', 'failed'];
const LEDGER_HEADER = `# Recordings ledger

The find-clips skill reads this file to know which recordings it has already looked at. One line per recording.

Format: \`- <file name> · <status> · <date checked> · <note>\`

Status is one of: \`done\` (transcribed and read), \`skipped\` (not read, with the reason), \`failed\` (something broke; tried once more next run, then skipped).

## Checked
`;

export function readLedger(ledgerPath) {
  const entries = new Map();
  if (!existsSync(ledgerPath)) return entries;
  for (const line of readFileSync(ledgerPath, 'utf8').split('\n')) {
    if (!line.startsWith('- ')) continue;
    const parts = line.slice(2).split(' · ');
    if (parts.length < 2) continue;
    const status = parts[1].trim().split(/\s/)[0].toLowerCase();
    if (!STATUSES.includes(status)) continue;
    entries.set(parts[0].trim(), { status, date: (parts[2] || '').trim(), note: parts.slice(3).join(' · ').trim(), line });
  }
  return entries;
}

// Add a line, or replace the line that file already has (for example failed, then done).
export function writeLedgerLine(ledgerPath, name, status, note = '') {
  if (!STATUSES.includes(status)) throw new Error(`status must be one of: ${STATUSES.join(', ')}`);
  const clean = (t) => String(t).replace(/\s*\n\s*/g, ' ').replace(/ · /g, ', ').trim();
  // A recording gets two tries. A second failure becomes "skipped", so a broken file isn't retried forever.
  // To try it again later, delete its line from the ledger.
  if (status === 'failed' && readLedger(ledgerPath).get(name)?.status === 'failed') {
    status = 'skipped';
    note = `gave up after two failed tries (delete this line to try again): ${note}`;
  }
  const line = `- ${name} · ${status} · ${today()} · ${clean(note)}`;
  let text = existsSync(ledgerPath) ? readFileSync(ledgerPath, 'utf8') : LEDGER_HEADER;
  const lines = text.split('\n');
  const at = lines.findIndex((l) => l.startsWith(`- ${name} · `));
  if (at >= 0) lines[at] = line;
  else {
    if (lines.length && lines[lines.length - 1] === '') lines.pop();
    lines.push(line, '');
  }
  writeFileSync(ledgerPath, lines.join('\n'));
  return line;
}

// ---------- Audio and transcription ----------
export function duration(file) {
  return Number(run('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', file]).out.trim());
}

export function findModel(explicit) {
  if (explicit) return explicit;
  if (process.env.WHISPER_MODEL && existsSync(process.env.WHISPER_MODEL)) return process.env.WHISPER_MODEL;
  const dir = join(homedir(), '.whisper-models');
  const m = [join(dir, 'ggml-large-v3-turbo.bin'), join(dir, 'ggml-base.en.bin')].find(existsSync);
  if (!m) throw new Error('No speech model found in ~/.whisper-models (see the kit SETUP.md, step 4).');
  return m;
}

// How many seconds of [start, start+length] are silent. Uses ffmpeg's silence finder.
// noiseDb: anything quieter than this counts as silence. -40 suits a normal desk mic.
export function silentSeconds(file, start, length, noiseDb = -40) {
  const { err } = run('ffmpeg', ['-hide_banner', '-nostats', '-ss', String(start), '-t', String(length), '-i', file,
    '-vn', '-af', `silencedetect=noise=${noiseDb}dB:d=2`, '-f', 'null', '-'], { allowFail: true });
  let total = 0, open = null;
  for (const line of err.split('\n')) {
    const s = line.match(/silence_start: (-?[\d.]+)/); if (s) open = Math.max(0, Number(s[1]));
    const e = line.match(/silence_end: ([\d.]+)/); if (e && open !== null) { total += Number(e[1]) - open; open = null; }
  }
  if (open !== null) total += length - open; // silence ran to the end of the piece
  return Math.min(total, length);
}

// Transcribe [start, start+length] of a recording (or the whole file when length is null).
// Returns words with times measured from the start of the whole recording.
// strict = true turns off whisper's memory of earlier text (-mc 0). That memory is what makes it
// repeat itself over long quiet stretches, so the loop fixer always uses strict.
export function transcribeStretch(file, { start = 0, length = null, model, strict = false } = {}) {
  const tmp = mkdtempSync(join(tmpdir(), 'find-clips-'));
  try {
    const wav = join(tmp, 'audio.wav');
    const cut = length == null ? [] : ['-ss', String(start), '-t', String(length)];
    run('ffmpeg', ['-v', 'error', '-y', ...cut, '-i', file, '-vn', '-ac', '1', '-ar', '16000', wav]);
    const base = join(tmp, 'out');
    const extra = strict ? ['-mc', '0', '-sns'] : [];
    run('whisper-cli', ['-m', findModel(model), '-f', wav, '-ml', '1', '-sow', '-oj', '-of', base, '-np', ...extra]);
    const raw = JSON.parse(readFileSync(`${base}.json`, 'utf8'));
    const offset = length == null ? 0 : start;
    return (raw.transcription || [])
      .map((s) => ({ text: s.text.trim(), start: s.offsets.from / 1000 + offset, end: s.offsets.to / 1000 + offset }))
      .filter((w) => w.text && !/^\[.*\]$/.test(w.text) && !/^\(.*\)$/.test(w.text));
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
}

// When a file was made. macOS keeps the creation time; other systems fall back to last change.
export function madeAt(file) {
  const st = statSync(file);
  return st.birthtimeMs && st.birthtimeMs > 0 ? st.birthtimeMs : st.mtimeMs;
}

// ---------- Lines ----------
// Groups words into lines: a new line after . ? ! or after a pause longer than 1.5 seconds.
export function toLines(words) {
  const lines = [];
  let cur = null;
  words.forEach((w, i) => {
    const gap = cur ? w.start - cur.end : 0;
    if (!cur || gap > 1.5) { cur = { start: w.start, end: w.end, first: i, last: i, words: [w.text] }; lines.push(cur); }
    else { cur.end = w.end; cur.last = i; cur.words.push(w.text); }
    if (/[.?!]["')\]]?$/.test(w.text)) cur = null;
  });
  return lines.map((l) => ({ ...l, text: l.words.join(' ').replace(/\s+([,.?!])/g, '$1') }));
}

export function readableText(words) {
  return toLines(words).map((l) => `[${clock(l.start)}] ${l.text}`).join('\n') + '\n';
}
