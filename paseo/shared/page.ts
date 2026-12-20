import { defineRpc } from '@getpaseo/plugin'
import { z } from 'zod'

// What keeps the page from being shown. The app puts it into words, in its own language.
export const trouble = z.object({ problem: z.enum(['python', 'missing', 'broken', 'other']), detail: z.string() })
export const reading = z.union([z.object({ html: z.string() }), trouble])
const next = z.union([z.object({ command: z.string() }), trouble])
export type Trouble = z.infer<typeof trouble>
export type Reading = z.infer<typeof reading>
export type Next = z.infer<typeof next>
export type Problem = Trouble['problem']

export const pageRpc = defineRpc({
  name: 'page.read',
  // The id of a workspace, never a path: the machine looks the folder up itself
  input: z.object({ workspaceId: z.string() }),
  output: reading,
})

/** The command that moves the project forward, the one `/azimut:progress` gives. */
export const nextRpc = defineRpc({ name: 'command.next', input: z.object({ workspaceId: z.string() }), output: next })
