import { type PluginClientContext, type PluginWorkspacePanelProps, useAgents, useRpc, useTranslation, useWorkspaceLayout } from '@getpaseo/plugin/client'
import { copyText, useToast } from '@getpaseo/plugin/client/ui'
import { useQuery } from '@tanstack/react-query'
import { useEffect } from 'react'

import { pageRpc } from '../shared/page'
import { messages } from './messages'
import { Page } from './page'
import { commandMessage, placeMessage, readPlace, write } from './prompt'

export function Panel({ theme, host, layout, workspaceId, tab, client }: PluginWorkspacePanelProps & { client: PluginClientContext }) {
  const read = useRpc(pageRpc)
  const { t } = useTranslation(messages)
  const toast = useToast()

  // Read again every 20 s while the tab is shown, and each time an agent of the workspace starts or ends a turn
  const shown = useWorkspaceLayout(workspaceId, state => state.focusedTabId === tab.id || state.panes.some(pane => pane.activeTabId === tab.id))
  const running = useAgents({ where: agent => agent.workspaceId === workspaceId && agent.status === 'running' }).length
  const { data, error, refetch } = useQuery({ queryKey: ['page', workspaceId], queryFn: () => read({ workspaceId }), refetchInterval: shown ? 20_000 : false })
  useEffect(() => void refetch({ cancelRefetch: false }), [running, refetch])

  const send = async (command: string) => {
    if (await write(command, client.workspaceLayout(workspaceId), client.composers)) return
    await copyText(command).then(() => toast.show(t('copied', { command })), () => toast.error(t('uncopied', { command })))
  }
  const onMessage = (message: unknown) => {
    const place = placeMessage.safeParse(message)
    if (place.success) return tab.setState(place.data.place)
    const pressed = commandMessage.safeParse(message)
    if (pressed.success) send(pressed.data.command).catch((failure: Error) => toast.error(failure.message))
  }

  return <Page theme={theme} host={host} layout={layout} reading={data} error={error} place={() => readPlace(tab.state)} onMessage={onMessage} />
}
