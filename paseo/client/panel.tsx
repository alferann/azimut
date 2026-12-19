import { type PluginClientContext, type PluginWorkspacePanelProps, useAgents, useRpc, useSettings, useTranslation, useWorkspaceLayout } from '@getpaseo/plugin/client'
import { copyText, HtmlFrame, ScrollView, useToast } from '@getpaseo/plugin/client/ui'
import { useQuery } from '@tanstack/react-query'
import { useEffect, useMemo } from 'react'
import { Text, View } from 'react-native'

import { type Look, lookMessage, lookSettings } from '../shared/look'
import { pageRpc, type Problem } from '../shared/page'
import { comeBack, dress } from './look'
import { messages } from './messages'
import { commandMessage, placeMessage, readPlace, write } from './prompt'

const DEFAULT: Look = { theme: 'paseo' }

export function Panel({ theme, host, layout, workspaceId, tab, client }: PluginWorkspacePanelProps & { client: PluginClientContext }) {
  const read = useRpc(pageRpc)
  const { t } = useTranslation(messages)
  const toast = useToast()
  const settings = useSettings(lookSettings)
  const look = settings.status === 'ready' ? settings.values : DEFAULT

  // Read again every 20 s while the tab is shown, and each time an agent of the workspace starts or ends a turn
  const shown = useWorkspaceLayout(workspaceId, state => state.focusedTabId === tab.id || state.panes.some(pane => pane.activeTabId === tab.id))
  const running = useAgents({ where: agent => agent.workspaceId === workspaceId && agent.status === 'running' }).length
  const { data, error, refetch } = useQuery({ queryKey: ['page', workspaceId], queryFn: () => read({ workspaceId }), refetchInterval: shown ? 20_000 : false })
  useEffect(() => void refetch({ cancelRefetch: false }), [running, refetch])

  // The frame loads a new text again from the top. Same text, nothing moves; another one, the reader comes back
  // where the page last said they were. The place is not a reason to load: it is only read when the text changes.
  const html = data && 'html' in data ? data.html : null
  const dressed = useMemo(() => html && dress(html, look, theme.colors), [html, look, theme.colors])
  const page = useMemo(() => dressed && comeBack(dressed, readPlace(tab.state)), [dressed])

  const send = async (command: string) => {
    if (await write(command, client.workspaceLayout(workspaceId), client.composers)) return
    await copyText(command).then(() => toast.show(t('copied', { command })), () => toast.error(t('uncopied', { command })))
  }
  // The page cannot keep anything, nor reach outside its frame: it says what was chosen, pressed or scrolled to
  const onMessage = (message: unknown) => {
    const choice = lookMessage.safeParse(message)
    if (choice.success && 'revision' in settings) return void settings.save({ ...look, ...choice.data }, settings.revision)
    const place = placeMessage.safeParse(message)
    if (place.success) return tab.setState(place.data.place)
    const pressed = commandMessage.safeParse(message)
    if (pressed.success) send(pressed.data.command).catch((failure: Error) => toast.error(failure.message))
  }

  const explain = (problem: Problem | 'update', detail = '') => (
    <ScrollView style={{ flex: 1, backgroundColor: theme.colors.surface0 }} contentContainerStyle={{ padding: layout.compact ? 16 : 24, gap: 8 }}>
      <Text accessibilityRole="header" style={{ color: theme.colors.foreground, fontSize: theme.fontSize?.lg ?? 17, fontWeight: '600' }}>
        {t(`${problem}.title`)}
      </Text>
      <Text style={{ color: theme.colors.foreground, fontSize: theme.fontSize?.base ?? 14 }}>{t(`${problem}.hint`, { host: host.label })}</Text>
      {detail !== '' && (
        <Text selectable style={{ color: theme.colors.foregroundMuted, fontSize: theme.fontSize?.code ?? 13 }}>
          {detail}
        </Text>
      )}
    </ScrollView>
  )

  if (!HtmlFrame) return explain('update') // undefined in the apps before 0.20
  if (page && settings.status !== 'loading') return <HtmlFrame html={page} onMessage={onMessage} fill />
  if (data && 'problem' in data) return explain(data.problem, data.detail)
  if (error) return explain('other', error.message)
  return <View style={{ flex: 1, backgroundColor: theme.colors.surface0 }} />
}
