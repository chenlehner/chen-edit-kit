// Captions in the speaker's exact words, a few at a time, under the face window and never over it.
// "bottom-strip" puts them in a strip at y 1250-1390; "center" centres them in the space between
// the face window and y 1400. Key words are drawn in the theme's highlight colour.
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import type {Box} from './FaceWindow';
import {chunks, FPS} from './timing';
import type {Theme, Word} from './types';

const snap = (t: number) => Math.round(t * FPS);
const bare = (t: string) => t.toLowerCase().replace(/[^a-z0-9%'-]/g, '');

export const Captions = ({words, theme, keyWords, box}: {words: Word[]; theme: Theme; keyWords: string[]; box: Box}) => {
  const frame = useCurrentFrame();
  const c = theme.captions;
  const groups = chunks(words, c.wordsPerCaption, 18);
  const keys = new Set(keyWords.map(bare));
  const upper = c.case === 'upper';
  const lower = c.case === 'lower';

  // which chunk is on screen now: from one frame before its first word until 0.6 s after its
  // last word, or until the next chunk starts
  let current: Word[] | null = null;
  let shownAt = 0;
  // the box behind the captions shows only while a caption does, so frame 0 (the thumbnail)
  // never has an empty box on it. A gap of two frames or less between captions keeps the box,
  // so it does not blink.
  let boxOn = false;
  let lastEnd = -1e9;
  for (let i = 0; i < groups.length; i++) {
    const g = groups[i];
    const t0 = snap(Math.max(0, g[0].s - 1 / FPS));
    const next = groups[i + 1] ? groups[i + 1][0].s - 1 / FPS : 1e9;
    const t1 = snap(Math.min(next, g[g.length - 1].e + 0.6));
    if (t1 <= t0) continue;
    if (frame >= t0 && frame < t1) {
      current = g;
      shownAt = t0;
      boxOn = true;
    } else if (frame >= lastEnd && frame < t0 && t0 - lastEnd <= 2) {
      boxOn = true;
    }
    lastEnd = t1;
  }
  if (!boxOn) return null;

  const strip = c.position === 'bottom-strip';
  const top = strip ? 1250 : box.top + box.height + 30;
  const height = strip ? 140 : Math.max(120, 1400 - (box.top + box.height + 30));
  const rise = interpolate(frame, [shownAt, shownAt + 4], [14, 0], {
    easing: Easing.out(Easing.quad),
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <div
      style={{
        position: 'absolute',
        left: 200,
        top,
        width: 680,
        height,
        borderRadius: 22,
        background: c.box ? theme.colors.text : 'transparent',
      }}
    >
      {current ? (
        <div
          style={{
            position: 'absolute',
            left: 24,
            right: 24,
            top: '50%',
            translate: `0px calc(-50% + ${rise}px)`,
            textAlign: 'center',
            fontFamily: `'${theme.fonts.body}', sans-serif`,
            fontWeight: 700,
            fontSize: 58,
            lineHeight: 1.1,
            letterSpacing: 0.5,
            color: c.box ? theme.colors.background : theme.colors.text,
          }}
        >
          {current.map((w, i) => {
            const t = upper ? w.t.toUpperCase() : lower ? w.t.toLowerCase() : w.t;
            return (
              <span key={i} style={keys.has(bare(w.t)) ? {color: c.highlightColor} : undefined}>
                {i ? ' ' : ''}
                {t}
              </span>
            );
          })}
        </div>
      ) : null}
    </div>
  );
};
