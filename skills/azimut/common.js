// The reader's settings (azimut.py --lang, --theme) pick the language and the look; the switches change
// them for this visit, and the links carry the choice to the next page. In Paseo, a frame that cannot
// navigate, the plugin is told instead: it keeps the choice (data-lang, data-theme) and adds a theme of its own, with Paseo's colours.
const picked = new URLSearchParams(location.search), root = document.documentElement;
const lang = picked.get("lang") ?? root.dataset.lang ?? data.lang;
if (picked.has("theme")) root.dataset.theme = picked.get("theme");
const choices = `?${new URLSearchParams({ lang, theme: root.dataset.theme })}`;
const inPaseo = "paseoPlatform" in root.dataset;
const choose = (choice) => { if (inPaseo) parent.postMessage(choice, "*"); else location.search = new URLSearchParams({ lang, theme: root.dataset.theme, ...choice }); };
// Every text is written in both languages where it is used
const french = lang === "fr", locale = french ? "fr-FR" : "en-GB";
const say = (en, fr) => french ? fr : en;
root.lang = say("en", "fr");
if (french) document.querySelectorAll("[data-fr]").forEach((node) => { node.textContent = node.dataset.fr; });
document.getElementById("lang").textContent = say("Français", "English");
document.getElementById("lang").onclick = () => choose({ lang: say("fr", "en") });
const themes = [...(inPaseo ? ["paseo"] : []), "neon", "graphite"];
const other = themes[(themes.indexOf(root.dataset.theme) + 1) % themes.length];
document.getElementById("theme").textContent = `${say("Theme", "Thème")} ${other[0].toUpperCase()}${other.slice(1)}`;
document.getElementById("theme").onclick = () => choose({ theme: other });
const STATE = { idea: say("Idea", "Idée"), planned: say("To do", "À faire"), active: say("In progress", "En cours"), done: say("Delivered", "Livrée"), retired: say("Retired", "Retirée") };
const MARK = { idea: "◌", planned: "○", active: "●", done: "✓", retired: "×" };
const $ = (id) => document.getElementById(id);
const q = (selector) => document.querySelector(selector);
const el = (tag, text, props = {}, ...children) => {
  const node = Object.assign(document.createElement(tag), { textContent: text ?? "" }, props);
  node.append(...children);
  return node;
};
const time = (iso) => Date.parse(iso + "T00:00:00Z");
const show = (iso, options = { day: "numeric", month: "short", year: "numeric" }) =>
  new Date(time(iso)).toLocaleDateString(locale, { ...options, timeZone: "UTC" });
const plural = (n, one, many = one + "s") => `${n.toLocaleString(locale)} ${n > 1 ? many : one}`;
const mark = (f) => el("span", MARK[f.status], { className: `mark ${f.status}` });
const score = (done, total) => el("span", "", { className: "score" }, el("b", done), `/${total} ${say("delivered", "livrées")}`);
const cap = (text) => el("h4", text, { className: "cap" });
// A button that shows a command and copies it, up to the part the user has to fill in.
// In Paseo, the plugin writes a command in the prompt of the agent on screen, and never sends it.
// The page of all projects has no agent next to it: the plugin copies the command instead.
const prompted = inPaseo && !data.projects;
const inCodex = data.harness === "codex";
const tool = { codex: "Codex", antigravity: "Antigravity" }[data.harness] ?? "Claude Code";
const copier = (name) => {
  // azimut.py gives /azimut, a skill is typed $plugin:skill in Codex
  const command = inCodex ? name.replace(/^\/azimut(:?)/, (_, colon) => colon ? "$azimut:" : "$azimut:azimut") : name;
  const written = inPaseo && command.startsWith("/azimut");
  const button = el("button", command, { type: "button", className: "button", title: written && prompted ? say("Write in the prompt", "Écrire dans le prompt") : say("Copy", "Copier") });
  button.onclick = async () => {
    if (written) return parent.postMessage({ command: command.replace(/<.*/, "") }, "*");
    // Clipboard is refused in some embedded views: the text is then selected, ready to copy
    try {
      await navigator.clipboard.writeText(command.replace(/<.*/, ""));
      button.textContent = say("Copied", "Copié");
      setTimeout(() => { button.textContent = command; }, 1200);
    } catch { getSelection().selectAllChildren(button); }
  };
  return button;
};
const closable = (dialog) => {
  dialog.querySelector("header button").onclick = () => dialog.close();
  dialog.onclick = (event) => { if (event.target === dialog) dialog.close(); };
};

