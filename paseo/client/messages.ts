import { defineTranslations } from '@getpaseo/plugin/client'

export const messages = defineTranslations({
  resources: {
    en: {
      python: { title: 'Python 3.11 or later is missing', hint: 'Azimut needs it on {{host}}. Install it there, then open this page again.' },
      missing: { title: 'No roadmap in this project', hint: 'Ask your agent for one: /azimut:new for a new project, /azimut:convert for an existing one.' },
      broken: { title: 'roadmap.toml cannot be read', hint: 'Fix this, or ask your agent to:' },
      other: { title: 'The page could not be made', hint: 'This is what went wrong on {{host}}:' },
      update: { title: 'Paseo is too old here', hint: 'Update this app to version 0.20 or later to see the page.' },
      next: { title: 'Azimut: next command', nobody: 'No agent on screen: open the tab of your agent, then ask again.' },
      badge: {
        open: '{{count}} to decide',
        active: 'in progress',
        about: '{{title}}: {{state}}',
        steps: '{{state}} steps',
      },
      unopened: 'Paseo could not open {{folder}}. Is this folder still there?',
      copied: 'No agent on screen: {{command}} is copied, paste it in your agent.',
      uncopied: 'No agent on screen. Type {{command}} in your agent.',
    },
    fr: {
      python: { title: 'Il manque Python 3.11 ou plus récent', hint: 'Azimut en a besoin sur {{host}}. Installe-le là-bas, puis rouvre cette page.' },
      missing: { title: 'Pas de roadmap dans ce projet', hint: 'Demande-la à ton agent : /azimut:new pour un nouveau projet, /azimut:convert pour un projet existant.' },
      broken: { title: 'roadmap.toml est illisible', hint: 'Corrige ceci, ou demande-le à ton agent :' },
      other: { title: "La page n'a pas pu être créée", hint: 'Voici ce qui a échoué sur {{host}} :' },
      update: { title: 'Paseo est trop ancien ici', hint: "Mets cette application à jour, en version 0.20 ou plus, pour voir la page." },
      next: { title: 'Azimut : commande suivante', nobody: "Pas d'agent à l'écran : ouvre l'onglet de ton agent, puis redemande." },
      badge: {
        open: '{{count}} à décider',
        active: 'en cours',
        about: '{{title}} : {{state}}',
        steps: '{{state}} étapes',
      },
      unopened: "Paseo n'a pas pu ouvrir {{folder}}. Ce dossier existe-t-il encore ?",
      copied: "Pas d'agent à l'écran : {{command}} est copiée, colle-la dans ton agent.",
      uncopied: "Pas d'agent à l'écran. Tape {{command}} dans ton agent.",
    },
  },
})
