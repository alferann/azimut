// What is read for the whole machine, kept fresh for everyone who shows it
import { useAgents } from '@getpaseo/plugin/client'
import { useQuery } from '@tanstack/react-query'
import { useEffect, useRef } from 'react'

import { shared } from './shared_query'

/** Read every minute, and each time an agent of the machine starts or ends a turn: once, however many show it. */
export function useFresh<Answer>(name: string, host: { id: string }, read: () => Promise<Answer>) {
  const query = useQuery(shared(name, host.id, read))
  const running = useAgents({ where: agent => agent.status === 'running' }).length
  const before = useRef(running)
  const { refetch } = query
  useEffect(() => {
    if (before.current === running) return // a row scrolled into view is not a reason to read
    before.current = running
    void refetch({ cancelRefetch: false })
  }, [running, refetch])
  return query
}
