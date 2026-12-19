// Puts the chosen theme and language on the page. "paseo" only exists here: azimut.py knows nothing about it.
import type { PluginTheme } from '@getpaseo/plugin'

import type { Look } from '../shared/look'
import type { Place } from './prompt'

type Colors = Pick<PluginTheme['colors'], 'surface0' | 'surface1' | 'surface2' | 'border' | 'foreground' | 'foregroundMuted' | 'accent'>

const channels = (hex: string) => [1, 3, 5].map(at => parseInt(hex.slice(at, at + 2), 16))
const isHex = (color: string) => /^#[0-9a-f]{6}/i.test(color)

/** `share` of the first color, the rest of the second. A color that is not #rrggbb stays as it is. */
function mix(color: string, other: string, share: number): string {
  if (!isHex(color) || !isHex(other)) return color
  const second = channels(other)
  return `#${channels(color).map((value, i) => Math.round(value * share + second[i] * (1 - share)).toString(16).padStart(2, '0')).join('')}`
}

/** The colors of the page, from those of Paseo. The states keep their hue, darker on a light background. */
export function palette(colors: Colors) {
  const { surface0, surface1, surface2, border, foreground, foregroundMuted, accent } = colors
  const [red, green, blue] = isHex(surface0) ? channels(surface0) : [0, 0, 0]
  const light = red * 0.299 + green * 0.587 + blue * 0.114 > 140
  const states = light ? { done: '#0d6f8a', active: '#b5206c', review: '#855700' } : { done: '#4dbbd6', active: '#f682b8', review: '#e5ab41' }
  return {
    scheme: light ? 'light' : 'dark',
    bg: surface0, panel: surface1, head: surface2, raise: surface2, side: surface0,
    line: border, 'line-2': mix(border, foreground, 0.8),
    ink: foreground, 'ink-2': mix(foregroundMuted, foreground, 0.85),
    accent: mix(accent, foreground, 0.6),
    ...states,
  }
}

function paseoStyle(colors: Colors): string {
  const { scheme, ...values } = palette(colors)
  const variables = Object.entries(values).map(([name, value]) => `--${name}: ${value};`).join(' ')
  return `<style>[data-theme=paseo] {
  color-scheme: ${scheme}; ${variables}
  --title: Inter, system-ui, "Segoe UI", sans-serif; --label: var(--title);
  scrollbar-color: var(--line-2) transparent;
  body { background: var(--bg); }
  .mono { font-variant-numeric: tabular-nums; }
  .panel { border-radius: 10px; overflow: clip; }
  :is(.panel, dialog)::before, .panel::after { display: none; }
  .cells i { height: 6px; border-radius: 99px; }
  .cells i.active { box-shadow: none; }
  #parts .bar i { border-radius: 99px; }
  :is(.button, .warn, #tip, #body pre, #body img) { border-radius: 6px; }
  :is(.task, .chip) { border-radius: 6px; }
  dialog { border-radius: 12px; box-shadow: 0 12px 48px #0005; }
  dialog::backdrop { background: #0008; }
  :is(#body h3, #news h2) { color: var(--ink); }
  @media (max-width: 520px) { dialog { border-radius: 0; } }
}</style>`
}

const attribute = (text: string) => text.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;')

/** The page, starting where the reader was: it is loaded again each time the project changes. */
export const comeBack = (page: string, place?: Place): string =>
  place ? page.replace(/data-theme="/, () => `data-place="${attribute(JSON.stringify(place))}" data-theme="`) : page

export function dress(html: string, { theme, lang }: Look, colors: Colors): string {
  const page = html.replace(/data-theme="[^"]*"/, `data-theme="${theme}"${lang ? ` data-lang="${lang}"` : ''}`)
  return theme === 'paseo' ? page.replace('</head>', () => `${paseoStyle(colors)}</head>`) : page
}
