// Every Short gets its own visual. Add the new one's file to this folder and its name here,
// then use that name as "visual" in the Short's short.json.
import type React from 'react';
import type {Theme} from '../types';
import {BakeryShelf} from './BakeryShelf';

export type VisualProps = {
  theme: Theme;
  // the frame each named beat in short.json happens on
  steps: Record<string, number>;
  width: number;
  height: number;
};

export const visuals: Record<string, React.FC<VisualProps>> = {
  'bakery-shelf': BakeryShelf,
};
