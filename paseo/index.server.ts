import type { PluginServerContext } from '@getpaseo/plugin/server'

import { findScript, nextCommand, readPage } from './server/page'
import { openProject, readBadges, readProjects } from './server/projects'
import { nextRpc, pageRpc, type Trouble } from './shared/page'
import { badgesRpc, openRpc, projectsRpc } from './shared/projects'

export default function contribute(server: PluginServerContext) {
  // The id of a workspace, never a path: its folder is the one Paseo knows
  const ask = <Answer>(answer: (script: string, project: string) => Promise<Answer>) =>
    async ({ workspaceId }: { workspaceId: string }, { paseo }: Parameters<Parameters<typeof server.handle>[1]>[1]): Promise<Answer | Trouble> => {
      const workspace = await paseo.workspaces.ref(workspaceId).refresh()
      if (!workspace) return { problem: 'other', detail: `No workspace ${workspaceId}` }
      return answer(await findScript(), workspace.workspaceDirectory)
    }
  server.handle(pageRpc, ask(readPage))
  server.handle(nextRpc, ask(nextCommand))
  server.handle(badgesRpc, async (_, { paseo }) => readBadges(await findScript(), paseo))
  server.handle(projectsRpc, async (_, { paseo }) => readProjects(await findScript(), paseo))
  server.handle(openRpc, ({ folder }, { paseo }) => openProject(paseo, folder))
  return () => {}
}
