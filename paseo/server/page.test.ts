// The page and each thing that can keep it from showing: npm test
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { mkdir, mkdtemp, readFile, rm, utimes, writeFile } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import { after, before, test } from 'node:test'
import { fileURLToPath } from 'node:url'

import { findScript, nextCommand, readPage } from './page.ts'

const PASEO = dirname(dirname(fileURLToPath(import.meta.url)))
const ROADMAP = 'project = "demo"\n[[feature]]\nid = "agenda"\ntitle = "Agenda"\nstatus = "planned"\n'
const { PATH, PASEO_HOME, LC_ALL } = process.env
let root: string, project: string, script: string

before(async () => {
  root = await mkdtemp(join(tmpdir(), 'azimut_paseo_'))
  project = join(root, 'demo')
  await mkdir(project)
  execFileSync('git', ['init', '-q', '-b', 'dev', project])
  execFileSync('git', ['-C', project, '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '--allow-empty', '-m', 'chore: start'])
  await writeFile(join(root, 'config.json'), JSON.stringify({ plugins: { azimut: { path: PASEO } } }))
  process.env.PASEO_HOME = root
  script = await findScript()
})
after(async () => {
  Object.assign(process.env, { PATH, PASEO_HOME, LC_ALL })
  await rm(root, { recursive: true })
})

test('shows the page of the project', async () => {
  await writeFile(join(project, 'roadmap.toml'), ROADMAP)
  const reading = await readPage(script, project)
  assert.ok('html' in reading && reading.html.includes('"Agenda"'))
})

test('only reads: the index is not written while the agent may be committing', async () => {
  const file = join(project, 'kept.txt'), index = join(project, '.git', 'index')
  await writeFile(file, 'kept')
  execFileSync('git', ['-C', project, 'add', 'kept.txt'])
  await utimes(file, 1, 1) // git status would note this new date in the index
  const before = await readFile(index)
  assert.ok('html' in await readPage(script, project))
  assert.ok(before.equals(await readFile(index)))
})

test('gives the next command, or what keeps it from being known', async () => {
  assert.deepEqual(await nextCommand(script, project), { command: '/azimut:discuss agenda' })
  const lost = await nextCommand(script, join(root, 'nowhere'))
  assert.ok('problem' in lost)
})

test('says that the roadmap is broken, and where', async () => {
  await writeFile(join(project, 'roadmap.toml'), 'project = \n')
  const reading = await readPage(script, project)
  assert.ok('problem' in reading && reading.problem === 'broken')
  assert.match(reading.detail, /line 1/)
  for (const [text, hint] of [[Buffer.from('project = "caf\xe9"\n', 'latin1'), /UTF-8/], ['feature = ["a"]\n', /\[\[feature\]\]/]] as const) {
    await writeFile(join(project, 'roadmap.toml'), text)
    const reading = await readPage(script, project)
    assert.ok('problem' in reading && reading.problem === 'broken', JSON.stringify(reading))
    assert.match(reading.detail, hint)
  }
})

test('says that there is no roadmap, with git in any language', async () => {
  process.env.LC_ALL = 'fr_FR.UTF-8'
  await rm(join(project, 'roadmap.toml'))
  assert.deepEqual(await readPage(script, project), { problem: 'missing', detail: '' })
  assert.deepEqual(await readPage(script, root), { problem: 'missing', detail: '' })
})

test('says that Python is missing or too old', async () => {
  const python = execFileSync('python3', ['-c', 'import sys; print(sys.executable)'], { encoding: 'utf8' }).trim()
  const bin = join(root, 'bin')
  await mkdir(bin)
  process.env.PATH = bin
  assert.deepEqual(await readPage(script, project), { problem: 'python', detail: '' })
  // The real azimut.py, which believes it runs on 3.10: what it says then is what has to be recognized
  const old = 'import runpy, sys; sys.version_info = (3, 10); sys.argv = sys.argv[1:]; runpy.run_path(sys.argv[0], run_name="__main__")'
  await writeFile(join(bin, 'python3'), `#!/bin/sh\nexec '${python}' -c '${old}' "$@"\n`, { mode: 0o755 })
  assert.deepEqual(await readPage(script, project), { problem: 'python', detail: '' })
})
