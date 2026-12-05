// The headline: up to two lines in the headline band (y 300-560), centred on x 540.
// The second line is in the theme's accent colour.
import type {Theme} from './types';

const applyCase = (s: string, c: Theme['headline']['case']) => {
  if (c === 'upper') return s.toUpperCase();
  if (c === 'title') return s.replace(/\b([a-z])/g, (m) => m.toUpperCase());
  return s;
};

export const Headline = ({lines, theme}: {lines: string[]; theme: Theme}) => {
  const h = theme.headline;
  return (
    <div style={{position: 'absolute', left: 90, width: 900, top: 330, textAlign: 'center'}}>
      {lines.slice(0, 2).map((line, i) => (
        <div
          key={i}
          style={{
            fontFamily: `'${theme.fonts.headline}', sans-serif`,
            fontWeight: h.weight,
            fontSize: h.size,
            lineHeight: 1.1,
            whiteSpace: 'nowrap',
            color: i === 0 ? theme.colors.text : theme.colors.accent,
          }}
        >
          {applyCase(line, h.case)}
        </div>
      ))}
    </div>
  );
};
