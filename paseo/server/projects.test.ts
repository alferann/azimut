// The projects and workspaces of Paseo, read together, and the only folders that can be opened: npm test
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdir, mkdtemp, rm, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import { after, before, test } from 'node:test'
import { fileURLToPath } from 'node:url'

import { openProject, readBadges, readProjects } from './projects.ts'

const script = join(dirname(dirname(dirname(fileURLToPath(import.meta.url)))), 'skills', 'azimut', 'azimut.py')
let root: string
const opened: unknown[] = []

type Paseo = Parameters<typeof readBadges>[1]
/** A Paseo that gives its workspaces two at a time. */
const paseo = (workspaces: [id: string, folder: string][], projects: string[]): Paseo =>
  ({
    workspaces: {
      list: async ({ page }: { page: { cursor?: string } }) => {
        const at = Number(page.cursor ?? 0)
        const entries = workspaces.slice(at, at + 2).map(([id, folder]) => ({ id, workspaceDirectory: join(root, folder), projectRootPath: join(root, 'elsewhere') }))
        return { entries, pageInfo: { nextCursor: at + 2 < workspaces.length ? String(at + 2) : null } }
      },
      open: async (folder: unknown) => (opened.push(folder), { id: 'wks_new' }),
    },
    projects: { list: async () => ({ projects: projects.map(folder => ({ projectRootPath: join(root, folder) })) }) },
  }) as unknown as Paseo

before(async () => {
  root = await mkdtemp(join(tmpdir(), 'azimut_paseo_'))
  for (const [name, roadmap] of [['demo', 'project = "demo"\n[[feature]]\nid = "agenda"\ntitle = "Agenda"\nstatus = "active"\n'], ['broken', 'project = \n'], ['plain', '']]) {
    await mkdir(join(root, name))
    execFileSync('git', ['init', '-q', '-b', 'dev', join(root, name)])
    execFileSync('git', ['-C', join(root, name), '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '--allow-empty', '-m', 'chore: start'])
    if (roadmap) await writeFile(join(root, name, 'roadmap.toml'), roadmap)
  }
})
after(() => rm(root, { recursive: true }))

test('gives the badge of every workspace, over several pages, and says which ones have none', async () => {
  const known = paseo([['w1', 'demo'], ['w2', 'broken'], ['w3', 'plain'], ['w4', 'demo'], ['w5', 'gone']], [])
  const demo = { title: 'Agenda', open: 0, steps: [0, 0] }
  assert.deepEqual(await readBadges(script, known), { badges: { w1: demo, w2: null, w3: null, w4: demo, w5: null } })
  assert.deepEqual(await readBadges(script, paseo([], [])), { badges: {} })
})

test('shows the projects of Paseo, the broken one with its error', async () => {
  const reading = await readProjects(script, paseo([], ['demo', 'demo', 'broken', 'plain']))
  assert.ok('html' in reading)
  assert.equal(reading.html.split(JSON.stringify(join(root, 'demo'))).length, 2) // once
  assert.match(reading.html, /"broken": \[\["broken: .*line 1.*\/broken"\]\]/)
  assert.match(reading.html, /"others": \[\["plain", ".*\/plain"\]\]/)
  assert.ok('html' in (await readProjects(script, paseo([], []))))
})

test('opens only a folder that Paseo has as a project', async () => {
  const known = paseo([], ['demo'])
  assert.deepEqual(await openProject(known, join(root, 'demo')), { workspaceId: 'wks_new' })
  for (const folder of ['/', '', root, `${join(root, 'demo')}/`, join(root, 'demo', '..', 'plain')]) await assert.rejects(openProject(known, folder), /Not a project of Paseo/)
  assert.deepEqual(opened, [join(root, 'demo')])
})
