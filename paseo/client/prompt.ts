// What the page says besides its look: where the reader is, and the command that was pressed
import type { PluginComposer, PluginComposerSelector, PluginWorkspaceLayout, PluginWorkspaceLayoutState } from '@getpaseo/plugin/client'
import { z } from 'zod'

const place = z.object({
  view: z.enum(['overview', 'timeline', 'versions']),
  sheet: z.string().max(200).nullable(),
  y: z.number(),
  sheetY: z.number(),
  at: z.number(), // the timeline: days before today, or pixels after it
  open: z.array(z.string().max(200)).max(100).default([]), // what is unfolded: versions, commits
})
export type Place = z.infer<typeof place>
export const placeMessage = z.object({ place })
export const readPlace = (state: unknown): Place | undefined => place.safeParse(state).data

// The page shows what is in the roadmap, which anyone may have written: only a command of Azimut, on one line, reaches a prompt
export const commandMessage = z.object({ command: z.string().regex(/^\/azimut[^\p{C}\p{Zl}\p{Zp}]{0,200}$/u) })

/** The page of all projects: where it is scrolled to, and the project that was pressed. */
export const scrollMessage = z.object({ place: z.object({ y: z.number() }) })
export const openMessage = z.object({ open: z.string().max(4096) })

type Layout = Pick<PluginWorkspaceLayoutState, 'panes' | 'tabs' | 'focusedTabId'>

/** The agent whose tab is shown: the focused one first, then the first pane that shows one. */
export function agentOnScreen({ panes, tabs, focusedTabId }: Layout): string | null {
  for (const id of [focusedTabId, ...panes.map(pane => pane.activeTabId)]) {
    const tab = tabs.find(tab => tab.id === id)
    if (tab?.panelId === 'paseo/agent' && typeof tab.params.agentId === 'string') return tab.params.agentId
  }
  return null
}

/** Writes the command in the prompt of the agent on screen, and never sends it. False when no agent is on screen.
 * Whoever asks, the page or the search, anything else than a command of Azimut is refused. */
export async function write(
  command: string,
  layout: Pick<PluginWorkspaceLayout, 'get'>,
  composers: (selector: PluginComposerSelector) => readonly Pick<PluginComposer, 'setPrompt' | 'focus'>[],
): Promise<boolean> {
  if (!commandMessage.safeParse({ command }).success) throw new Error(`/azimut ? ${JSON.stringify(command.slice(0, 80))}`)
  const agentId = agentOnScreen(layout.get())
  const [composer] = agentId ? composers({ agentId }) : []
  if (!composer) return false
  composer.setPrompt(command)
  await composer.focus({ selection: { start: command.length, end: command.length } }) // ready to type what is left: "/azimut idea "
  return true
}
