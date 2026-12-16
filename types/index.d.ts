export type Feature = {
  id: string
  title: string
  area: string | null
  status: 'idea' | 'planned' | 'active' | 'done' | 'retired'
  goal: string | null
  review: string | string[] | null
  steps: [number, number]
  next: string | null
  open: number
  ready: boolean
  /** Its branches that dev does not have yet. */
  unmerged: string[]
  /** What to type to move it forward. */
  command: string | null
}

/** What `azimut.py --json` prints. */
export type Project = {
  lang: string
  project: string
  areas: { id: string | null; title: string }[]
  features: Feature[]
  to_release: number
  unpushed: number
  uncommitted: number
  problems: string[]
}

/** The project read last, or why there is none. */
export type Reading = { project?: Project; error?: string }

declare module 'claude-code' {
  interface PluginState {
    azimut: {
      reading: Shaped<Reading>
      /** The feature or part whose detail is open. */
      opened: string
    }
  }
}
