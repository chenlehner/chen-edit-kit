// Find when a phrase is spoken, and split the words into captions.
// The same rules as the HyperFrames engine's shared/lib.js, so both engines time things alike.
import type {Beat, Word, Words} from './types';

export const FPS = 30;
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9%']/g, '');

// The second a phrase starts, minus a small lead, or null if it is not in the words.
export const at = (words: Word[], phrase: string, nth = 0, lead = 0.1): number | null => {
  const toks = words.map((w) => norm(w.t));
  const ph = phrase.split(/\s+/).map(norm).filter(Boolean);
  let left = nth;
  for (let i = 0; i <= toks.length - ph.length; i++) {
    if (ph.every((p, j) => toks[i + j] === p)) {
      if (left-- === 0) return Math.max(0, words[i].s - lead);
    }
  }
  return null;
};

// The frame a beat happens on: the phrase if it is found, otherwise the fallback second.
export const beatFrame = (words: Word[], b: Beat): number => {
  const t = at(words, b.at, b.nth ?? 0);
  return Math.round((t === null ? b.fallback : t) * FPS);
};

// The Short's length in frames: the voice, rounded down to a whole frame, so it ends on a hard cut.
export const totalFrames = (w: Words) => Math.max(1, Math.floor(w.dur * FPS));

// Caption chunks: a chunk closes at maxWords, at maxChars, or at punctuation.
// A lone last word joins the chunk before it when there is room.
export const chunks = (words: Word[], maxWords = 3, maxChars = 18): Word[][] => {
  const out: Word[][] = [];
  let cur: Word[] = [];
  const txt = (c: Word[]) => c.map((x) => x.t).join(' ');
  for (const w of words) {
    cur.push(w);
    if (cur.length >= maxWords || txt(cur).length >= maxChars || /[.,?!:]$/.test(w.t)) {
      out.push(cur);
      cur = [];
    }
  }
  if (cur.length) out.push(cur);
  const merged: Word[][] = [];
  for (const c of out) {
    const last = merged[merged.length - 1];
    if (last && c.length === 1 && (txt(last) + ' ' + c[0].t).length <= maxChars + 4) {
      merged[merged.length - 1] = last.concat(c);
    } else merged.push(c);
  }
  return merged;
};