// The commands, the same as in the README
const COMMANDS = [
  [say("Know where things stand", "Savoir où on en est"), [
    ["/azimut:progress", say("Where you are, in the chat, and the next command. The way back in after /clear.", "Où tu en es, dans le chat, et la commande suivante. Pour reprendre après un /clear.")],
    ["/azimut", say("Opens the page of the project.", "Ouvre la page du projet.")],
    ["/azimut architecture", say("Shows the choices that shape the project, or draws them from its code.", "Montre les choix qui structurent le projet, ou les dessine à partir de son code.")],
    ["/azimut all", say("Opens the page of all your projects.", "Ouvre la page de tous tes projets.")]]],
  [say("Move a feature forward", "Faire avancer une feature"), [
    ["/azimut idea <text>", say("Notes an idea.", "Note une idée.")],
    ["/azimut:discuss <feature>", say("Digs into a feature before building it, and writes its sheet.", "Approfondit une feature avant de la construire, et écrit sa fiche.")],
    ["/azimut start <feature>", say("Builds it step by step, tries it and merges it.", "La construit étape par étape, l'essaie et la fusionne.")],
    ["/azimut auto", say("Goes on alone, feature after feature, without asking you anything.", "Continue seul, feature après feature, sans rien te demander.")],
    ["/azimut deliver <feature>", say("Checks, tests and merges it.", "La vérifie, la teste et la fusionne.")],
    ["/azimut release <x.y>", say("Puts what is delivered into production, with your go.", "Met en production ce qui est livré, avec ton accord.")],
    ["/azimut improve <feature>", say("A critic suggests changes to a delivered feature. You pick what to build. Autopilot builds the recommendations.", "Un critique propose des améliorations à une feature livrée. Tu choisis quoi construire. L'autopilote applique les recommandations.")]]],
  [say("Start with a project", "Démarrer un projet"), [
    ["/azimut:new", say("Creates a project from nothing.", "Crée un projet à partir de zéro.")],
    ["/azimut auto <description>", say("Creates a project, settles its architecture with you in one discussion, then builds its first version alone.", "Crée un projet, règle son architecture avec toi en une discussion, puis construit seul sa première version.")],
    ["/azimut:convert", say("Moves an existing project onto the method.", "Passe un projet existant à la méthode.")]]],
  [say("Settings of one project", "Réglages d'un projet"), [
    ["/azimut choices", say("What is new in Azimut to settle, and what was chosen.", "Ce qui est nouveau dans Azimut et reste à régler, et ce qui a été choisi.")]]],
  [say("Settings, for all your projects", "Réglages, pour tous tes projets"), [
    ["/azimut theme <neon|graphite>", say("The look of the pages.", "L'apparence des pages.")],
    ["/azimut autopilot <on|off>", say("On this machine, never ask before going on.", "Sur cette machine, continuer sans jamais demander.")],
    ["/azimut lang <en|fr>", say("The language of the interface.", "La langue de l'interface.")]]],
];
const lines = (title, list, className = "") => el("section", "", { className }, el("h3", title),
  ...list.map(([command, text]) => el("div", "", { className: "line" }, copier(command), el("span", text, { className: "muted" }))));
const commands = el("dialog", "", { id: "commands", ariaLabel: say("Commands", "Commandes") },
  el("header", "", {}, el("h2", say("Commands", "Commandes")), el("button", say("Close", "Fermer"), { type: "button", className: "button" })),
  ...(data.command ? [lines(say("Now, for this project", "Maintenant, pour ce projet"), [[data.command, say("The next step, from the roadmap and git.", "La suite, d'après la roadmap et git.")]], "now")] : []),
  el("section", prompted
    ? say("A click writes the command in the prompt of your agent: read it, then press Enter. For a bug, no command: describe it.", "Un clic écrit la commande dans le prompt de ton agent : relis-la, puis appuie sur Entrée. Pour un bug, pas de commande : décris-le.")
    : say(`A click copies the command, to paste in ${tool}. For a bug, no command: describe it.`, `Un clic copie la commande, à coller dans ${tool}. Pour un bug, pas de commande : décris-le.`), { className: "muted" }),
  ...COMMANDS.map(([title, list]) => lines(title, list)));
document.body.append(commands);
closable(commands);
$("help").textContent = say("Commands", "Commandes");
$("help").onclick = () => commands.showModal();
