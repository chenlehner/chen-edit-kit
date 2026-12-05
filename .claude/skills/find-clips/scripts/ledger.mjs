#!/usr/bin/env node
// Writes one recording's line in recordings-ledger.md, so it is never read twice.
// If the recording already has a line (for example "failed" from last night), that line is replaced.
//
// Usage:
//   node ledger.mjs --project "<clips folder>" "<file name>" done "3 ideas in clip-ideas/2026-12-04.md"
//   node ledger.mjs --project "<clips folder>" "<file name>" skipped "private call with a friend"
//   node ledger.mjs --project "<clips folder>" "<file name>" failed "whisper stopped: out of disk space"
import { join } from 'node:path';
import { die, expandHome, writeLedgerLine, STATUSES } from './lib.mjs';

const args = process.argv.slice(2);
const p = args.indexOf('--project');
if (p < 0) die('Usage: node ledger.mjs --project "<clips folder>" "<file name>" <done|skipped|failed> "<note>"');
const project = expandHome(args[p + 1]);
const rest = args.filter((_, i) => i !== p && i !== p + 1);
const [name, status, note = ''] = rest;
if (!name || !STATUSES.includes(status)) die(`Status must be one of: ${STATUSES.join(', ')}`);
if (status !== 'done' && !note.trim()) die('A skipped or failed recording needs a reason in the note.');
console.log(writeLedgerLine(join(project, 'recordings-ledger.md'), name, status, note));
