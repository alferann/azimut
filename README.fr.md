<img src="assets/logo.svg" alt="Logo d'Azimut : une branche qui quitte la ligne principale, et l'angle entre les deux" width="96">

# Azimut

[English](README.md) · **Français**

Une façon légère de mener un projet avec [Claude Code](https://claude.com/claude-code), [Codex](https://github.com/openai/codex) ou [Antigravity](https://antigravity.google) : un fichier de roadmap, une courte fiche par feature, et git pour
tout ce qui a une date. On en tire une page qui montre où en est le projet, ce qui vient ensuite et ce que chaque version a apporté.

Pour ceux qui travaillent seuls sur plusieurs projets et veulent un cadre sans la paperasse. (L'azimut est la direction à suivre, mesurée depuis l'endroit où l'on est.)

![Vue d'ensemble d'un projet](docs/overview.webp)

## Installation

Dans une session Claude Code :

```text
/plugin install azimut --marketplace alferann/azimut
```

Dans Codex, depuis un terminal ; à la session suivante, il te demande de faire confiance au hook d'Azimut :

```bash
codex plugin marketplace add alferann/azimut
codex plugin add azimut@azimut
```

Dans Antigravity, depuis un terminal :

```bash
agy plugin install https://github.com/alferann/azimut
```

Il faut git et Python 3.11 ou plus récent, rien d'autre. Testé seulement sous Linux pour l'instant, avec Codex 0.180 et Antigravity CLI 1.6.4. Ce qui y change est dans [Dans Codex](#dans-codex) et [Dans Antigravity](#dans-antigravity).

Avec [Paseo](https://paseo.sh) (0.21.5 ou plus récent), la page est aussi un onglet à côté de tes agents. Sur chaque machine où tourne un daemon Paseo :

```bash
paseo plugin install github:alferann/azimut:paseo
```

Comme tout plugin Paseo, il tourne sans bac à sable, avec tes droits. Celui-ci ne fait que lire tes projets, ceux que Paseo connaît sur cette machine. Il lui faut aussi git et Python sur cette machine.

Paseo garde sa propre copie d'Azimut : mettre à jour le plugin de Claude Code ne la change pas. Azimut te prévient quand l'onglet est en retard ; alors, sur cette machine :

```bash
paseo plugin update azimut
```

Si tes agents testent dans un navigateur, réserve à [Playwright MCP](https://github.com/microsoft/playwright-mcp) un dossier hors de tes projets pour ses relevés de page, ses journaux et ses captures sans nom. Au-delà de 200 Mo, il y supprime les fichiers les plus anciens, y compris dans les sous-dossiers. Pour l'ajouter à Claude Code, lance cette commande dans un terminal.

```bash
claude mcp add playwright -s user -- npx -y @playwright/mcp --output-dir "$HOME/.cache/playwright-mcp-output" --output-max-size 209715200
```

Si tu utilises déjà Playwright MCP, quel que soit l'outil, règle `--output-dir` et `--output-max-size` dans ses arguments actuels. Écris le chemin en entier dans les réglages. Les captures nommées vont toujours à la racine du projet, où l'agent qui les a prises les supprime.

## Commandes

| Commande | Ce qu'elle fait |
| --- | --- |
| `/azimut` | Ouvre la page du projet et dit ce qui est en cours, ensuite et à revoir |
| `/azimut:progress` | Dit où tu en es en quelques lignes et donne la commande suivante, sans ouvrir de page |
| `/azimut architecture` | Montre les choix qui structurent le projet : ce qui était possible d'autre, le coût, les points faibles. Les dessine à partir du code s'ils n'ont jamais été écrits |
| `/azimut all` | Ouvre la page de tous tes projets |
| `/azimut idea <texte>` | Note une idée |
| `/azimut lang <en\|fr>` | Choisit la langue de l'interface |
| `/azimut theme <neon\|graphite>` | Choisit l'apparence des pages |
| `/azimut start <feature>` | Construit une feature étape par étape, l'essaie, la relit et la fusionne dans `dev` |
| `/azimut auto [feature]` | Pareil sans rien te demander, puis continue avec les features suivantes |
| `/azimut auto <description>` | Là où il n'y a pas encore de projet : le crée, règle son architecture avec toi en une discussion, puis construit seul sa première version |
| `/azimut autopilot <on\|off>` | En fait la règle sur cette machine |
| `/azimut choices` | Règle ce qu'une mise à jour d'Azimut te laisse choisir pour ce projet, et montre ou change ses réglages |
| `/azimut deliver <feature>`, `release <x.y>` | Livre une feature déjà construite, puis une version, dans git |
| `/azimut improve <feature>` | Un critique propose des améliorations à une feature livrée. Tu choisis quoi construire. L'autopilote applique les recommandations |
| `/azimut:discuss <feature>` | Approfondit une feature avant de la construire, et apporte des idées auxquelles tu n'avais pas pensé |
| `/azimut:new` | Crée un projet à partir de zéro, son architecture réglée avec toi avant tout code |
| `/azimut:convert` | Passe un projet existant à la méthode, avec ou sans fichiers GSD, ou sort de git une roadmap déjà commitée |

Pas besoin de retenir le nom d'une feature : quelques mots suffisent, et sa fiche affiche la commande à copier.

Chaque cycle (une feature discutée ou livrée, une version publiée) se termine de la même façon : Claude vérifie que tout est écrit et commité, te dit de faire `/clear` et donne la
commande suivante. `/azimut:progress` reprend ensuite le travail là où il s'est arrêté, à partir des seuls fichiers.

## L'architecture d'abord

Un nouveau projet n'a pas de code avant que tu aies vu toute son architecture et dit oui. La page montre un schéma, puis un tableau pour chaque choix qui structure le projet (langage, stockage, hébergement, connexion, services extérieurs) : les options côte à côte, pour, contre, coût par mois avec sa source, de quoi cela dépend, s'il est difficile d'en sortir. Un autre modèle l'attaque d'abord, et ses objections sérieuses sont montrées avec leur réponse. Tu règles les choix un par un, puis l'ensemble ; d'ici là, un hook refuse le code.

Viennent ensuite un squelette qui tourne, puis `/azimut start` sur la première feature : elle vient d'être discutée, elle ne l'est pas une deuxième fois. S'il y reste un point ouvert, `/azimut:discuss` ne règle que ce point.

Plus tard, une feature qui amène une autre base de données, un service payant ou une autre façon de se connecter s'arrête jusqu'à ce que tu aies réglé ce choix, dans tous les projets. Les autres ne bougent pas. En autopilote, cette feature t'attend et la suivante avance.

**Dans un projet déjà là**, `/azimut architecture` la dessine à partir du code, avec ses points faibles en mots simples. Rien ne change dans le code et rien n'est bloqué : un point faible ne devient une feature que si tu le veux.

## Autopilote

`/azimut start` ne s'arrête que pour une décision qui manque. `/azimut auto` ne s'arrête pas : il prend les features dans l'ordre de la roadmap, une version prévue après l'autre, discute seul celles qui ne sont pas prêtes, et te laisse
une question dans la fiche quand il a vraiment besoin de toi, avant de passer à la suivante. Il fusionne dans `dev` et pousse `dev`, rien d'autre : `main`, les tags et les déploiements t'attendent.

**D'une description à un MVP.** `/azimut auto une liste de courses triée par rayon` crée le projet et dessine la plus petite roadmap qui tient la description, puis s'arrête une fois, pour une courte discussion : les choix qui structurent le projet, ses versions, et ton oui à l'ensemble. Ensuite, tout se construit sans autre question. Ce qui va au-delà est listé, pas construit.

À ton retour, `/azimut:progress` t'y emmène une feature à la fois : ce qu'elle fait, ce qui a été décidé sans toi et pourquoi, ce qui a été écarté, et tu gardes, changes ou retires. Après une interruption, la même commande reprend le travail.

Petit en features, jamais en protection : connexion, secrets, données personnelles, argent et chiffrement suivent les mêmes règles dans tous les modes (pas de cryptographie maison, un test par protection, un relecteur pour la sécurité), et les
vraies clés ou le vrai argent t'attendent toujours. C'est une première version soignée, pas un audit : fais-en faire un avant de lui confier quelque chose de sérieux.

Pour l'avoir tout le temps : `/azimut autopilot on` pour une machine, un serveur par exemple, ou `autopilot = true` dans `azimut.toml` pour un projet (`false` en protège un ; en haut de `roadmap.toml`, son ancienne place, il marche toujours). Azimut ne change pas les
permissions de Claude Code : pour le laisser seul des heures, lance la session dans un mode qui ne demande rien, sur une machine où tu l'acceptes.

**Un seul fichier d'instructions.** Un projet qui suit Azimut donne ses instructions aux agents dans `AGENTS.md`, que tous les outils lisent. Codex et Antigravity le lisent tel quel ; `CLAUDE.md` tient en une ligne qui pointe vers lui, pour que Claude Code le lise dans tous les cas. Un `GEMINI.md` créé par une version précédente reste, et marche toujours. Si un `CLAUDE.md` contient encore des consignes, il est renommé au début d'une session, dans un commit à part, puis remplacé par cette ligne, et tu en es averti
avant ton premier message. Rien n'est renommé si Claude Code ne pouvait plus le lire ensuite (avant la 2.1.277, ou avec un `CLAUDE.md` dans un dossier au-dessus et les réglages par défaut) : le message dit quoi changer.

**Nouveau dans Azimut.** Quand une mise à jour apporte un choix à faire, la page de chaque projet qui n'a pas répondu le dit dans un encadré : ce qui se passe si tu ne fais rien, ce que change l'option conseillée. `/azimut choices` te pose les questions et
écrit les réponses dans l'`azimut.toml` du projet, que Claude reçoit au début de chaque session. Chaque projet répond pour lui-même, et marche comme avant d'ici là. En autopilote, Claude prend l'option conseillée et tu la revois à la relecture.

Le bouton **Commandes**, en haut de chaque page, en donne la liste, avec celle à taper maintenant ; un clic la copie.

## Dans Codex

La méthode et les fichiers sont les mêmes, donc tu peux changer d'outil au milieu d'une feature, par exemple quand l'un n'a plus de quota : ouvre l'autre dans le même dossier, demande où en est le projet, et il continue à l'étape suivante. Une étape construite dans Codex est marquée `(codex)` dans la fiche.
Si des fichiers ne sont pas commités, la session qui prend la suite demande si l'autre travaille encore avant d'y toucher.

Les commandes y commencent par `$azimut:` : `/azimut:progress` se tape `$azimut:progress`, `/azimut start <feature>` se tape `$azimut:azimut start <feature>`, et ainsi de suite. Azimut te donne toujours la bonne forme.

- **Le hook** donne à Codex les réglages du projet au début d'une session. C'est dans `/hooks` que tu lui fais confiance. D'ici là, les skills lisent les réglages eux-mêmes. Après `codex plugin marketplace upgrade azimut`, qui met Azimut à jour, Codex redemande cette confiance.
- **Git** : Codex garde `.git` en lecture seule, et te demande avant chaque commit.
- **L'autopilote a besoin d'une règle que tu ajoutes toi-même.** Sans elle, `$azimut:azimut auto` s'arrête avant d'écrire quoi que ce soit et te montre les lignes à mettre dans `~/.codex/rules/azimut.rules`. Elles laissent quelques commandes git, et Claude quand il ne fait que lire, tourner hors du bac à sable de Codex, avec tes droits et sans question, **dans tous les dossiers et toutes les sessions**, hooks git du dépôt compris : un hook qui lance les tests exécute le code que Codex vient d'écrire.
  Elles arrêtent les faux pas, pas un Codex qui veut sortir : un push forcé ou `--no-verify` peut encore passer. Protège `main` et `dev` là où le dépôt est hébergé, et supprime le fichier pour tout refermer.
- **Avec cette règle en place, n'ouvre pas un projet qui vient de quelqu'un d'autre** : un texte dans ses fichiers pourrait faire exécuter quelque chose à Codex hors de son bac à sable.
- **Claude relit la sécurité**, puisque Codex refuse de chercher des failles. Claude Code doit être installé et connecté. S'il ne répond pas, la feature est construite et testée, mais pas fusionnée, et on te le dit.
- **Qui reçoit ton code** : OpenAI, comme dans toute session de Codex, et Anthropic chaque fois que Claude est appelé : pour la sécurité, et pour ce que tu lui as confié dans `$azimut:azimut choices`. Tu es prévenu avant le premier appel. Claude travaille sur une copie et ne lance aucune commande.
- **En autopilote, Claude ne fait que lire** : il relit et juge les fiches. Il n'y construit pas, et n'y prend pas son tour dans le relais.

## Dans Antigravity

La méthode, les fichiers et les commandes sont les mêmes que dans Claude Code : `/azimut:progress`, `/azimut start <feature>`. Une feature commencée dans un autre outil continue à son étape suivante, et une étape construite ici est marquée `(antigravity)` dans la fiche. Seule la ligne de commande, `agy`, a été essayée, pas l'application ni les extensions d'éditeurs.

- **Antigravity te demande avant chaque commande**, commits compris. « Always allow in this conversation » t'épargne une partie des suivantes qui commencent pareil, pas toutes : les deux features moyennes de l'essai ont encore demandé 44 et 99 fois. La réponse gardée dans tes réglages vaudrait dans tous les projets : Azimut n'en a jamais besoin.
- **L'autopilote a besoin d'une session que tu ouvres avec des règles.** Sans elles, `/azimut auto` s'arrête avant d'écrire quoi que ce soit et te montre la commande à taper, `agy --settings` avec la liste de ce qu'elle laisse passer : quelques commandes git, `azimut.py`, les tests du projet, un dossier pour les copies, et Claude quand il ne fait que lire. **Pour cette session seulement**, elles tournent sans question, avec tes droits, et sans bac à sable là où la machine n'en a pas : les tests exécutent le code qu'Antigravity vient d'écrire. Vérifie la commande des tests qu'il te montre avant de la taper.
  Elles arrêtent les faux pas, pas un Antigravity qui veut sortir : un push forcé ou `--no-verify` peut encore passer. Protège `main` et `dev` là où le dépôt est hébergé, et n'ouvre pas une telle session dans un projet qui vient de quelqu'un d'autre.
- **En autopilote, ce qu'aucune règle ne laisse passer attend** : une installation, le réseau, un navigateur. Claude ne fait que lire, il ne construit pas et ne prend pas son tour dans le relais. Un nouveau projet commence par `/azimut:new`, pas par `/azimut auto <description>` : les règles ont besoin de ses tests.
- **Hors autopilote, ses agents ne font que lire et écrire des fichiers** : posée par un agent, la question se fermerait seule au bout d'une minute. C'est la conversation principale qui lance les tests et commite.
- **Avec son bac à sable**, les commandes passent sans réseau et sans question. La machine où Azimut a été essayé n'en a pas, donc cela n'a pas été essayé.
- **Un compte géré par une entreprise** peut refuser des commandes quoi que tu répondes. Azimut le dit alors et s'arrête.
- **Claude relit la sécurité**, comme depuis Codex : Claude Code doit être installé et connecté. S'il ne répond pas, la feature est construite et testée, mais pas fusionnée, et on te le dit.
- **Qui reçoit ton code** : Google, comme dans toute session d'Antigravity, et Anthropic ou OpenAI chaque fois que Claude ou Codex est appelé : pour la sécurité, et pour ce que tu leur as confié dans `/azimut choices`. Tu es prévenu avant le premier appel. Claude travaille sur une copie et ne lance aucune commande.

## Ce que tu vois

Les images sont en anglais, mais l'interface existe aussi en français.

**La vue d'ensemble**, l'image du haut : les versions à venir si tu en prévois, chacune avec son but, ses features et combien sont livrées, ce qui est en cours, chaque partie du projet, ses réglages, et ce que chaque modèle a apporté dans les discussions et au relais : combien de ses propositions ont été gardées, et combien de fois il a été laissé de côté.

**Tous les projets**, une ligne chacun : l'avancement, ce qui se construit, ce qui vient ensuite, ce qui t'attend.

![Tous les projets](docs/projects.webp)

**La frise** : la production et l'intégration en haut, puis chaque feature qui part de celle dont elle découle. Ce qui est prévu et les idées sont à droite.

![Frise](docs/timeline.webp)

**Les versions** : une ligne par mise en production, à ouvrir au besoin.

![Versions](docs/versions.webp)

**La fiche d'une feature**, à un clic de partout. Tu la lis, Claude construit à partir d'elle : le même texte sert aux deux.

![Fiche d'une feature](docs/sheet.webp)

**Dans Paseo**, l'onglet **Azimut** montre la même page, en onglet, dans le panneau latéral ou sur un téléphone, aux couleurs de Paseo. Un clic sur une commande l'écrit dans l'invite de l'agent à l'écran, sans l'envoyer, et la page suit le travail sans te
faire perdre ta place. Après un `/clear`, *Azimut : commande suivante*, dans la recherche (`Ctrl+K`), écrit celle qui vient ensuite.

Dans la barre latérale, chaque workspace montre où en est sa feature : `2/5` étapes, ou un avertissement quand une décision t'attend. **Azimut**, en haut, liste tous les projets que Paseo connaît sur la machine ; un clic ouvre le workspace du projet.

![Tous les projets dans Paseo](docs/paseo_projects.webp)

## Ce qui est écrit dans ton projet

Ces fichiers restent sur ton disque. Git les ignore, pour qu'un dépôt, même rendu public plus tard, ne montre jamais tes plans.

```text
roadmap.toml              les parties du projet et ses features, dans l'ordre
roadmap/<id>.md           la fiche d'une feature
roadmap/<id>.webp         son image, si elle en a une
roadmap/architecture.md   les choix qui structurent le projet, s'ils ont été dessinés
azimut.toml               comment Azimut travaille sur ce projet, si tu as choisi quelque chose
```

```toml
project = "tidebook"
summary = "Un carnet de bord pour petits voiliers."

[[area]]
id = "log"
title = "Carnet de bord"
summary = "Chaque sortie, écrite à bord."

[[feature]]
id = "photos"               # aussi le scope des commits et le nom de la branche
title = "Photos dans une sortie"
area = "log"
status = "active"           # idea, planned, active, done, retired
goal = "Joindre des photos à une sortie sans remplir le téléphone."
parent = "offline"          # la feature dont elle découle
release = "0.2"             # la version où elle est prévue, si tu en prévois

[[release]]
version = "0.2"             # sortie dès que git a le tag v0.2
goal = "Une sortie est gardée en entier, avec ses photos."
```

Les dates, les versions et ce qui est en production ne s'écrivent jamais à la main : ils sont lus dans git.

**Ce qui a été cherché est gardé.** Un prix, une limite, ce qu'un outil sait faire : la fiche concernée garde la conclusion, sa source et sa date, et Claude la lit avant toute nouvelle recherche. Seuls un prix, une limite ou une version trouvés il y a plus d'un mois sont vérifiés à nouveau.

**Leur historique** est gardé par Azimut dans `.git/azimut`, un second dépôt qu'aucun push n'envoie. Quand tu reviens d'une ancienne version qui avait encore ces fichiers, ils sont remis à la commande suivante. Toutes les branches et tous les worktrees partagent une seule roadmap. Un hook refuse un push qui les publierait.

**Ce que tu perds avec le disque.** Azimut ne les copie nulle part ailleurs : si le disque lâche, ou si le dossier du projet est supprimé, la roadmap, les fiches et leur historique sont perdus, sauf si tes propres sauvegardes les ont. Un nouveau clone a le code, pas la roadmap.

**Un projet qui a déjà commité sa roadmap** se lit comme avant, mais `/azimut:convert` passe avant toute nouvelle écriture dedans. La commande te demande d'abord ton accord, dit ce qui bloque (une feature en cours, des commits pas poussés), et laisse les fichiers de ton disque tels quels. **Le passé n'est pas réécrit** : les fiches des commits et des tags déjà envoyés s'y lisent toujours, par tout le monde si le dépôt est public.
Dans un autre clone, le prochain `git pull` retire les fichiers ; `azimut.py` donne alors la commande qui ramène la dernière version commitée.

## Langue

Les pages et les messages existent en français et en anglais. Ils suivent la langue de ton système ; `/azimut lang fr` ou `/azimut lang en` fixe ton choix pour tous tes projets, et
le bouton en haut à droite d'une page en change le temps de la visite. Ce que tu écris dans une roadmap reste dans la langue où tu l'as écrit. Les commandes sont en anglais.

## Thèmes

**Graphite**, celui des images ci-dessus, est un tableau de bord : des cartes séparées, teintées selon leur état, des étiquettes encadrées et de fines barres de progression. **Neon**, ci-dessous, est celui par défaut.
`/azimut theme graphite` choisit Graphite pour tous tes projets ; le bouton en haut à droite d'une page essaie l'autre le temps de la visite. Les couleurs d'état sont les mêmes dans les deux.

![Le même projet avec le thème Neon](docs/neon.webp)

## Git

```text
main      ──●─────────────────●──   production seulement, un tag par version
             \               /
release/0.2   \         ●───●       courte, vérifiée en pré-production, corrections seulement
               \       /
dev       ──────●──●──●──────────   intégration
                 \   /
feature/photos    ●─●               une branche par feature, supprimée après la fusion
```

- Un commit dit à quelle feature il appartient : `feat(photos): queue that survives a restart`. C'est ainsi que la page sait quand chaque feature a été construite.
- Une intention par commit, fait dès que ça marche et que ses tests passent.
- Un hook, installé une fois par clone avec `azimut.py --hook`, refuse un message mal formé, le travail direct sur `main` ou `dev`, une feature inconnue,
  et une nouveauté sur une branche `release/`. Un autre refuse un push qui publierait la roadmap. Ils ne remplacent jamais un hook que tu as déjà.
- `azimut.py --check` signale le reste : branches fusionnées toujours là, travail commencé sur une feature encore notée comme idée, commits hors de la roadmap.
- Pousser, taguer, déployer et fusionner dans `main` attendent ton accord. L'autopilote pousse `dev`, et rien d'autre.

## Agents

La conversation principale garde les décisions, la roadmap et git. Claude appelle un agent quand il apporte un regard neuf, du travail en parallèle, ou une longue lecture
dont seule la conclusion compte. Un grand dépôt a ses lecteurs, chaque question extérieure encore ouverte son chercheur, chaque étape son **constructeur**. Le brief d'un agent, c'est la fiche de la feature. Quand la même vérification échoue trois fois, Claude s'arrête et te demande.

**L'ordre d'une livraison** est le même pour toute feature moyenne ou grande. Azimut fusionne `dev` dans la branche, lance le relais si tu en as un, puis toute la suite de tests une fois. Un **testeur** qui n'a rien vu du développement essaie tout ce que la fiche promet et écrit les tests manquants. Claude essaie seulement ce que le testeur n'a pas pu essayer et ne te demande que ce qu'aucun outil n'atteint. Une fois les problèmes corrigés, les **relecteurs** nécessaires lisent le diff. Ni le testeur ni les relecteurs ne corrigent le code.

**Un modèle par rôle.** `/azimut choices` demande quel modèle développe, teste et relit, et avec quel effort : celui de la session, un autre modèle de Claude, ou un autre agent de code comme [Codex](https://github.com/openai/codex), installé et connecté.
Conseillé : l'autre outil relit, Codex ce que Claude a développé et Claude ce que Codex a développé, parce qu'un autre modèle voit d'autres erreurs. Il cherche les bugs et les coûts inutiles. Il ne peut rien changer dans le projet, mais **ton code est alors envoyé à OpenAI**, ou à Anthropic depuis Codex et Antigravity, et en autopilote cela commence avant que tu aies répondu. Si un modèle choisi pour un de ces rôles ne répond pas, celui de la session prend le relais et on te dit pourquoi. La sécurité est toujours relue par Claude, même pour une petite correction. La fiche d'une feature livrée dit qui l'a relue, combien de problèmes ont été signalés et combien étaient vrais.

**Un relais.** `/azimut choices` demande aussi quels modèles reprennent chaque feature une fois développée, l'un après l'autre, autant que tu en listes. Chacun peut changer le code, les tests,
même l'approche, et corrige ce qu'il trouve faible au lieu de le signaler ; Claude garde ou défait chaque passe, et ne garde que ce qui a une raison qui compte pour toi. Le relais remplace le
relecteur de justesse, pas le testeur ni la relecture de sécurité. Chaque passe coûte du temps et des tokens, et Codex dans le relais envoie ton code à OpenAI, Antigravity (`agy`) à Google.
Antigravity travaille sur une copie et ne fait que modifier des fichiers ; Claude lance les tests et rapporte ce qu'il garde.

**Un modèle dans la discussion.** Dans `/azimut choices`, choisis l'effort avec lequel le premier modèle du relais examine chaque fiche. Sans réponse, l'autopilote prend le réglage recommandé `discuss = "medium"`.
Tant que le choix reste en attente, avec `discuss = "off"` ou si le relais est vide, la discussion reste entre toi et Claude.
Le critique lit la fiche et le code en parallèle avec Claude. Il cherche ce qui manque, une conception plus simple et l'hypothèse à vérifier en priorité. **L'entreprise qui fournit le modèle reçoit ton code** (OpenAI pour Codex). Le critique ne reçoit rien de ta conversation et ne modifie aucun fichier.
Claude pèse les propositions, marque celles qu'il garde de leur origine, par exemple `(Codex)`, et dit pourquoi il écarte les autres. La fiche donne le décompte. Si le critique échoue ou dépasse dix minutes, la discussion continue. Un choix d'architecture reçoit quand même un avis indépendant.

**Un critique à la demande.** `/azimut improve <feature>` fait essayer une feature livrée, dans une copie du projet, par un agent qui ne l'a pas construite. Il lit aussi son code et rend quatre pistes au plus : ce que chacune change, le cas qui montre pourquoi, ce qu'elle coûte. Au moins une enlève quelque chose, s'il y a de quoi.
Tu peux en garder autant que tu veux, ou aucune. Lance `/azimut start <feature>` pour construire les étapes retenues. En autopilote, Claude note ses recommandations dans `Décidé seul` et les met en œuvre sans te demander.
Après livraison, la même commande `improve` donne un second tour sur le résultat, jamais un troisième pour la même demande. Le critique utilise le modèle de Claude choisi pour les tests, ou celui de la session si un autre outil les fait. La critique n'envoie ton code à aucune autre entreprise.

## Sous le capot

Tout est dans [`skills/azimut`](skills/azimut) : `azimut.py` lit la roadmap et git, et écrit une page HTML autonome dans `~/.cache/azimut`. Pas de serveur, pas de compte,
il n'envoie rien hors de ton ordinateur, aucune dépendance en dehors de la bibliothèque standard.
Les règles que Claude suit sont à côté : `SKILL.md`, avec une carte des phases de l'idée à la publication, et un fichier pour chaque partie lue seulement quand il le faut, comme `build.md` pour construire et livrer.

```bash
python3 skills/azimut/azimut.py <projet>           # la page
python3 skills/azimut/azimut.py <dossier> --all    # tous les projets d'un dossier
python3 skills/azimut/azimut.py <projet> --check   # ce qui ne concorde pas
python3 -B skills/azimut/test_azimut.py            # les tests
python3 -B skills/azimut/test_widths.py            # la page à toutes les largeurs, il faut Chrome
npm --prefix paseo install && npm --prefix paseo test  # le plugin Paseo, il faut Node 24
```

Les skills sont écrits en anglais, la langue que tout le monde partage ; Claude te répond dans la tienne.

## Merci

À [GSD](https://github.com/open-gsd/gsd-core), pour la discussion avant le code et les décisions écrites, et à
[claude-factory](https://github.com/kazax-inc/claude-factory), pour l'essai préalable de l'hypothèse risquée, le squelette qui tourne, le relecteur séparé de l'auteur et la roadmap à côté du chat.

## Licence

[CC BY-NC 4.0](LICENSE) : utilisable et modifiable en citant l'auteur, sans usage commercial.
