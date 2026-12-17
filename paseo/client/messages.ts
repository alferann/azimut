import { defineTranslations } from '@getpaseo/plugin/client'

export const messages = defineTranslations({
  resources: {
    en: {
      python: { title: 'Python 3.11 or later is missing', hint: 'Azimut needs it on {{host}}, where this project is. Install it, then open this tab again.' },
      missing: { title: 'No roadmap in this project', hint: 'Ask your agent for one: /azimut:new for a new project, /azimut:convert for an existing one.' },
      broken: { title: 'roadmap.toml cannot be read', hint: 'Fix this, or ask your agent to:' },
      other: { title: 'The page could not be made', hint: 'This is what went wrong on {{host}}:' },
      update: { title: 'Paseo is too old here', hint: 'Update this app to version 0.20 or later to see the page.' },
    },
    fr: {
      python: { title: 'Il manque Python 3.11 ou plus récent', hint: 'Azimut en a besoin sur {{host}}, où se trouve ce projet. Installe-le, puis rouvre cet onglet.' },
      missing: { title: 'Pas de roadmap dans ce projet', hint: 'Demande-la à ton agent : /azimut:new pour un nouveau projet, /azimut:convert pour un projet existant.' },
      broken: { title: 'roadmap.toml est illisible', hint: 'Corrige ceci, ou demande-le à ton agent :' },
      other: { title: "La page n'a pas pu être créée", hint: 'Voici ce qui a échoué sur {{host}} :' },
      update: { title: 'Paseo est trop ancien ici', hint: "Mets cette application à jour, en version 0.20 ou plus, pour voir la page." },
    },
  },
})
