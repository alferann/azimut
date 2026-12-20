// A page of Azimut in its frame, with the look chosen on this device, or what keeps it from showing
import { type PluginHostProps, useSettings, useTranslation } from '@getpaseo/plugin/client'
import { HtmlFrame, ScrollView } from '@getpaseo/plugin/client/ui'
import { useMemo } from 'react'
import { Text, View } from 'react-native'

import { type Look, lookMessage, lookSettings } from '../shared/look'
import type { Problem, Reading } from '../shared/page'
import { comeBack, dress } from './look'
import { messages } from './messages'

const DEFAULT: Look = { theme: 'paseo' }

type Props = Pick<PluginHostProps, 'theme' | 'host' | 'layout'> & {
  reading?: Reading
  error: Error | null
  /** Where the reader was, asked only when the page is loaded again. */
  place(): unknown
  onMessage(message: unknown): void
}

export function Page({ theme, host, layout, reading, error, place, onMessage }: Props) {
  const { t } = useTranslation(messages)
  const settings = useSettings(lookSettings)
  const look = settings.status === 'ready' ? settings.values : DEFAULT

  // The frame loads a new text again from the top. Same text, nothing moves; another one, the reader comes back
  // where the page last said they were. The place is not a reason to load: it is only read when the text changes.
  const html = reading && 'html' in reading ? reading.html : null
  const dressed = useMemo(() => html && dress(html, look, theme.colors), [html, look, theme.colors])
  const page = useMemo(() => dressed && comeBack(dressed, place()), [dressed])

  // The page cannot keep anything, nor reach outside its frame: it says what was chosen, pressed or scrolled to
  const hear = (message: unknown) => {
    const choice = lookMessage.safeParse(message)
    if (choice.success && 'revision' in settings) return void settings.save({ ...look, ...choice.data }, settings.revision)
    onMessage(message)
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
  if (page && settings.status !== 'loading') return <HtmlFrame html={page} onMessage={hear} fill />
  if (reading && 'problem' in reading) return explain(reading.problem, reading.detail)
  if (error) return explain('other', error.message)
  return <View style={{ flex: 1, backgroundColor: theme.colors.surface0 }} />
}
