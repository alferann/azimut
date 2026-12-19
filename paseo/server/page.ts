// Runs the azimut.py of the same checkout: the page in Paseo is the one of the browser.
import { execFile } from 'node:child_process'
import { readFile } from 'node:fs/promises'
import { homedir } from 'node:os'
import { join } from 'node:path'
import { promisify } from 'node:util'

import type { Next, Reading, Trouble } from '../shared/page'

const run = promisify(execFile)

/** Where azimut.py is. A plugin does not know its own folder: Paseo's configuration does. */
export async function findScript(): Promise<string> {
  const home = process.env.PASEO_HOME || join(homedir(), '.paseo')
  const { plugins } = JSON.parse(await readFile(join(home, 'config.json'), 'utf8'))
  const folder: unknown = plugins?.azimut?.path
  if (typeof folder !== 'string') throw new Error('No plugins.azimut.path in the config.json of Paseo')
  return join(folder, '..', 'skills', 'azimut', 'azimut.py')
}

async function azimut(script: string, project: string, option: string): Promise<{ out: string } | Trouble> {
  try {
    const { stdout } = await run('python3', [script, project, option], {
      // LANGUAGE: git's messages, recognized below; not the language of the page.
      // GIT_OPTIONAL_LOCKS: git status would lock the index, and the agent may be committing
      env: { ...process.env, LANGUAGE: 'en', GIT_OPTIONAL_LOCKS: '0' },
      maxBuffer: 64 * 1024 * 1024, // the pictures of the sheets are in the page
      timeout: 30_000,
    })
    return { out: stdout }
  } catch (error) {
    const { code, stderr = '', message } = error as { code?: unknown; stderr?: string; message: string }
    const detail = stderr.trim().split('\n').at(-1) || message
    if (code === 'ENOENT' || /No module named 'tomllib'/.test(stderr)) return { problem: 'python', detail: '' }
    if (/^No roadmap\.toml in |not a git repository/m.test(stderr)) return { problem: 'missing', detail: '' }
    return { problem: /^roadmap\.toml: /.test(detail) ? 'broken' : 'other', detail }
  }
}

export async function readPage(script: string, project: string): Promise<Reading> {
  const result = await azimut(script, project, '--stdout')
  return 'out' in result ? { html: result.out } : result
}

export async function nextCommand(script: string, project: string): Promise<Next> {
  const result = await azimut(script, project, '--json')
  return 'out' in result ? { command: JSON.parse(result.out).command } : result
}
