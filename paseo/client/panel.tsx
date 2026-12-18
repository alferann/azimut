import { type PluginWorkspacePanelProps, useRpc, useSettings, useTranslation } from '@getpaseo/plugin/client'
import { HtmlFrame, ScrollView } from '@getpaseo/plugin/client/ui'
import { useQuery } from '@tanstack/react-query'
import { useMemo } from 'react'
import { Text, View } from 'react-native'

import { type Look, lookMessage, lookSettings } from '../shared/look'
import { pageRpc, type Problem } from '../shared/page'
import { dress } from './look'
import { messages } from './messages'

const DEFAULT: Look = { theme: 'paseo' }

export function Panel({ theme, host, layout, workspaceId }: PluginWorkspacePanelProps) {
  const read = useRpc(pageRpc)
  const { t } = useTranslation(messages)
  const { data, error } = useQuery({ queryKey: ['page', workspaceId], queryFn: () => read({ workspaceId }) })
  const settings = useSettings(lookSettings)
  const look = settings.status === 'ready' ? settings.values : DEFAULT
  const html = data && 'html' in data ? data.html : null
  const page = useMemo(() => html && dress(html, look, theme.colors), [html, look, theme.colors])

  // The page cannot keep anything: it says what was chosen, and comes back with it
  const onMessage = (message: unknown) => {
    const choice = lookMessage.safeParse(message)
    if (choice.success && 'revision' in settings) void settings.save({ ...look, ...choice.data }, settings.revision)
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
