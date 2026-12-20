// What is read for the whole machine, kept fresh for everyone who shows it
import { useAgents } from '@getpaseo/plugin/client'
import { useQuery } from '@tanstack/react-query'
import { useEffect, useRef } from 'react'

import { ask, shared } from './shared_query'

/** Read every minute, and each time an agent of the machine starts or ends a turn: once, however many show it. */
export function useFresh<Answer>(name: string, host: { id: string }, read: () => Promise<Answer>) {
  const { data, error, isFetching, refetch } = useQuery(shared(name, host.id, read))
  const askNow = () => void ask({ isFetching, refetch })
  // Who is running, not how many: one may start as another ends
  const running = useAgents({ hosts: [host.id], where: agent => agent.status === 'running' }).map(agent => agent.id).sort().join()
  const before = useRef(running)
  useEffect(() => {
    if (before.current === running) return // a row scrolled into view is not a reason to read
    before.current = running
    askNow()
  }, [running])
  return { data, error, askNow }
}
