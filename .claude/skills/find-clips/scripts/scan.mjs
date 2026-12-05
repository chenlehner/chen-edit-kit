#!/usr/bin/env node
// Lists the recordings that still need a look, oldest first.
//
// A recording needs a look when:
//   - it sits directly in the recordings folder (subfolders are left alone),
//   - it is a video file (.mov, .mp4, .mkv, .m4v),
//   - it was made on or after the start date in settings.txt,
//   - it has not changed in the last 30 minutes (it may still be recording), and
//   - the ledger does not already have it as done or skipped. A "failed" one is tried again.
//
// It only reads. It never moves, renames, changes or deletes a recording.
//
// Usage:
//   node scan.mjs --project "<your clips folder>" --recordings "<recordings folder>"   the first time
//   node scan.mjs --project "<your clips folder>"            plain list
//   node scan.mjs --project "<your clips folder>" --json     list for other scripts
// The first time, --recordings is needed: it is written into a new settings.txt in the clips folder,
// and later runs read it from there. There is no default folder, so nothing is listed until the
// person has said where their recordings are. On later runs, --recordings overrides settings.txt
// for that run only.
import { readdirSync, statSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, extname } from 'node:path';
import { die, expandHome, readSettings, writeDefaultSettings, readLedger, madeAt, VIDEO_TYPES } from './lib.mjs';

const args = process.argv.slice(2);
const opt = (name) => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : undefined; };
if (args.includes('--help')) { console.log('Usage: node scan.mjs --project "<clips folder>" --recordings "<folder>" [--json]\n(--recordings is needed the first time; after that it is read from settings.txt)'); process.exit(0); }

const project = expandHome(opt('--project') || die('Say which clips folder: --project "<folder>"'));
const given = opt('--recordings');
const settingsFile = join(project, 'settings.txt');
// The recordings folder must come from the person: from --recordings, or from a recordings_folder
// line in settings.txt. Never a guess.
const saved = existsSync(settingsFile) && /^\s*recordings_folder\s*=\s*\S/m.test(readFileSync(settingsFile, 'utf8'));
if (!given && !saved) {
  die('A recordings folder is needed first. Ask where the recordings land, then run this again with\n' +
    `--recordings "<that folder>". It is saved in ${settingsFile}, so later runs don't need it.`);
}
if (given && !existsSync(expandHome(given))) die(`Recordings folder not found: ${expandHome(given)}`);
if (!existsSync(project)) mkdirSync(project, { recursive: true });
if (writeDefaultSettings(project)) {
  // put the folder the person named into the new settings file
  const text = readFileSync(settingsFile, 'utf8').replace(/^recordings_folder = .*$/m, () => `recordings_folder = ${expandHome(given)}`);
  writeFileSync(settingsFile, text);
  console.error(`Made ${settingsFile} (recordings folder: ${expandHome(given)}; start date: today). Change it there if you want older recordings looked at.`);
}

const s = readSettings(project);
const folder = expandHome(given || s.recordings_folder);
if (!existsSync(folder)) die(`Recordings folder not found: ${folder}`);
const startMs = s.start_date ? new Date(`${s.start_date}T00:00:00`).getTime() : 0;
const quietMs = Number(s.quiet_minutes || 30) * 60 * 1000;
const ledger = readLedger(join(project, 'recordings-ledger.md'));

const found = [];
const waiting = [];
for (const name of readdirSync(folder)) {
  if (name.startsWith('.')) continue;
  if (!VIDEO_TYPES.includes(extname(name).toLowerCase())) continue;
  const path = join(folder, name);
  const st = statSync(path);
  if (!st.isFile()) continue;
  const made = madeAt(path);
  if (made < startMs) continue;
  const seen = ledger.get(name);
  if (seen && seen.status !== 'failed') continue;
  if (Date.now() - st.mtimeMs < quietMs) { waiting.push(name); continue; }
  found.push({ name, path, made: new Date(made).toISOString(), retry: seen?.status === 'failed' });
}
found.sort((a, b) => a.made.localeCompare(b.made) || a.name.localeCompare(b.name));

if (args.includes('--json')) {
  console.log(JSON.stringify({ folder, recordings: found, still_recording: waiting }, null, 2));
} else {
  console.log(`Recordings folder: ${folder}`);
  if (!found.length) console.log('No new recordings.');
  found.forEach((r, i) => console.log(`${i + 1}. ${r.name}${r.retry ? '  (failed last time, trying again)' : ''}`));
  if (waiting.length) console.log(`Left for next run (changed in the last ${s.quiet_minutes} minutes): ${waiting.join(', ')}`);
}
