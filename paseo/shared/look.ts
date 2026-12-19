import { defineSettings } from '@getpaseo/plugin'
import { z } from 'zod'

const themes = z.enum(['paseo', 'neon', 'graphite'])
const langs = z.enum(['en', 'fr'])
const look = z.object({ theme: themes.default('paseo'), lang: langs.optional() }) // no language chosen: the one set for azimut.py
export type Look = z.infer<typeof look>

/** What the page sends when its theme or language button is pressed. */
export const lookMessage = z.union([z.object({ theme: themes }), z.object({ lang: langs })])

// Kept on each device, for all projects: a phone may have another theme than the computer
export const lookSettings = defineSettings({ id: 'look', scope: 'device', version: 1, schema: look })
