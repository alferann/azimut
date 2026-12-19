// Readable in every theme Paseo comes with: npm test
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { comeBack, dress, palette } from './look.ts'

// surface0, surface1, surface2, foregroundMuted, accent, foreground: packages/app/src/styles/theme.ts of Paseo 0.21.5
const THEMES = {
  light: ['#ffffff', '#fafafa', '#f4f4f5', '#71717a', '#20744A', '#1a1a1e'],
  dark: ['#181B1A', '#1E2120', '#272A29', '#A1A5A4', '#20744A', '#fafafa'],
  zinc: ['#18181b', '#1f1f22', '#27272a', '#a1a1aa', '#e4e4e7', '#fafafa'],
  midnight: ['#161820', '#1c1e27', '#252731', '#9a9db0', '#3b6fcf', '#fafafa'],
  claude: ['#1f1f1e', '#262523', '#2f2d2b', '#ada9a5', '#d97757', '#fafafa'],
  ghostty: ['#282c34', '#2f333d', '#383c48', '#c8ccd8', '#3570e0', '#fafafa'],
  nikus: ['#222222', '#262626', '#2f2e2c', '#9b968c', '#e1cd81', '#dad7cb'],
  black: ['#000000', '#0a0a0a', '#181818', '#a1a1aa', '#20744A', '#fafafa'],
}
const colorsOf = ([surface0, surface1, surface2, foregroundMuted, accent, foreground]: string[]) =>
  ({ surface0, surface1, surface2, foregroundMuted, accent, foreground, border: surface2 })

function luminance(hex: string): number {
  const [r, g, b] = [1, 3, 5].map(at => parseInt(hex.slice(at, at + 2), 16) / 255).map(c => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4))
  return 0.2126 * r + 0.7152 * g + 0.0722 * b
}
const contrast = (a: string, b: string) => {
  const [low, high] = [luminance(a), luminance(b)].sort((x, y) => x - y)
  return (high + 0.05) / (low + 0.05)
}

for (const [name, values] of Object.entries(THEMES)) {
  test(`text and states are readable in ${name}`, () => {
    const page = palette(colorsOf(values))
    assert.equal(page.scheme, name === 'light' ? 'light' : 'dark')
    for (const ground of [page.bg, page.panel, page.head]) {
      for (const text of ['ink', 'ink-2', 'done', 'active', 'review'] as const) {
        const value = contrast(page[text], ground)
        assert.ok(value >= 4.5, `${text} on ${ground}: ${value.toFixed(2)}`)
      }
      assert.ok(contrast(page.accent, ground) >= 3, `accent on ${ground}`)
    }
  })
}

test('puts the chosen theme and language on the page, and the colors of Paseo only with its own', () => {
  const html = '<html data-theme="neon"><head></head><p>data-theme="neon"</p>'
  const colors = colorsOf(THEMES.light)
  assert.equal(dress(html, { theme: 'graphite', lang: 'fr' }, colors), '<html data-theme="graphite" data-lang="fr"><head></head><p>data-theme="neon"</p>')
  assert.match(dress(html, { theme: 'paseo' }, colors), /^<html data-theme="paseo"><head><style>.*--bg: #ffffff;.*<\/style><\/head>/s)
})

test('puts the reader back where they were, whatever the name of the sheet', () => {
  const page = '<html lang="en" data-theme="paseo"><p>data-theme="neon"</p>'
  assert.equal(comeBack(page), page)
  const place = { view: 'timeline' as const, sheet: '"><script>&', y: 120, sheetY: 0, at: -12.5, open: [] }
  const back = comeBack(page, place)
  assert.equal(back, '<html lang="en" data-place="{&quot;view&quot;:&quot;timeline&quot;,&quot;sheet&quot;:&quot;\\&quot;>&lt;script>&amp;&quot;,&quot;y&quot;:120,&quot;sheetY&quot;:0,&quot;at&quot;:-12.5,&quot;open&quot;:[]}" data-theme="paseo"><p>data-theme="neon"</p>')
  const read = back.match(/data-place="([^"]*)"/)![1].replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&amp;/g, '&')
  assert.deepEqual(JSON.parse(read), place)
})
