import { type PluginClientContext, type PluginScreenProps, useRpc, useTranslation, useWorkspace } from '@getpaseo/plugin/client'
import { copyText, useToast } from '@getpaseo/plugin/client/ui'
import { useEffect, useRef, useState } from 'react'

import { openRpc, projectsRpc } from '../shared/projects'
import { useFresh } from './fresh'
import { messages } from './messages'
import { Page } from './page'
import { commandMessage, openMessage, scrollMessage } from './prompt'

/** All the projects Paseo knows on this machine. Pressing one opens its workspace on the Azimut tab. */
export function Projects({ theme, host, layout, navigation, client }: PluginScreenProps & { client: PluginClientContext }) {
  const read = useRpc(projectsRpc)
  const open = useRpc(openRpc)
  const { t } = useTranslation(messages)
  const toast = useToast()
  const { data, error } = useFresh('projects', host, () => read({}))
  const place = useRef<{ y: number }>(undefined)

  // The app learns of a workspace just created a moment after the machine: its tab waits for that
  const presses = useRef(0)
  const [opening, setOpening] = useState<string | null>(null)
  const known = useWorkspace(opening ?? '', workspace => workspace.id) !== null
  useEffect(() => {
    if (!opening || !known) return
    setOpening(null)
    client.workspaceLayout(opening).open({ panelId: 'project' })
    navigation?.openWorkspace({ workspaceId: opening })
  }, [opening, known])

  const onMessage = (message: unknown) => {
    const scrolled = scrollMessage.safeParse(message)
    if (scrolled.success) return void (place.current = scrolled.data.place)
    const project = openMessage.safeParse(message)
    if (project.success) {
      const press = ++presses.current // pressed another one meanwhile: the last press wins
      setOpening(null)
      return void open({ folder: project.data.open }).then(
        ({ workspaceId }) => press === presses.current && setOpening(workspaceId),
        () => press === presses.current && toast.error(t('unopened', { folder: project.data.open })),
      )
    }
    const pressed = commandMessage.safeParse(message)
    if (!pressed.success) return
    const { command } = pressed.data // no agent is on screen here
    copyText(command).then(() => toast.show(t('copied', { command })), () => toast.error(t('uncopied', { command })))
  }

  return <Page theme={theme} host={host} layout={layout} reading={data} error={error} place={() => place.current} onMessage={onMessage} />
}
