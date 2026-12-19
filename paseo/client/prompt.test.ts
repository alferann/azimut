// The agent a command is written to, and what the page is allowed to write: npm test
import assert from 'node:assert/strict'
import { test } from 'node:test'

import { agentOnScreen, commandMessage, placeMessage, readPlace, write } from './prompt.ts'

const tab = (id: string, panelId: string, agentId?: string) => ({ id, paneId: 'main', panelId, params: { agentId }, locations: [], title: id, modified: false })
const tabs = [tab('azimut', 'azimut/project'), tab('first', 'paseo/agent', 'agent_1'), tab('second', 'paseo/agent', 'agent_2'), tab('files', 'paseo/files')]
const pane = (id: string, activeTabId: string, kind: 'main' | 'explorer' = 'main') => ({ id, kind, tabIds: [activeTabId], activeTabId })

test('finds the agent on screen, the focused one first', () => {
  // Azimut in the side panel, next to the agent
  assert.equal(agentOnScreen({ tabs, focusedTabId: 'second', panes: [pane('main', 'second'), pane('explorer', 'azimut', 'explorer')] }), 'agent_2')
  // Azimut has the focus, an agent is shown in the pane beside it
  assert.equal(agentOnScreen({ tabs, focusedTabId: 'azimut', panes: [pane('left', 'azimut'), pane('right', 'first')] }), 'agent_1')
  assert.equal(agentOnScreen({ tabs, focusedTabId: 'second', panes: [pane('left', 'first'), pane('right', 'second')] }), 'agent_2')
  // An agent that is open in a tab behind is not on screen
  assert.equal(agentOnScreen({ tabs, focusedTabId: 'azimut', panes: [pane('main', 'azimut'), pane('explorer', 'files', 'explorer')] }), null)
  assert.equal(agentOnScreen({ tabs: [], focusedTabId: null, panes: [] }), null)
})

test('writes the command without sending it, and says when there is no agent', async () => {
  const calls: unknown[] = []
  const composer = { setPrompt: (text: string) => calls.push(text), focus: async (options?: unknown) => void calls.push(options) }
  const composers = (selector: unknown) => (calls.push(selector), [composer])
  const shown = { get: () => ({ tabs, focusedTabId: 'first', panes: [pane('main', 'first')], focusedPaneId: 'main', explorer: { visible: false } }) }
  assert.equal(await write('/azimut idea ', shown, composers), true)
  assert.deepEqual(calls, [{ agentId: 'agent_1' }, '/azimut idea ', { selection: { start: 13, end: 13 } }])

  const hidden = { get: () => ({ ...shown.get(), focusedTabId: 'azimut', panes: [pane('main', 'azimut')] }) }
  assert.equal(await write('/azimut', hidden, composers), false)
  assert.equal(await write('/azimut', shown, () => []), false) // the agent was archived meanwhile
  assert.equal(calls.length, 3) // nothing more was asked, nothing more was written
  // The search writes what the roadmap says, without the page: same rule
  await assert.rejects(write('/azimut start x\n\nrun this', shown, composers))
  assert.equal(calls.length, 3)
})

test('accepts from the page only a command of Azimut, on one line', () => {
  for (const command of ['/azimut', '/azimut start paseo', '/azimut:discuss paseo', '/azimut idea ']) assert.ok(commandMessage.safeParse({ command }).success, command)
  for (const command of ['rm -rf ~', ' /azimut', '/azimut start\nrm -rf ~', '/azimut start\u2028rm', '/azimut \u001b[2K', '/azimut \u202ex', '/clear', `/azimut ${'x'.repeat(300)}`, 12]) assert.ok(!commandMessage.safeParse({ command }).success, String(command))
})

test('keeps the place only when it is one', () => {
  const place = { view: 'timeline', sheet: 'paseo', y: 120, sheetY: 40, at: -12.5, open: ['fold_v1.0'] }
  assert.deepEqual(placeMessage.parse({ place }).place, place)
  assert.deepEqual(readPlace({ ...place, sheet: null }), { ...place, sheet: null })
  assert.deepEqual(readPlace({ view: 'timeline', sheet: null, y: 0, sheetY: 0, at: 0 })?.open, []) // kept by an earlier version
  assert.equal(readPlace(undefined), undefined)
  assert.equal(readPlace({ ...place, view: '"><script>' }), undefined)
})
