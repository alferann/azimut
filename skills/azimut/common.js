// The reader's settings (azimut.py --lang, --theme) pick the language and the look; the switches change
// them for this visit, and the links carry the choice to the next page.
const picked = new URLSearchParams(location.search), root = document.documentElement;
const lang = picked.get("lang") ?? data.lang;
if (picked.has("theme")) root.dataset.theme = picked.get("theme");
const choices = `?${new URLSearchParams({ lang, theme: root.dataset.theme })}`;
const choose = (choice) => { location.search = new URLSearchParams({ lang, theme: root.dataset.theme, ...choice }); };
// Every text is written in both languages where it is used
const french = lang === "fr", locale = french ? "fr-FR" : "en-GB";
const say = (en, fr) => french ? fr : en;
root.lang = say("en", "fr");
if (french) document.querySelectorAll("[data-fr]").forEach((node) => { node.textContent = node.dataset.fr; });
document.getElementById("lang").textContent = say("Français", "English");
document.getElementById("lang").onclick = () => choose({ lang: say("fr", "en") });
const other = root.dataset.theme === "graphite" ? "neon" : "graphite";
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
