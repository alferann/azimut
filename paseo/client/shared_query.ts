const EVERY = 60_000

type Query = { state: { dataUpdatedAt: number; errorUpdatedAt: number } }

/** The same request for all the rows of the sidebar. Each one has its own clock, so they count from the last
 * answer, not from the moment they appeared: they ask together, and one request answers them all. */
export const shared = <Answer>(name: string, hostId: string, read: () => Promise<Answer>) => ({
  queryKey: ['azimut', name, hostId], // two machines never share an answer
  queryFn: read,
  staleTime: EVERY,
  // a row that appears waits like the others, after a failure too
  refetchOnMount: false,
  retryOnMount: false,
  refetchInterval: ({ state }: Query) => Math.max(1000, Math.max(state.dataUpdatedAt, state.errorUpdatedAt) + EVERY - Date.now()),
})

/** Asks now, with whoever asks at the same time. A request already on its way may have read before what just
 * happened: another one follows it. */
export async function ask({ isFetching, refetch }: { isFetching: boolean; refetch(options: { cancelRefetch: false }): Promise<unknown> }) {
  await refetch({ cancelRefetch: false })
  if (isFetching) await refetch({ cancelRefetch: false })
}
