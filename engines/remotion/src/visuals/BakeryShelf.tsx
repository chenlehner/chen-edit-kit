// The made-up bakery example: a shelf of three trays. The croissants sell out one by one, the
// empty tray shakes, a "sold out" sign drops onto it, three regulars turn up and a clock says
// when to come back. Each animation starts on a named beat from example-short/short.json.
// Drawn for a 790x660 card. Everything readable sits between card x 45 and 725.
import {Easing, interpolate, interpolateColors, useCurrentFrame} from 'remotion';
import {FPS} from '../timing';
import type {VisualProps} from './index';

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const s = (sec: number) => Math.round(sec * FPS);
const LABEL = '#6B5A49';
const INK = '#2B211A';
const SIGN = '#FFFDF8';

// fade/move from a to b over dur seconds starting at frame f
const tween = (frame: number, f: number, dur: number, a: number, b: number, easing?: (t: number) => number) =>
  interpolate(frame, [f, f + Math.max(1, s(dur))], [a, b], {...clamp, easing});

const Loaf = ({i, gone}: {i: number; gone: number}) => (
  <div
    style={{
      position: 'absolute',
      left: 16 + (i % 3) * 62,
      top: 40 + Math.floor(i / 3) * 90,
      width: 56,
      height: 44,
      borderRadius: '50% 50% 42% 42%',
      background: '#E2A95A',
      boxShadow: 'inset 0 -8px 0 #C98A3C',
      opacity: 1 - gone,
      scale: String(1 - 0.6 * gone),
    }}
  />
);

export const BakeryShelf = ({theme, steps}: VisualProps) => {
  const frame = useCurrentFrame();
  const never = 1e9;
  const st = (k: string) => steps[k] ?? never;

  // the croissants go, one every 0.11 s
  const goneFor = (i: number) => tween(frame, st('sellsOut') + s(0.11 * i), 0.2, 0, 1, Easing.in(Easing.quad));
  // the empty tray shakes its head: three small bumps
  const shakeT = (frame - st('empty')) / FPS;
  const shake = shakeT >= 0 && shakeT <= 0.42 ? 8 * Math.abs(Math.sin((Math.PI * shakeT) / 0.14)) : 0;
  // the sign drops onto the tray, then fades back when "an empty tray" is said again
  const signIn = tween(frame, st('sign'), 0.45, 0, 1, Easing.out(Easing.back(1.8)));
  const signOpacity = Math.min(tween(frame, st('sign'), 0.2, 0, 1), tween(frame, st('signFades'), 0.3, 1, 0.12));
  // "back tomorrow" lights up
  const lit = tween(frame, st('backTomorrow'), 0.25, 0, 1);
  // three regulars, then the clock
  const reg = (i: number) => tween(frame, st('regulars') + s(0.15 + 0.14 * i), 0.3, 0, 1, Easing.out(Easing.back(2)));
  const clock = tween(frame, st('clock'), 0.35, 0, 1, Easing.out(Easing.cubic));

  const font = `'${theme.fonts.body}', sans-serif`;
  const trays = [
    {left: 45, label: 'CROISSANTS'},
    {left: 290, label: 'SOURDOUGH'},
    {left: 535, label: 'ROLLS'},
  ];
  return (
    <div style={{position: 'absolute', inset: 0, background: '#FFF9EC', fontFamily: font}}>
      {trays.map((t, ti) => (
        <div key={ti} style={{position: 'absolute', top: 70, left: t.left, width: 210, height: 276}}>
          <div style={{fontWeight: 700, fontSize: 30, lineHeight: '36px', letterSpacing: 2, textAlign: 'center', color: LABEL}}>
            {t.label}
          </div>
          <div
            style={{
              position: 'absolute',
              left: 0,
              top: 46,
              width: 210,
              height: 230,
              borderRadius: 16,
              background: '#8A5A33',
              boxShadow: 'inset 0 -12px 0 rgba(0,0,0,.18)',
              translate: ti === 0 ? `${shake}px 0px` : undefined,
            }}
          >
            {Array.from({length: 6}, (_, i) => (
              <Loaf key={i} i={i} gone={ti === 0 ? goneFor(i) : 0} />
            ))}
          </div>
          {ti === 0 ? (
            <div
              style={{
                position: 'absolute',
                left: 12,
                top: 92,
                width: 186,
                height: 128,
                borderRadius: 10,
                background: SIGN,
                boxShadow: '0 8px 0 rgba(0,0,0,.25)',
                textAlign: 'center',
                opacity: signOpacity,
                translate: `0px ${interpolate(signIn, [0, 1], [-70, 0])}px`,
                rotate: `${interpolate(signIn, [0, 1], [-12, -3])}deg`,
              }}
            >
              <div style={{fontWeight: 700, fontSize: 40, lineHeight: '48px', letterSpacing: 2, color: theme.colors.accent, marginTop: 12}}>
                SOLD OUT
              </div>
              <div
                style={{
                  display: 'inline-block',
                  fontWeight: 700,
                  fontSize: 30,
                  lineHeight: '40px',
                  color: INK,
                  padding: '0 8px',
                  borderRadius: 6,
                  background: interpolateColors(lit, [0, 1], [SIGN, theme.colors.punch]),
                }}
              >
                Back at 7 am
              </div>
            </div>
          ) : null}
        </div>
      ))}
      <div style={{position: 'absolute', left: 30, top: 352, width: 710, height: 14, borderRadius: 7, background: '#5E3D22'}} />
      {[45, 115, 185].map((left, i) => (
        <div
          key={i}
          style={{position: 'absolute', top: 420, left, width: 54, height: 60, opacity: Math.min(1, reg(i)), translate: `0px ${16 * (1 - reg(i))}px`}}
        >
          <div style={{position: 'absolute', left: 12, top: 0, width: 30, height: 30, borderRadius: '50%', background: INK}} />
          <div style={{position: 'absolute', left: 0, top: 33, width: 54, height: 27, borderRadius: '20px 20px 0 0', background: INK}} />
        </div>
      ))}
      <div
        style={{
          position: 'absolute',
          left: 270,
          top: 420,
          height: 60,
          padding: '0 22px',
          borderRadius: 30,
          background: INK,
          color: theme.colors.background,
          fontWeight: 700,
          fontSize: 32,
          lineHeight: '60px',
          letterSpacing: 1,
          whiteSpace: 'nowrap',
          opacity: clock,
          translate: `${-20 * (1 - clock)}px 0px`,
        }}
      >
        Back at 7:00 the next day
      </div>
    </div>
  );
};
