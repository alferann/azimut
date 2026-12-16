// Every text is written in both languages where it is used; roadmap.toml picks one
const french = data.lang === "fr", locale = french ? "fr-FR" : "en-GB";
const say = (en, fr) => french ? fr : en;
document.documentElement.lang = say("en", "fr");
if (french) document.querySelectorAll("[data-fr]").forEach((node) => { node.textContent = node.dataset.fr; });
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
