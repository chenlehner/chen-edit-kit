// The face window: the camera picture (1080x608, made by cut.py) filling a rounded window
// centred in the stage, with the whole head inside. A very slow push in runs the whole Short.
import {Video} from '@remotion/media';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import type {ShortSpec, Theme} from './types';

export type Box = {left: number; top: number; width: number; height: number; radius: number};

// The window sits centred on x 540, starting at the top of the stage (y 560).
export const stageBox = (theme: Theme): Box => {
  const {width, height, radius} = theme.faceWindow;
  return {left: Math.round(540 - width / 2), top: 560, width, height, radius};
};

// fitCam from the HyperFrames engine: fill the box and keep the head in it.
// x is where the face sits across the camera picture (0-1080, 540 is the middle),
// y is where the middle of the head sits down it (0-608), zoom above 1 makes the head bigger.
const fitCam = (boxW: number, boxH: number, fx = 540, extra = 1, fy = 304) => {
  const k = Math.max(boxW / 1080, boxH / 608) * extra;
  const half = boxW / 2 / k;
  const x = Math.min(1080 - half, Math.max(half, fx));
  const halfH = boxH / 2 / k;
  const y = Math.min(608 - halfH, Math.max(halfH, fy));
  return {width: 1080 * k, height: 608 * k, left: boxW / 2 - x * k, top: boxH / 2 - y * k};
};

export const FaceWindow = ({src, theme, face, box}: {src: string; theme: Theme; face: ShortSpec['face']; box: Box}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const pos = fitCam(box.width, box.height, face?.x ?? 540, face?.zoom ?? 1.5, face?.y ?? 270);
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
        background: '#111',
        boxShadow: `0 0 0 5px ${theme.colors.text}`,
      }}
    >
      <div
        style={{
          position: 'absolute',
          inset: 0,
          transformOrigin: '50% 40%',
          scale: interpolate(frame, [0, durationInFrames], [1, 1.05], {extrapolateRight: 'clamp'}),
        }}
      >
        <Video src={src} muted objectFit="fill" style={{position: 'absolute', ...pos}} />
      </div>
    </div>
  );
};
