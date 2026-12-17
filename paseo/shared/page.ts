import { defineRpc } from '@getpaseo/plugin'
import { z } from 'zod'

// What keeps the page from being shown. The app puts it into words, in its own language.
const reading = z.union([
  z.object({ html: z.string() }),
  z.object({ problem: z.enum(['python', 'missing', 'broken', 'other']), detail: z.string() }),
])
export type Reading = z.infer<typeof reading>
export type Problem = Extract<Reading, { problem: string }>['problem']

export const pageRpc = defineRpc({
  name: 'page.read',
  // The id of a workspace, never a path: the machine looks the folder up itself
  input: z.object({ workspaceId: z.string() }),
  output: reading,
})
