import { expect, test } from 'claude-code/testing'

const feature = { area: 'a', goal: 'Why', review: null, steps: [0, 0], next: null, open: 0, ready: false, unmerged: [], command: null }
const PROJECT = {
  lang: 'en', project: 'demo', areas: [{ id: 'a', title: 'Log' }], to_release: 2, unpushed: 0, uncommitted: 0, problems: [],
  features: [
    { ...feature, id: 'photos', title: 'Photos', status: 'active', steps: [1, 2], next: 'Upload' },
    { ...feature, id: 'export', title: 'Export', status: 'planned', command: '/azimut:discuss export' },
  ],
}
const RUN = { command: 'azimut-pane', args: '', origin: { kind: 'composer' }, presentation: { isFullscreen: true, columns: 150 } } as const
const PANE = {
  plugin: 'azimut', component: 'Pane', requestId: 'azimut',
  props: { title: 'Azimut', isFocused: false, bodyColumns: 50, placement: 'dock', scroll: { offset: 0, bodyRows: 30 }, view: {} },
} as const

test('the pane shows the roadmap, opens a feature and prepares its command', async ($, on) => {
  const filled: string[] = []
  on('session.root', () => ({ value: '/demo' }))
  on('process.run', () => ({ value: { exitCode: 0, stdout: JSON.stringify(PROJECT), stderr: '', isStdoutTruncated: false, isStderrTruncated: false } }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('prompt.fill', (_, e) => { filled.push(e.text); return { isFilled: true } })
  await $.command.run(RUN)

  for (const surface of ['terminal', 'desktop'] as const) {
    const ui = await $.ui.mount({ ...PANE, surface })
    expect(await ui.find({ type: 'Text', text: /2 commits to release/ })).toBeDefined()
    await ui.press({ key: 'next:export' })
    await ui.press({ key: 'next:export:go' })
    expect(filled.at(-1)).toBe('/azimut:discuss export')
    await ui.press({ key: 'next:export' })
    await ui.unmount()
  }
})

test('a project without a roadmap says so', async ($, on) => {
  on('session.root', () => ({ value: '/demo' }))
  on('process.run', () => ({ value: { exitCode: 2, stdout: '', stderr: 'No roadmap.toml in /demo\n', isStdoutTruncated: false, isStderrTruncated: false } }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  await $.command.run(RUN)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  expect((await ui.find({ type: 'Text', text: /No roadmap/ }))?.text).toBe('No roadmap.toml in /demo')
  await ui.unmount()
})
