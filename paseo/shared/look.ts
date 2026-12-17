import { defineSettings } from '@getpaseo/plugin'
import { z } from 'zod'

const themes = z.enum(['paseo', 'neon', 'graphite'])
export type Look = z.infer<typeof themes>

/** What the page sends when its theme button is pressed. */
export const lookMessage = z.object({ theme: themes })

// Kept on each device, for all projects: a phone may have another theme than the computer
export const lookSettings = defineSettings({ id: 'look', scope: 'device', version: 1, schema: z.object({ theme: themes.default('paseo') }) })
