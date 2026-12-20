// The projects and the workspaces Paseo knows on this machine, read together: one process for all of them.
// Through the SDK: Paseo builds the plugin without installing @getpaseo/client
import type { PluginHandlerContext } from '@getpaseo/plugin/server'

import type { Reading, Trouble } from '../shared/page'
import type { Badge } from '../shared/projects'
import { azimut } from './page.ts'

type PaseoApi = PluginHandlerContext['paseo']
type Paseo = { workspaces: Pick<PaseoApi['workspaces'], 'list' | 'open'>; projects: Pick<PaseoApi['projects'], 'list'> }

async function listWorkspaces({ workspaces }: Paseo) {
  const all = []
  for (let cursor: string | undefined; ; ) {
    const { entries, pageInfo } = await workspaces.list({ page: { limit: 200, cursor } })
    all.push(...entries)
    if (!pageInfo.nextCursor) return all
    cursor = pageInfo.nextCursor
  }
}

const listFolders = async ({ projects }: Paseo) => [...new Set((await projects.list()).projects.map(project => project.projectRootPath))]

/** What each workspace shows. Every workspace is there, so that a new one is known to be missing. */
export async function readBadges(script: string, paseo: Paseo): Promise<{ badges: Record<string, Badge | null> } | Trouble> {
  const folders = new Map((await listWorkspaces(paseo)).map(workspace => [workspace.id, workspace.workspaceDirectory ?? workspace.projectRootPath]))
  if (!folders.size) return { badges: {} }
  const result = await azimut(script, '--json', '--folders', ...new Set(folders.values()))
  if (!('out' in result)) return result
  const read: Record<string, Badge | null> = JSON.parse(result.out)
  return { badges: Object.fromEntries([...folders].map(([id, folder]) => [id, read[folder] ?? null])) }
}

/** The page of all projects, the one of `azimut.py --all` in the browser. */
export async function readProjects(script: string, paseo: Paseo): Promise<Reading> {
  const result = await azimut(script, '--stdout', '--folders', ...(await listFolders(paseo)))
  return 'out' in result ? { html: result.out } : result
}

/** The folder comes from the page: only one that Paseo already has as a project is opened. */
export async function openProject(paseo: Paseo, folder: string): Promise<{ workspaceId: string }> {
  if (!(await listFolders(paseo)).includes(folder)) throw new Error(`Not a project of Paseo: ${folder}`)
  return { workspaceId: (await paseo.workspaces.open(folder)).id }
}
