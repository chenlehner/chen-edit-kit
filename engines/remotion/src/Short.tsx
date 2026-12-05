// One vertical talking-head Short: headline, a big face window, captions in a strip under it,
// and the Short's own example visual that cuts in over the face and back out on spoken phrases.
// Laid out on the kit's phone safe zones (safe-zones/SAFE-ZONES.md):
//   headline y 300-560, stage y 560-1240 centred on x 540, captions y 1120-1400,
//   every readable word inside x 90-990 and left of x 880 from y 700 down.
import {Audio} from '@remotion/media';
import {AbsoluteFill, staticFile, useCurrentFrame} from 'remotion';
import {Captions} from './Captions';
import {FaceWindow, stageBox} from './FaceWindow';
import {Headline} from './Headline';
import {VisualCard} from './VisualCard';
import {beatFrame} from './timing';
import type {FullProps, ShortProps} from './types';

export const Short = (raw: ShortProps) => {
  const props = raw as FullProps;
  const frame = useCurrentFrame();
  const {theme, spec, words} = props;
  if (!spec || !theme || !words) return null;

  // Every beat's frame, and the moments the visual cuts in and out.
  const timed = spec.beats.map((b) => ({...b, frame: beatFrame(words.words, b)}));
  const steps: Record<string, number> = {};
  timed.forEach((b) => {
    if (b.name) steps[b.name] = b.frame;
  });
  const cuts = timed.filter((b) => b.cut).sort((a, b) => a.frame - b.frame);
  let lastIn: number | null = null;
  for (const c of cuts) {
    if (c.frame > frame) break;
    lastIn = c.cut === 'in' ? c.frame : null;
  }

  const box = stageBox(theme);
  return (
    <AbsoluteFill style={{backgroundColor: theme.colors.background, fontFamily: `'${theme.fonts.body}', sans-serif`}}>
      <Headline lines={spec.headline} theme={theme} />
      <FaceWindow src={staticFile(props.cam)} theme={theme} face={spec.face} box={box} />
      {lastIn !== null ? (
        <VisualCard
          name={spec.visual}
          theme={theme}
          box={box}
          steps={steps}
          cutInFrame={lastIn}
          label={spec.exampleLabel ?? null}
        />
      ) : null}
      <Captions words={words.words} theme={theme} keyWords={spec.keyWords ?? []} box={box} />
      <Audio src={staticFile(props.voice)} />
    </AbsoluteFill>
  );
};
