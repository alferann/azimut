import type { PluginClientContext } from '@getpaseo/plugin/client'

import { Panel } from './client/panel'

export default function contribute(client: PluginClientContext) {
  client.addWorkspacePanel({
    id: 'project',
    title: 'Azimut',
    icon: 'Compass',
    locations: ['workspace', 'explorer'],
    minWidth: 280,
    Component: Panel,
  })
  return () => {}
}
