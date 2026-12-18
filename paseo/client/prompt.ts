// What the page says besides its look: where the reader is, and the command that was pressed
import type { PluginComposer, PluginComposerSelector, PluginWorkspaceLayout, PluginWorkspaceLayoutState } from '@getpaseo/plugin/client'
import { z } from 'zod'

const place = z.object({
  view: z.enum(['overview', 'timeline', 'versions']),
  sheet: z.string().max(200).nullable(),
  y: z.number(),
  sheetY: z.number(),
  at: z.number(), // the timeline: days before today, or pixels after it
})
export type Place = z.infer<typeof place>
export const placeMessage = z.object({ place })
export const readPlace = (state: unknown): Place | undefined => place.safeParse(state).data

// The page shows what is in the roadmap, which anyone may have written: only a command of Azimut, on one line, reaches a prompt
export const commandMessage = z.object({ command: z.string().regex(/^\/azimut[^\n\r]{0,200}$/) })

type Layout = Pick<PluginWorkspaceLayoutState, 'panes' | 'tabs' | 'focusedTabId'>

/** The agent whose tab is shown: the focused one first, then the first pane that shows one. */
export function agentOnScreen({ panes, tabs, focusedTabId }: Layout): string | null {
  for (const id of [focusedTabId, ...panes.map(pane => pane.activeTabId)]) {
    const tab = tabs.find(tab => tab.id === id)
    if (tab?.panelId === 'paseo/agent' && typeof tab.params.agentId === 'string') return tab.params.agentId
  }
  return null
}

/** Writes the command in the prompt of the agent on screen, and never sends it. False when no agent is on screen. */
export async function write(
  command: string,
  layout: Pick<PluginWorkspaceLayout, 'get'>,
  composers: (selector: PluginComposerSelector) => readonly Pick<PluginComposer, 'setPrompt' | 'focus'>[],
): Promise<boolean> {
  const agentId = agentOnScreen(layout.get())
  const [composer] = agentId ? composers({ agentId }) : []
  if (!composer) return false
  composer.setPrompt(command)
  await composer.focus({ selection: { start: command.length, end: command.length } }) // ready to type what is left: "/azimut idea "
  return true
}
