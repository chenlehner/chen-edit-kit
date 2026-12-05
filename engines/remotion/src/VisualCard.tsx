// The card that holds the Short's example visual. It is the same box as the face window, so it
// cuts in over the face and back out: a hard cut with a very small settle, no fade.
// The "Example recreated for this video" line sits inside the card, under the visual, at 28 px.
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import type {Box} from './FaceWindow';
import type {Theme} from './types';
import {visuals} from './visuals';

export const VisualCard = ({
  name,
  theme,
  box,
  steps,
  cutInFrame,
  label,
}: {
  name: string;
  theme: Theme;
  box: Box;
  steps: Record<string, number>;
  cutInFrame: number;
  label: string | null;
}) => {
  const frame = useCurrentFrame();
  const Visual = visuals[name];
  if (!Visual) throw new Error(`No visual named "${name}". The names in src/visuals/index.ts are: ${Object.keys(visuals).join(', ')}`);
  return (
    <div
      style={{
        position: 'absolute',
        left: box.left,
        top: box.top,
        width: box.width,
        height: box.height,
        borderRadius: box.radius,
        overflow: 'hidden',
        background: '#FFFFFF',
        boxShadow: `0 0 0 5px ${theme.colors.text}`,
        scale: interpolate(frame, [cutInFrame, cutInFrame + 5], [0.97, 1], {
          easing: Easing.out(Easing.quad),
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        }),
      }}
    >
      <Visual theme={theme} steps={steps} width={box.width} height={box.height} />
      {label ? (
        <div
          style={{
            position: 'absolute',
            left: 45,
            width: box.width - 110,
            top: box.height - 82,
            textAlign: 'center',
            fontFamily: `'${theme.fonts.body}', sans-serif`,
            fontWeight: 700,
            fontSize: 28,
            lineHeight: '34px',
            letterSpacing: 2,
            color: theme.colors.text,
            opacity: 0.75,
            textTransform: 'uppercase',
          }}
        >
          {label}
        </div>
      ) : null}
    </div>
  );
};
