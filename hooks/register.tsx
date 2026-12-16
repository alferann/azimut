// The roadmap beside the chat. It only reads: azimut.py does the work, the pane
// draws it, and its buttons write a command in the prompt without sending it.
import { atom, read, update } from 'claude-code'
import type { Elements, EngineInterface, Register, RenderChildren } from 'claude-code'

import type { Feature, Project, Reading } from '../types'

const PANE = { id: 'azimut', title: 'Azimut' }
const reading = atom({ plugin: 'azimut', key: 'reading' } as const, {}, { shape: 'reading-1' })
const opened = atom({ plugin: 'azimut', key: 'opened' } as const, '')

const LOOK = {
  done: { glyph: '✓', color: 'success' },
  active: { glyph: '●', color: 'suggestion' },
  planned: { glyph: '○', color: 'inactive' },
  idea: { glyph: '◌', color: 'inactive' },
  retired: { glyph: '×', color: 'inactive' },
} as const

const points = (f: Feature): string[] => (f.review ? [f.review].flat() : [])

async function azimut($: EngineInterface, ...options: string[]) {
  const script = `${$.plugin.root}/skills/azimut/azimut.py`
  return $.process.run(['python3', script, await $.session.root(), ...options])
}

async function load($: EngineInterface): Promise<void> {
  let result: Reading
  try {
    const { exitCode, stdout, stderr } = await azimut($, '--json')
    result = exitCode === 0 ? { project: JSON.parse(stdout) } : { error: stderr.trim().split('\n').at(-1) }
  } catch (error) {
    result = { error: String(error) }
  }
  await update($, reading, () => result)
}

/** The command that moves a feature forward, if there is one. */
function command(f: Feature, french: boolean): string | undefined {
  if (f.status === 'idea' || (f.status === 'planned' && !f.ready)) return `/azimut-discuss ${f.id}`
  if (f.status === 'planned') return `/azimut ${french ? 'commencer' : 'start'} ${f.id}`
  if (f.status === 'active') return `/azimut ${french ? 'livrer' : 'deliver'} ${f.id}`
  return undefined
}

function draw($: EngineInterface, els: Pick<Elements['terminal'], 'Box' | 'Text' | 'Button'>, project: Project, open: string) {
  const { Box, Text, Button } = els
  const french = project.lang === 'fr'
  const say = (en: string, fr: string) => (french ? fr : en)
  const toggle = (key: string) => () => update($, opened, now => (now === key ? '' : key))
  const of = (status: Feature['status']) => project.features.filter(f => f.status === status)
  const total = of('done').length + of('active').length + of('planned').length

  const line = (f: Feature, where: string, note = '') => {
    const key = `${where}:${f.id}`
    const next = command(f, french)
    return (
      <Box flexDirection="column">
        <Button key={key} plain label={f.title} onPress={toggle(key)}>
          <Text color={LOOK[f.status].color}>{LOOK[f.status].glyph}</Text> {f.title}
          <Text dimColor>{note && `  ${note}`}</Text>
          <Text color="warning">{points(f).length > 0 || f.open > 0 ? ' ⚠' : ''}</Text>
        </Button>
        {open === key && (
          <Box flexDirection="column" paddingLeft={3}>
            {f.goal && <Text dimColor>{f.goal}</Text>}
            {f.next && <Text>{`${say('Next step:', 'Prochaine étape :')} ${f.next}`}</Text>}
            {f.open > 0 && <Text color="warning">{`${f.open} ${say('to decide', 'à décider')}`}</Text>}
            {points(f).map(point => (
              <Text color="warning">{point}</Text>
            ))}
            {next && <Button key={`${key}:go`} label={next} onPress={() => $.prompt.fill({ text: next })} />}
          </Box>
        )}
      </Box>
    )
  }
  const group = (title: string, list: RenderChildren[]) =>
    list.length > 0 && (
      <Box flexDirection="column" marginTop={1}>
        <Text bold>{title}</Text>
        {list}
      </Box>
    )
  const local = [
    project.to_release && `${project.to_release} ${say('commits to release', 'commits à mettre en production')}`,
    project.unpushed && `${project.unpushed} ${say('commits not pushed', 'commits non poussés')}`,
    project.uncommitted && `${project.uncommitted} ${say('files not committed', 'fichiers non commités')}`,
  ].filter(Boolean)

  return (
    <Box flexDirection="column">
      <Text>
        <Text bold>{project.project}</Text>
        <Text dimColor>{`  ${of('done').length}/${total} ${say('delivered', 'livrées')}`}</Text>
      </Text>
      {local.length > 0 && <Text dimColor>{local.join(' · ')}</Text>}
      {project.problems.map(problem => (
        <Text color="warning">{`! ${problem}`}</Text>
      ))}
      {group(say('In progress', 'En cours'), of('active').map(f => line(f, 'now', f.steps[1] ? f.steps.join('/') : '')))}
      {group(say('Next', 'Ensuite'), of('planned').slice(0, 3).map(f => line(f, 'next', f.ready ? say('ready', 'prête') : say('to discuss', 'à discuter'))))}
      {group(say('To review', 'À revoir'), project.features.filter(f => points(f).length > 0).map(f => line(f, 'review')))}
      {group(
        say('Parts', 'Parties'),
        project.areas.map(area => {
          const own = project.features.filter(f => (f.area ?? null) === area.id)
          const key = `area:${area.id}`
          const isOpen = open === key || own.some(f => open === `part:${f.id}`)
          return (
            <Box flexDirection="column">
              <Button key={key} plain label={area.title} onPress={toggle(key)}>
                {isOpen ? '▾' : '▸'} {area.title}
                <Text dimColor>{`  ${own.filter(f => f.status === 'done').length}/${own.filter(f => f.status !== 'idea' && f.status !== 'retired').length}`}</Text>
              </Button>
              {isOpen && (
                <Box flexDirection="column" paddingLeft={2}>
                  {own.map(f => line(f, 'part'))}
                </Box>
              )}
            </Box>
          )
        }),
      )}
      <Box marginTop={1} gap={1}>
        <Button key="page" label={say('Open the page', 'Ouvrir la page')} onPress={() => azimut($)} />
        <Button key="refresh" label={say('Refresh', 'Actualiser')} onPress={() => load($)} />
      </Box>
    </Box>
  )
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({
      name: 'azimut-pane',
      description: "Show the project's roadmap in a pane beside the chat",
    })
    return next(e)
  })

  on('command.run', { command: 'azimut-pane' }, async $ => {
    await load($)
    const { isPlaced } = await $.ui.open(PANE)
    return { text: isPlaced ? 'Azimut pane opened.' : 'Azimut pane ready: widen the terminal to see it.' }
  })

  // A turn may have changed the roadmap or git. Not awaited: the turn is over.
  on('turn.complete', async ($, e, next) => {
    const result = await next(e)
    if ((await $.ui.panes()).some(pane => pane.id === PANE.id)) void load($)
    return result
  })

  on('ui.render', { component: 'Pane', requestId: PANE.id }, async ($, e) => {
    const els = $.ui.resolve(e)
    const { project, error } = await read($, reading)
    if (project) return draw($, els, project, await read($, opened))
    const { Text } = els
    return <Text dimColor>{error ?? '…'}</Text>
  })
}
