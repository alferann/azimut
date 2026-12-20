import { defineRpc } from '@getpaseo/plugin'
import { z } from 'zod'

import { reading, trouble } from './page'

const badge = z.object({ title: z.string(), open: z.number(), steps: z.tuple([z.number(), z.number()]) })
export type Badge = z.infer<typeof badge>

/** What each workspace of the machine shows in the sidebar, all in one request. Null for nothing to say. */
export const badgesRpc = defineRpc({
  name: 'projects.badges',
  input: z.object({}),
  output: z.union([z.object({ badges: z.record(z.string(), badge.nullable()) }), trouble]),
})

/** The page of all the projects Paseo knows on the machine. */
export const projectsRpc = defineRpc({ name: 'projects.read', input: z.object({}), output: reading })

/** The workspace of a project of that page, created when it has none. */
export const openRpc = defineRpc({ name: 'projects.open', input: z.object({ folder: z.string() }), output: z.object({ workspaceId: z.string() }) })
