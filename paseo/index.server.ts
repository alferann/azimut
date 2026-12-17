import type { PluginServerContext } from '@getpaseo/plugin/server'

import { findScript, readPage } from './server/page'
import { pageRpc, type Reading } from './shared/page'

export default function contribute(server: PluginServerContext) {
  server.handle(pageRpc, async ({ workspaceId }, { paseo }): Promise<Reading> => {
    const workspace = await paseo.workspaces.ref(workspaceId).refresh()
    if (!workspace) return { problem: 'other', detail: `No workspace ${workspaceId}` }
    return readPage(await findScript(), workspace.workspaceDirectory)
  })
  return () => {}
}
