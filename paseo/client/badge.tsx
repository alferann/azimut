import { type PluginWorkspaceRowBadgeItemProps, useRpc, useTranslation } from '@getpaseo/plugin/client'
import { WorkspaceRowBadge } from '@getpaseo/plugin/client/ui'
import { useEffect } from 'react'

import { badgesRpc } from '../shared/projects'
import { useFresh } from './fresh'
import { messages } from './messages'

/** Where the feature of a workspace stands. A decision to make comes before the steps done. */
export function Badge({ workspaceId, host }: PluginWorkspaceRowBadgeItemProps) {
  const read = useRpc(badgesRpc)
  const { t } = useTranslation(messages)
  const { data, refetch } = useFresh('badges', host, () => read({}))

  const badges = data && 'badges' in data ? data.badges : null
  const unknown = badges !== null && !(workspaceId in badges) // created since the last answer
  useEffect(() => {
    if (unknown) void refetch({ cancelRefetch: false })
  }, [unknown, refetch])

  const badge = badges?.[workspaceId]
  if (!badge) return null
  const { title, open, steps: [done, total] } = badge
  const label = open ? t('badge.open', { count: open }) : total ? `${done}/${total}` : t('badge.active')
  const state = open || !total ? label : t('badge.steps', { state: label })
  return <WorkspaceRowBadge icon={open ? 'CircleAlert' : 'Compass'} label={label} tone={open ? 'warning' : 'muted'} accessibilityLabel={t('badge.about', { title, state })} />
}
