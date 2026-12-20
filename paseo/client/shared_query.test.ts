// Twenty rows in the sidebar, one request: npm test
import assert from 'node:assert/strict'
import { test } from 'node:test'
import { ask, shared } from './shared_query.ts'

Object.assign(globalThis, { window: globalThis }) // without one, React Query believes it is on a server and asks nothing again
const { QueryClient, QueryObserver } = await import('@tanstack/react-query')

for (const answers of [true, false]) {
  test(`twenty rows that appeared at different times ask once a minute, ${answers ? 'answered' : 'refused'}`, async t => {
    t.mock.timers.enable({ apis: ['setTimeout', 'setInterval', 'Date'], now: 1_800_000_000_000 })
    let asked = 0, up = true
    const read = async () => {
      asked++
      if (!answers || !up) throw new Error('no daemon')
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
    assert.equal(first, 1)
    for (let i = 0; i < 1800; i++) { t.mock.timers.tick(100); await settle() }
    assert.ok(asked - first >= 2 && asked - first <= 4, `${asked - first} in three minutes`)
    // The machine stops answering: rows that appear then do not ask either
    up = false
    for (let i = 0; i < 700; i++) { t.mock.timers.tick(100); await settle() }
    const down = asked
    for (let row = 0; row < 5; row++) { stops.push(new QueryObserver(client, shared('badges', 'host', read)).subscribe(() => {})); await settle() }
    assert.equal(asked, down)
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

test('what happens during a request is read by another one, shared too', async () => {
  let asked = 0, answer = () => {}
  const read = () => (asked++, new Promise<object>(done => { answer = () => done({}) }))
  const client = new QueryClient()
  const observer = new QueryObserver(client, shared('badges', 'host', read))
  const stop = observer.subscribe(() => {})
  const settle = () => new Promise(done => setImmediate(done))
  const askAll = () => { const now = observer.getCurrentResult(); return Promise.all([1, 2, 3].map(() => ask(now))) }
  const late = askAll() // an agent ends its turn while the first request is on its way
  assert.equal(asked, 1)
  answer(); await settle()
  assert.equal(asked, 2)
  answer(); await late; await settle()
  const calm = askAll() // nothing on its way: one is enough
  answer(); await calm
  assert.equal(asked, 3)
  stop()
  client.clear()
})
