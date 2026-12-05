import {CalculateMetadataFunction, Composition, staticFile} from 'remotion';
import {Short} from './Short';
import {totalFrames, FPS} from './timing';
import type {FullProps, ShortProps} from './types';

// Fill in anything the props leave out from public/<short>/props.json, which
// tools/prepare.mjs writes, then set the length to match the voice.
const calculateMetadata: CalculateMetadataFunction<ShortProps> = async ({props, abortSignal}) => {
  let full = props;
  if (!props.words || !props.spec || !props.theme || !props.cam || !props.voice) {
    const res = await fetch(staticFile(`${props.short}/props.json`), {signal: abortSignal});
    if (!res.ok) {
      throw new Error(`No props for "${props.short}". Run ./preview.sh ${props.short} or ./render.sh first.`);
    }
    full = {...(await res.json()), ...Object.fromEntries(Object.entries(props).filter(([, v]) => v !== undefined))};
  }
  return {
    durationInFrames: totalFrames((full as FullProps).words),
    props: full,
    defaultOutName: props.short,
  };
};

export const RemotionRoot = () => {
  return (
    <Composition
      id="Short"
      component={Short}
      durationInFrames={600}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{short: 'example-short'} as ShortProps}
      calculateMetadata={calculateMetadata}
    />
  );
};
