import { type PluginWorkspacePanelProps, useRpc, useTranslation } from '@getpaseo/plugin/client'
import { HtmlFrame, ScrollView } from '@getpaseo/plugin/client/ui'
import { useQuery } from '@tanstack/react-query'
import { Text, View } from 'react-native'

import { pageRpc, type Problem } from '../shared/page'
import { messages } from './messages'

export function Panel({ theme, host, layout, workspaceId }: PluginWorkspacePanelProps) {
  const read = useRpc(pageRpc)
  const { t } = useTranslation(messages)
  const { data, error } = useQuery({ queryKey: ['page', workspaceId], queryFn: () => read({ workspaceId }) })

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
  if (data && 'html' in data) return <HtmlFrame html={data.html} fill />
  if (data) return explain(data.problem, data.detail)
  if (error) return explain('other', error.message)
  return <View style={{ flex: 1, backgroundColor: theme.colors.surface0 }} />
}
