const EVERY = 60_000

type Query = { state: { dataUpdatedAt: number; errorUpdatedAt: number } }

/** The same request for all the rows of the sidebar. Each one has its own clock, so they count from the last
 * answer, not from the moment they appeared: they ask together, and one request answers them all. */
export const shared = <Answer>(name: string, hostId: string, read: () => Promise<Answer>) => ({
  queryKey: ['azimut', name, hostId], // two machines never share an answer
  queryFn: read,
  staleTime: EVERY,
  refetchInterval: ({ state }: Query) => Math.max(1000, Math.max(state.dataUpdatedAt, state.errorUpdatedAt) + EVERY - Date.now()),
})
