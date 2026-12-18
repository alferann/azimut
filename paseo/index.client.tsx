import type { PluginClientContext, PluginWorkspacePanelProps } from '@getpaseo/plugin/client'

import { messages } from './client/messages'
import { Panel } from './client/panel'
import { write } from './client/prompt'
import { nextRpc } from './shared/page'

export default function contribute(client: PluginClientContext) {
  client.addWorkspacePanel({
    id: 'project',
    title: 'Azimut',
    icon: 'Compass',
    locations: ['workspace', 'explorer'],
    minWidth: 280,
    Component: (props: PluginWorkspacePanelProps) => <Panel {...props} client={client} />,
  })
  // The way back in after a /clear, without opening the tab
  client.addCommandCenterItem({
    id: 'next',
    title: messages.message('next.title'),
    icon: 'Compass',
    keywords: ['azimut', 'roadmap', 'progress'],
    context: 'workspace',
    // What is thrown here is shown to the user by Paseo
    async onSelect({ rpc, workspace, workspaceLayout, composers }) {
      const next = await rpc(nextRpc, { workspaceId: workspace.id })
      if ('problem' in next) throw new Error(next.detail || client.i18n.t(messages, `${next.problem}.title`))
      if (!(await write(next.command.replace(/<.*/, ''), workspaceLayout, composers))) throw new Error(client.i18n.t(messages, 'next.nobody'))
    },
  })
  return () => {}
}
