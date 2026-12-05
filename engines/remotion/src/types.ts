// The shapes of the files this engine reads. Built for the video kit's Remotion engine.

// What words.py writes: the length of the voice and every word with its start and end second.
export type Word = {t: string; s: number; e: number};
export type Words = {dur: number; words: Word[]};

// A style. Another part of the kit writes themes in exactly this shape.
export type Theme = {
  name: string;
  colors: {background: string; text: string; accent: string; punch: string};
  fonts: {headline: string; body: string};
  headline: {size: number; case: 'upper' | 'title' | 'sentence'; weight: number};
  captions: {
    position: 'bottom-strip' | 'center';
    wordsPerCaption: number;
    case: string;
    highlightColor: string;
    box: boolean;
  };
  pacing: {cutsPer10s: number; wordsPerSecond: number};
  faceWindow: {width: number; height: number; radius: number};
  notes: string;
};

// One moment in the Short, anchored to a phrase the speaker says.
// cut "in" puts the visual over the face, cut "out" goes back to the face.
// name lets the visual start one of its own animations at that moment.
export type Beat = {
  at: string;
  nth?: number;
  fallback: number;
  cut?: 'in' | 'out';
  name?: string;
};

// short.json: what one Short says and shows.
export type ShortSpec = {
  headline: string[];
  visual: string;
  beats: Beat[];
  exampleLabel?: string | null;
  keyWords?: string[];
  face?: {x?: number; zoom?: number; y?: number};
  theme?: string;
  assets?: string;
};

export type ShortProps = {
  short: string;
  cam?: string;
  voice?: string;
  words?: Words;
  spec?: ShortSpec;
  theme?: Theme;
};

export type FullProps = Required<ShortProps>;
