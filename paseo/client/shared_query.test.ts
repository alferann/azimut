// Twenty rows in the sidebar, one request: npm test
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { shared } from './shared_query.ts'

Object.assign(globalThis, { window: globalThis }) // without one, React Query believes it is on a server and asks nothing again
const { QueryClient, QueryObserver } = await import('@tanstack/react-query')

for (const answers of [true, false]) {
  test(`twenty rows that appeared at different times ask once a minute, ${answers ? 'answered' : 'refused'}`, async t => {
    t.mock.timers.enable({ apis: ['setTimeout', 'setInterval', 'Date'], now: 1_800_000_000_000 })
    let asked = 0
    const read = async () => {
      asked++
      if (!answers) throw new Error('no daemon')
      return {}
    }
    const settle = async () => { for (let i = 0; i < 20; i++) await Promise.resolve() }
    const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
    const stops = []
    for (let row = 0; row < 20; row++) {
      stops.push(new QueryObserver(client, shared('badges', 'host', read)).subscribe(() => {}))
      for (let i = 0; i < 10; i++) { t.mock.timers.tick(100); await settle() }
    }
    const first = asked
    if (answers) assert.equal(first, 1)
    for (let i = 0; i < 1800; i++) { t.mock.timers.tick(100); await settle() }
    assert.ok(asked - first >= 2 && asked - first <= 4, `${asked - first} in three minutes`)
    // Another machine has its own answer
    stops.push(new QueryObserver(client, shared('badges', 'other', read)).subscribe(() => {}))
    const before = asked
    await settle()
    assert.equal(asked - before <= 1, true)
    assert.equal(client.getQueryCache().getAll().length, 2)
    stops.forEach(stop => stop())
    client.clear()
  })
}
