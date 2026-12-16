// Every text is written in both languages where it is used. The reader's setting (azimut.py --lang)
// picks one, unless they switched on the page; the switch is forgotten when that setting changes.
let lang = data.lang;
try {
  const [setting, picked] = (localStorage.getItem("azimut.lang") ?? "").split(">");
  if (setting === data.lang && picked) lang = picked;
} catch { /* no storage in some embedded views */ }
const french = lang === "fr", locale = french ? "fr-FR" : "en-GB";
const say = (en, fr) => french ? fr : en;
document.documentElement.lang = say("en", "fr");
if (french) document.querySelectorAll("[data-fr]").forEach((node) => { node.textContent = node.dataset.fr; });
document.getElementById("lang").textContent = say("Français", "English");
document.getElementById("lang").onclick = () => {
  localStorage.setItem("azimut.lang", `${data.lang}>${say("fr", "en")}`);
  location.reload();
};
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
