"""The page at every width, with a mouse and with a finger: python3 test_widths.py

Needs a Chrome or Chromium (set CHROME if it has another name), nothing else.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import azimut
from azimut import build, render, setting
from test_azimut import Repo

WIDTHS = (280, 320, 390, 480, 640, 800, 1120)
CHROMES = ("google-chrome-stable", "google-chrome", "chromium", "chromium-browser")
TOUCH = (
    "--blink-settings=primaryPointerType=2,availablePointerTypes=2,"
    "primaryHoverType=1,availableHoverTypes=1"
)
LONG = "Un titre de feature vraiment long, comme on en écrit quand on note une idée"
WORD = "un_identifiant_beaucoup_trop_long_pour_une_colonne_etroite"
# What is written in azimut.toml is shown, never run
TRAP = "<img src=x onerror=parent.trapped=1></script><script>parent.trapped=1</script>"
CHOICES = f"""
[[choice]]
id = "team"
feature = "team"
open = true
title = ["Team", "Équipe"]
question = ["Which model for what?", "{LONG} ?"]
unanswered = ["One does all.", "{LONG}."]
[[choice.option]]
value = {{ build = "fast", review = "other" }}
label = ["Two models", "{WORD}"]
changes = ["One builds, another reviews.", "{LONG}."]
[[choice]]
id = "moved"
feature = "moved"
title = ["The page moved", "{LONG}"]
unanswered = ["It is elsewhere.", "{WORD}"]
"""
MACHINE = "Autopilot|The setting of each machine applies."
RELAY = "Relay|No relay: a reviewer reads each feature, as before.|Model in the discussion|The discussion stays between you and Claude, as before."
SESSION = f"Models|The model of the session does all three.|{RELAY}"
NEWS = "New in Azimut: 1 choice to make, 1 change to read|/azimut choices|Which model for what?|If you do nothing: One does all.|Recommended: Two models. One builds, another reviews.|The page moved|It is elsewhere."
# azimut.toml, then the box and the settings on the page, in English
ANSWERS = [
    (None, NEWS, f"{MACHINE}|{SESSION}|Team|to choose"),
    ("autopilot = false", NEWS, f"Autopilot|Never|{SESSION}|Team|to choose"),
    ('team = { review = "other", build = "fast" }',
     "New in Azimut: 1 change to read|/azimut choices|The page moved|It is elsewhere.",
     f"{MACHINE}|{SESSION}|Team|review: other|build: fast"),
    (f"moved = 'seen'\n[team]\n'{TRAP}' = '{TRAP}'\nlist = [1, '<b>']\nday = 2026-01-02\non = true",
     None, f"""{MACHINE}|{SESSION}|Team|{TRAP}: {TRAP}|list: [1,"<b>"]|day: 2026-01-02|on: true"""),
    (f"moved = 'seen'\nteam = '{TRAP}'", None, f"{MACHINE}|{SESSION}|Team|{TRAP}"),
    ("moved = 'seen'\nteam = inf", None, f"{MACHINE}|{SESSION}|Team|Infinity"),
    ("moved = 'seen'\n[team]\na = nan\nb = { c = [2026-01-02] }", None, f'{MACHINE}|{SESSION}|Team|a: NaN|b: {{"c":["2026-01-02"]}}'),
    ("moved = 'seen'\nteam = ''", None, f'{MACHINE}|{SESSION}|Team|""'),
    ("moved = 'seen'\nteam = {}", None, f"{MACHINE}|{SESSION}|Team|{{}}"),
    # the models: one line for each role, whatever the answer; what is refused goes to the session
    ("moved = 'seen'\nteam = 1\nmodels = { build = 'session', test = 'session', review = 'codex high' }",
     None, f"{MACHINE}|Models|build: session|test: session|review: codex high|{RELAY}|Team|1"),
    ("moved = 'seen'\nteam = 1\nmodels = 'session'",
     None, f"{MACHINE}|Models|build: session|test: session|review: session|{RELAY}|Team|1"),
    (f"moved = 'seen'\nteam = 1\n[models]\nreview = '{TRAP}'\nbuild = 'opus high'\n'{TRAP}' = 'opus'",
     None, f"{MACHINE}|Models|build: opus high|test: session|review: session|{RELAY}|Team|1"),
    (f"team = {TRAP}", None, 'The file cannot be read: see "To put right" above. Until then, Azimut works with its defaults, autopilot off.'),
]  # fmt: skip

# The reviews of one sheet, then the panel in English: each row as it is unfolded, then what cannot be counted
REVIEWS = f"""
- relay 2, codex/{WORD}-6.3 high: 4 changes, 3 kept
- relay 2, codex/{WORD}-6.3 high, second reading: 1200 changes, 1100 kept
- relay 3, codex/{WORD}-6.3 left out (quota)
- discussion, codex/{WORD}-6.3 medium: 2 points, 0 kept
- relay 4, __proto__ low: 0 changes, 0 kept
- relay 5, waits: started
- relay 6, away high left out (quota)
- relay 7, away high left out (quota)
- relay 8, {TRAP}: 1 change, 1 kept
- relay 9, fable: {"9" * 100} changes, 1 kept
"""
# those of a retired feature: they count too, with the same model behind another tool
RETIRED = f"""## Relectures
- relais 2, other/{WORD}-6.3 low : 2 proposés, 2 gardés
- relais 3, zeta high : 5 proposés, 5 gardés
"""
BROUGHT = [
    f"{WORD}-6.3|0 kept of 2|1 feature|1,105 kept of 1,206|2 features, 1 left out",
    "0 of 2 · medium|3 of 4 · high|1,100 of 1,200 · high|left out|2 of 2 · low",
    "zeta|–||5 kept of 5|1 feature", "5 of 5 · high",  # the most kept first, then the name
    "__proto__|–||nothing proposed|1 feature", "nothing proposed · low",
    "away|–||left out|2 times", "left out · high|left out · high",
    "waits|–||running|", "running",
    f"Cannot be counted|{WORD}|relay 8, {TRAP}: 1 change, 1 kept",
    f"Cannot be counted|{WORD}|relay 9, fable: {'9' * 100} changes, 1 kept",
]  # fmt: skip

# The releases to come in English: each one, then what has none
PLAN = [
    "next release: 1.9|1.9|0 of 1 delivered|Share a day.|Day link",
    f"2.0|1 of 3|{LONG}|✓ Vue du mois|● {WORD}|{LONG}",
    f"{WORD}|no feature yet|{TRAP}",
    "Without a release: 1 feature to build, 8 ideas",
]

# The architecture: what comes from the file is text, and only an address in http or https is a link
ARCHITECTURE = f"""# Architecture
## Drawing
Browser (phone) -> {WORD} ({LONG}) + {TRAP}
- Objection (fable high): {TRAP}
## Storage
| | SQLite | {WORD} | {LONG} | Hosted |
|---|---|---|---|---|
| For | **one** file | {TRAP} | {LONG} | {WORD} |
| Against | one machine | {LONG} | {WORD} | theirs |
| Cost a month | 0 € | 5 € | unknown | 0 € up to 1 GB |
| Depends on | nothing | a server | a server | one company |
| To leave it | easy | easy | easy | |
- Source ({WORD}): https://example.com/{WORD}?a=1, 2026-12-28
- Source ({WORD}): see <https://me@example.org/b>. Or (HTTP://example.net), 2026-12-27
- Source (Hosted): javascript:parent.trapped=1, 2026-12-28
- Source (Hosted): data:text/html,{TRAP}, 2026-12-28
- Source (Hosted): https://[, 2026-12-28
- Recommended: SQLite
- Why here: one family.
- Would change it: a second machine.
- Objection (codex/{WORD}): too slow.
- Answer: tried, no.
- Before: Hosted, 2026-11-02: it closed.
- Chosen: {WORD}, 2026-12-28
## {TRAP}
| | Python |
|---|---|
| For | known |
| Against | slow |
| Cost a month | 0 |
| Depends on | nothing |
| To leave it | easy |
- Only one: the library.
- Why here: known.
- Would change it: nothing.
## Small choices
- Tests with `pytest`
- {LONG}
## Reviews
- discussion, codex/{WORD} medium: 5 points, 1 kept
- discussion, fable high left out (quota)
"""
# in English: where it stands, then all that is not a cell; the cells of the cost; the links
SEEN = [
    f"1 of 3 choices settled · no code before your yes|Browser|phone|{WORD}|{LONG}|{TRAP}|Objection of fable high: {TRAP} Answer: none yet"
    f"|Storage|✓ chosen by you, 28 Dec 2026|SQLite (recommended)|✓ {WORD}|{LONG}|Hosted|Why here: one family. Would change it: a second machine."
    f"|Objection of codex/{WORD}: too slow. Answer: tried, no.|Before: Hosted, 2 Nov 2026: it closed."
    f"|{TRAP}|● to settle|Python|Only one option: the library.|Why here: known. Would change it: nothing."
    f"|Small choices|● to settle|Tests with pytest · {LONG}|Read by: {WORD}, 1 kept of 5; fable, left out",
    "0 €|5 €example.com, read 28 Dec 2026see <example.org>. Or (example.net), read 27 Dec 2026|unknown"
    f"|0 € up to 1 GBjavascript:parent.trapped=1, read 28 Dec 2026data:text/html,{TRAP}, read 28 Dec 2026https://[, read 28 Dec 2026|0",
    f"https://example.com/{WORD}?a=1|https://me@example.org/b|http://example.net/",
]
STANDS = {
    "draft": "1 of 3 choices settled · no code before your yes",
    "approved": "approved by you · 2 to settle",
    "observed": "read from the code already there · 2 to settle",
}

# The frames have the width under test, as a side panel would: the window does not change
PROBE = """<!doctype html><meta charset="utf-8"><body><script>
const pages = __PAGES__, gathered = __GATHERED__, odd = __ODD__, answers = __ANSWERS__, plan = __PLAN__, architecture = __ARCHITECTURE__, seen = __SEEN__, stands = __STANDS__, brought = __BROUGHT__, widths = __WIDTHS__, touch = __TOUCH__, bad = new Set();
const shown = (node) => node.checkVisibility() && node.getBoundingClientRect().width > 0;
const name = (node) => `${node.localName}#${node.id}.${node.getAttribute("class") ?? ""} "${node.textContent.trim().slice(0, 30)}"`;
function measure(doc, where) {
  const view = doc.defaultView, scope = doc.querySelector("dialog[open]") ?? doc.body, wide = doc.documentElement.clientWidth;
  const tell = (what) => bad.add(`${where}: ${what}`);
  for (const box of [doc.documentElement, scope]) if (box.scrollWidth > box.clientWidth) tell(`overflows by ${box.scrollWidth - box.clientWidth} px`);
  for (const node of scope.querySelectorAll("*")) {
    if (!shown(node) || (scope === doc.body && node.closest("dialog"))) continue;
    const box = node.getBoundingClientRect(), style = view.getComputedStyle(node);
    if (!node.closest(".scroll, pre, table") && (box.right > wide + 1 || box.left < -1)) tell(`out of the frame: ${name(node)}`);
    const cut = (style.overflowX !== "visible" && !/auto|scroll/.test(style.overflowX) && node.scrollWidth > node.clientWidth + 1)
      || (style.overflowY !== "visible" && !/auto|scroll/.test(style.overflowY) && node.scrollHeight > node.clientHeight + 1);
    // Cut text is fine when pressing it opens the whole of it
    if (cut && !(node instanceof view.SVGElement) && !node.closest("button, a")) tell(`cut: ${name(node)}`);
    if (touch && node.matches("button, summary, a, [role=button]") && box.height < 43.5) tell(`${Math.round(box.height)} px high: ${name(node)}`);
  }
}
async function frame(html, width) {
  const node = document.createElement("iframe");
  node.style.cssText = `width: ${width}px; height: 800px; border: 0`;
  node.srcdoc = html;
  document.body.append(node);
  await new Promise((done) => { node.onload = done; });
  return node;
}
const frames = (doc) => new Promise((done) => doc.defaultView.requestAnimationFrame(() => doc.defaultView.requestAnimationFrame(done)));
async function probe() {
  for (const [look, html] of Object.entries(pages)) for (const width of widths) {
    const node = await frame(html, width), doc = node.contentDocument;
    const at = (view) => `${look} ${width}${touch ? " touch" : ""} ${view}`;
    for (const button of doc.querySelectorAll("nav button")) {
      button.click();
      doc.querySelectorAll("details").forEach((box) => { box.open = true; });
      measure(doc, at(button.dataset.view));
    }
    doc.querySelector("[data-view=timeline]").click();
    for (const feature of doc.querySelectorAll("#tree button.name")) {
      // Pressed where a finger would land, whatever lies on top
      feature.scrollIntoView({ block: "center" });
      const { x, y, height } = feature.getBoundingClientRect();
      doc.elementFromPoint(x + 60, y + height / 2).dispatchEvent(new MouseEvent("click", { bubbles: true }));
      if (doc.getElementById("heading").textContent !== feature.title) bad.add(`${at("timeline")}: pressing "${feature.title}" does not open it`);
      doc.querySelectorAll("dialog details").forEach((box) => { box.open = true; });
      measure(doc, at("sheet"));
      const down = doc.querySelector("#key .button").getBoundingClientRect().bottom - doc.getElementById("detail").getBoundingClientRect().top;
      if (down > 320) bad.add(`${at("sheet")}: command ${Math.round(down)} px down`);
      doc.getElementById("detail").close();
    }
    doc.getElementById("help").click();
    measure(doc, at("commands"));
    node.remove();
  }
  // The page of all projects: the same rules, and in Paseo a row says which project was pressed
  for (const [look, html] of Object.entries(gathered)) for (const width of widths) {
    const node = await frame(html, width), doc = node.contentDocument, at = `${look} ${width}${touch ? " touch" : ""} all projects`;
    if (doc.querySelectorAll("#rows a").length !== 3) bad.add(`${at}: ${doc.querySelectorAll("#rows a").length} projects`);
    if (!doc.querySelector("#rows a > div:nth-child(4) .task")?.textContent.includes("Day link")) bad.add(`${at}: next skips the idea of 1.9`);
    measure(doc, at);
    if ([...doc.querySelectorAll("#rows .cells i")].some((cell) => cell.getBoundingClientRect().width < 1)) bad.add(`${at}: a part of the progress cannot be seen`);
    doc.getElementById("help").click();
    measure(doc, `${at}, commands`);
    node.remove();
  }
  // Whatever is written in one project is shown, never run, and the others still show
  window.trapped = 0;
  for (const platform of ["", ' data-paseo-platform="web"']) {
    const node = await frame(odd.replace("<html", `<html${platform}`), 390), doc = node.contentDocument;
    await frames(doc);
    const names = [...doc.querySelectorAll("#rows h3")].map((found) => found.textContent);
    if (names.length !== 6 || [...doc.querySelectorAll("#rows .flag")].some((flag) => flag.textContent.includes("decision")) || !names.includes("Good") || !names.some((text) => text.startsWith("<img"))) bad.add(`odd projects: the page lists ${JSON.stringify(names)}`);
    if (!doc.getElementById("problems").textContent.includes("unread: ")) bad.add("odd projects: the broken one is not said");
    if (window.trapped || doc.querySelector("main img")) bad.add("odd projects: what they say was run");
    node.remove();
  }
  // New in Azimut and the settings: each azimut.toml gives the box and the section it should
  for (const [file, page, box, settings] of answers) {
    window.trapped = 0;
    const node = await frame(page, 390), doc = node.contentDocument;
    const read = (selector) => [...doc.querySelectorAll(selector)].filter((found) => found.checkVisibility()).map((found) => found.textContent).join("|") || null;
    const news = read("#news :is(h2, h3, p, button)"), told = read("#settings :is(dt, dd > div, p)");
    if (news !== box) bad.add(`${file}: the box says ${news}`);
    if (told !== settings) bad.add(`${file}: the settings say ${told}`);
    if (settings.startsWith("The file") && !/azimut.toml: .*line 1/.test(doc.getElementById("problems").textContent)) bad.add(`${file}: where it is broken is not said`);
    await frames(doc);
    if (window.trapped || doc.querySelector("main img")) bad.add(`${file}: what it says was run`);
    node.remove();
  }
  // The releases to come: the panel, the sheet behind a feature, and no panel without a release
  {
    window.trapped = 0;
    const node = await frame(answers[0][1], 390), doc = node.contentDocument, panel = doc.getElementById("plan");
    const told = [...panel.querySelectorAll("header .mono, h3, div > .mono, p, .what button")].map((found) => found.textContent).join("|");
    if (told !== plan.join("|")) bad.add(`the releases to come: ${told}`);
    await frames(doc);
    if (window.trapped || panel.querySelector("img")) bad.add("the releases to come: what they say was run");
    const next = doc.querySelector("#now > div:nth-child(2) .task")?.textContent;
    if (!next?.includes("Day link") || !next.includes("to discuss")) bad.add(`next skips the idea of 1.9: ${next}`);
    panel.querySelectorAll(".what button")[1].click();
    if (doc.getElementById("heading").textContent !== "Vue du mois") bad.add("the releases to come: a feature does not open its sheet");
    node.remove();
    const none = await frame(answers[0][1].replace(/"plan": \\[.*?\\], "to_release"/, '"plan": [], "to_release"'), 390);
    if (none.contentDocument.getElementById("plan").checkVisibility()) bad.add("the releases to come: an empty panel shows");
    await frames(none.contentDocument);
    none.remove();
  }
  // The architecture: a draft is open, the others are one line; nothing of it runs, and without the key there is no panel
  for (const [state, html] of Object.entries(architecture)) for (const width of [390, 1120]) {
    window.trapped = 0;
    const node = await frame(html, width), doc = node.contentDocument, panel = doc.getElementById("architecture"), at = `architecture, ${state} ${width}`;
    const read = (selector) => [...panel.querySelectorAll(selector)].map((found) => found.textContent.trim()).join("|");
    if (panel.checkVisibility() !== (state !== "none")) bad.add(`${at}: the panel ${panel.checkVisibility() ? "shows" : "is hidden"}`);
    if (state !== "none") {
      if (read("summary > .mono") !== stands[state]) bad.add(`${at}: it stands at ${read("summary > .mono")}`);
      if (panel.open !== (state === "draft") || (!panel.open && panel.getBoundingClientRect().height > 100)) bad.add(`${at}: ${panel.open ? "open" : `${panel.getBoundingClientRect().height} px high`}`);
      panel.querySelector("summary").focus();
      if (doc.activeElement !== panel.querySelector("summary")) bad.add(`${at}: the keyboard cannot reach it`);
    }
    if (state === "draft") {
      const told = [read("summary > .mono, .path span > div > *, h3, .top > .mono, thead th, :scope > div > p"), read("tr:nth-child(3) td"), [...panel.querySelectorAll("a")].map((link) => link.href).join("|")];
      told.forEach((text, i) => { if (text !== seen[i]) bad.add(`${at}: ${text}`); });
      if ([...panel.querySelectorAll("a")].some((link) => link.target !== "_blank" || !link.relList.contains("noopener"))) bad.add(`${at}: a link takes the place of the page`);
      const cell = panel.querySelector("tbody td"), name = doc.defaultView.getComputedStyle(cell, "::before").content;
      if ((name === '"SQLite"') !== (width === 390)) bad.add(`${at}: before a cell, ${name}`);
    }
    await frames(doc);
    if (window.trapped || doc.querySelector("main img")) bad.add(`${at}: what it says was run`);
    node.remove();
  }
  {
    // the frame of Paseo opens no link: the whole address is written
    const node = await frame(architecture.draft.replace("<html ", '<html data-paseo-platform="web" '), 390), panel = node.contentDocument.getElementById("architecture");
    if (panel.querySelector("a") || !panel.textContent.includes(seen[2].split("|")[0])) bad.add("architecture, in Paseo: an address cannot be read");
    await frames(node.contentDocument);
    node.remove();
  }
  // What each model brought: the panel, the sheet behind a pass, and no panel without a line
  {
    const node = await frame(answers[0][1], 1120), doc = node.contentDocument, panel = doc.getElementById("models");
    const read = (box, selector) => [...box.querySelectorAll(selector)].map((found) => found.textContent).join("|");
    const told = [...panel.querySelectorAll("details")].flatMap((box) => [read(box, "summary > span, .cell > span:not(.stage), .sub"), read(box, ".pass > .muted")])
      .concat([...panel.querySelectorAll(".unread")].map((box) => read(box, ":scope > *")));
    if (JSON.stringify(told) !== JSON.stringify(brought)) bad.add(`what each model brought: ${JSON.stringify(told)}`);
    const french = await frame(pages.neon, 1120), first = read(french.contentDocument.querySelector("#models details"), "summary > span, .cell > span:not(.stage), .sub").replace(/\\s/g, " ");
    if (first !== `${brought[0].split("|")[0]}|0 gardé sur 2|1 feature|1 105 gardés sur 1 206|2 features, laissé de côté 1 fois`) bad.add(`what each model brought, in French: ${first}`);
    french.remove();
    panel.querySelector("details").open = true;
    panel.querySelector(".pass").click();
    if (!doc.getElementById("detail").open || doc.getElementById("heading").textContent !== brought.at(-1).split("|")[1]) bad.add("what each model brought: a pass does not open its feature");
    node.remove();
    const none = await frame(answers[0][1].replace(/"passes": \\[\\{.*?\\}\\]/g, '"passes": []'), 390);
    if (none.contentDocument.getElementById("models").checkVisibility()) bad.add("what each model brought: an empty panel shows");
    await frames(none.contentDocument); // the next probe counts frames from here
    none.remove();
  }
  // The divider moves: same page, redrawn, at the place where it was
  const html = Object.values(pages)[0], node = await frame(html, 1120), doc = node.contentDocument;
  doc.querySelector("[data-view=timeline]").click();
  const drawn = (page) => page.querySelector("#tree .scroll").innerHTML;
  const before = drawn(doc);
  doc.querySelector("#tree button.name").click();
  for (const width of [320, 1120]) {
    node.style.width = `${width}px`;
    await frames(doc);
    const fresh = await frame(html, width);
    fresh.contentDocument.querySelector("[data-view=timeline]").click();
    if (drawn(doc) !== drawn(fresh.contentDocument)) bad.add(`resized to ${width}: not drawn as a page opened at that width`);
    if (width === 320 && drawn(doc) === before) bad.add("resized to 320: not redrawn");
    if (!doc.getElementById("detail").open || doc.getElementById("timeline").hidden) bad.add(`resized to ${width}: view or sheet lost`);
    fresh.remove();
  }
  node.remove();
  // In Paseo: a command is handed over, not copied, and the page says where the reader is, to come back there when it is loaded again
  const said = [], wait = (ms) => new Promise((done) => setTimeout(done, ms));
  addEventListener("message", (event) => said.push(event.data));
  const paseo = (place) => html.replace("<html ", `<html data-paseo-platform="web" ${place ? `data-place="${JSON.stringify(place).replaceAll('"', "&quot;")}" ` : ""}`);
  const where = (page) => ({ timeline: !page.getElementById("timeline").hidden, sheet: page.getElementById("detail").open && page.getElementById("heading").textContent,
    y: page.defaultView.scrollY, sheetY: page.getElementById("detail").scrollTop, chart: page.querySelector("#tree .scroll").scrollLeft,
    folds: [...page.querySelectorAll("details")].map((box) => Number(box.open)).join("") });
  const first = await frame(paseo(), 390), page = first.contentDocument;
  await frames(page);
  page.querySelector("#news .button").click();
  await wait(50);
  if (said.find((message) => message.command)?.command !== "/azimut choices") bad.add(`in Paseo: the choices are not handed over, ${JSON.stringify(said)}`);
  said.length = 0;
  page.querySelector("[data-view=timeline]").click();
  for (const name of page.querySelectorAll("#tree button.name")) { name.click(); if (page.querySelector("#key .button").textContent.startsWith("/azimut")) break; }
  page.querySelector("#key .button").click();
  page.querySelector("#tree .scroll").scrollLeft = 30;
  page.defaultView.scrollTo(0, 40);
  page.getElementById("detail").scrollTop = 60;
  await wait(400);
  const command = said.find((message) => message.command)?.command, place = said.findLast((message) => message.place)?.place, left = where(page);
  if (!command?.startsWith("/azimut ")) bad.add(`in Paseo: the command is not handed over, ${JSON.stringify(said)}`);
  if (!(left.timeline && left.sheet && left.y === 40 && left.sheetY === 60)) bad.add(`in Paseo: the probe could not move, ${JSON.stringify(left)}`);
  first.remove();
  const again = await frame(paseo(place), 390);
  await wait(100);
  if (JSON.stringify(where(again.contentDocument)) !== JSON.stringify(left)) bad.add(`in Paseo: loaded again at ${JSON.stringify(where(again.contentDocument))}, the reader was at ${JSON.stringify(left)}`);
  again.remove();
  said.length = 0;
  const inside = (y) => Object.values(gathered)[0].replace("<html ", `<html data-paseo-platform="web" data-place="{&quot;y&quot;:${y}}" `);
  const list = await frame(inside(0), 390);
  await frames(list.contentDocument);
  list.contentDocument.querySelectorAll("#rows a")[1].click();
  list.contentWindow.scrollTo(0, 120);
  await wait(400);
  if (said.find((message) => message.open)?.open !== "/projects/second") bad.add(`in Paseo: the project pressed is not said, ${JSON.stringify(said)}`);
  list.contentDocument.querySelectorAll("button.link").forEach((button) => button.click());
  await wait(50);
  if (said.filter((message) => message.open).map((message) => message.open).join() !== "/projects/second,/broken,/other") bad.add(`in Paseo: a project without a row cannot be opened, ${JSON.stringify(said)}`);
  if (said.findLast((message) => message.place)?.place.y !== 120) bad.add(`in Paseo: all projects do not say where the reader is, ${JSON.stringify(said)}`);
  list.remove();
  const listed = await frame(inside(120), 390);
  await frames(listed.contentDocument);
  if (listed.contentWindow.scrollY !== 120) bad.add(`in Paseo: all projects loaded again at ${listed.contentWindow.scrollY}`);
  listed.remove();
  // The frame of Paseo is sandboxed: it may have no size yet while the page is read, and only the page itself can say where it is
  const closed = document.createElement("iframe"), tells = `<script>addEventListener("message", () => parent.postMessage({ where: (${where})(document) }, "*"))<\\/script>`;
  closed.sandbox = "allow-scripts";
  closed.style.cssText = "width: 390px; height: 800px; border: 0; display: none";
  closed.srcdoc = paseo(place) + tells;
  document.body.append(closed);
  await new Promise((done) => { closed.onload = done; });
  closed.style.display = "block";
  await wait(400);
  closed.contentWindow.postMessage("where", "*");
  await wait(100);
  const landed = said.findLast((message) => message.where)?.where;
  if (JSON.stringify(landed) !== JSON.stringify(left)) bad.add(`in the frame of Paseo: loaded again at ${JSON.stringify(landed)}, the reader was at ${JSON.stringify(left)}`);
  closed.remove();
  // What was unfolded makes the page longer: it is unfolded again, or the scroll would stop short
  said.length = 0;
  const long = await frame(paseo(), 390), unfolded = long.contentDocument;
  await frames(unfolded);
  unfolded.querySelector("[data-view=versions]").click();
  unfolded.querySelectorAll("#versions details, #models details").forEach((box) => { box.open = true; });
  unfolded.querySelector("#versions .inside button").click();
  unfolded.querySelector("#body details").open = true;
  unfolded.defaultView.scrollTo(0, 1e6);
  unfolded.getElementById("detail").scrollTop = 1e6;
  await wait(400);
  const far = where(unfolded), then = said.findLast((message) => message.place)?.place;
  if (!(far.y > 0 && far.folds.includes("1"))) bad.add(`in Paseo: the probe could not unfold, ${JSON.stringify(far)}`);
  long.remove();
  const longer = await frame(paseo(then), 390);
  await wait(100);
  if (JSON.stringify(where(longer.contentDocument)) !== JSON.stringify(far)) bad.add(`in Paseo: unfolded, loaded again at ${JSON.stringify(where(longer.contentDocument))}, the reader was at ${JSON.stringify(far)}`);
  longer.remove();
  // A sheet that is gone, a place from nowhere: the page still opens
  const lost = await frame(paseo({ view: "versions", sheet: "gone", y: 1e6, sheetY: 1e6, at: 1e6 }), 390);
  if (lost.contentDocument.getElementById("versions").hidden || lost.contentDocument.getElementById("detail").open) bad.add("in Paseo: a sheet that is gone keeps the page from opening");
  lost.remove();
}
probe().catch((error) => bad.add(String(error.stack))).then(() => fetch("/", { method: "POST", body: JSON.stringify([...bad]) }));
</script>"""


def example(repo: Repo) -> dict[str, object]:
    """Return the data of a project with long names, every state and old commits."""
    features = [
        ("agenda", LONG, "done", 'delivered = 2026-03-02\nreview = ["Sur mobile"]'),
        ("agenda_mois", "Vue du mois", "done", 'delivered = 2026-04-02\nparent = "agenda"\nrelease = "2.0"'),
        (WORD, WORD, "active", 'parent = "agenda_mois"\nrelease = "2.0"'),
        ("export", "Export", "planned", f'parent = "{WORD}"'),
        ("import", LONG, "planned", 'release = "2.0"'),
        ("partage", "Partage", "idea", 'release = "0.9"'),  # unknown: to put right, not without one
        ("day_link", "Day link", "idea", 'release = "1.9"'),
        ("vieille", "Ancienne", "retired", ""),
        *((f"idee_{n}", f"Idée {n}", "idea", "") for n in range(8)),
    ]  # fmt: skip
    areas = {"journal": "Journal", "reglages": "Réglages et préférences"}
    text = f'project = "Un projet au nom assez long"\nsummary = "{LONG}."\narchitecture = "draft"\n'
    for area, title in areas.items():
        text += f'[[area]]\nid = "{area}"\ntitle = "{title}"\nsummary = "{LONG}."\n'
    for i, (name, title, status, more) in enumerate(features):
        area = list(areas)[i > 3]
        text += f'[[feature]]\nid = "{name}"\ntitle = "{title}"\narea = "{area}"\n'
        text += f'status = "{status}"\ngoal = "{LONG}, {LONG}."\n{more}\n'
    for version, goal in (("1.9", "Share a day."), ("2.0", LONG), (WORD, TRAP)):
        text += f"[[release]]\nversion = '{version}'\ngoal = '{goal}'\n"
    (repo.root / "roadmap.toml").write_text(text)
    sheets = repo.root / "roadmap"
    sheets.mkdir()
    (sheets / f"{WORD}.md").write_text(
        f"## Parcours\n1. {LONG}\n2. `{WORD}/{WORD}.py`\n\n## Décisions\n- **{LONG}** : {WORD}\n\n"
        f"| Quand | Quoi | Pourquoi |\n| --- | --- | --- |\n| {WORD} | {LONG} | {WORD} |\n\n"
        f"```\n{WORD} {WORD} {WORD}\n```\n\n## À décider\n- {LONG} ?\n\n## Étapes\n- [x] une\n- [ ] {LONG}\n\n## Relectures{REVIEWS}"
    )  # fmt: skip
    (sheets / "vieille.md").write_text(RETIRED)
    (sheets / "architecture.md").write_text(ARCHITECTURE)

    def commit(day: str, subject: str) -> None:
        os.environ["GIT_AUTHOR_DATE"] = os.environ["GIT_COMMITTER_DATE"] = (
            f"{day}T12:00"
        )
        assert repo.commit(subject), subject

    repo.git("add", ".")
    commit("2026-01-05", "chore: start")
    for day, name in (("01-10", "agenda"), ("02-03", "vieille"), ("03-02", "agenda")):
        commit(f"2026-{day}", f"feat({name}): {LONG}")
    repo.git("tag", "-a", "v1.0", "-m", LONG, "-m", f"{LONG}\n- {WORD}")
    commit("2026-04-02", f"fix(agenda_mois): {WORD}")
    repo.git("tag", "-a", "v1.1", "-m", "Vue du mois")
    repo.git("checkout", "-b", "dev")
    repo.git("checkout", "-b", f"feature/{WORD}")
    commit("2026-05-06", f"feat({WORD}): {LONG}")
    data = build(repo.root)[0]
    data["index"] = True  # with the link to all projects
    return data


def answered(root: Path, data: dict[str, object]) -> list[list[str | None]]:
    """Return the page for each azimut.toml, and what it should say."""
    cases = []
    for file, box, settings in ANSWERS:
        if file:
            (root / "azimut.toml").write_text(file)
        told = build(root)[0] if file else data
        cases.append([file, render(told | {"lang": "en"}), box, settings])
    return cases


def architectures(data: dict[str, object]) -> dict[str, str]:
    """Return the page for each state of the architecture, and without one."""
    found = data["architecture"]
    pages = {state: found | {"state": state} for state in STANDS} | {"none": None}
    return {state: render(data | {"lang": "en", "architecture": told}) for state, told in pages.items()}  # fmt: skip


def odd_projects(folder: Path) -> str:
    """Return the page of projects that say anything, next to a good one."""
    feature = '[[feature]]\nid = "a"\ntitle = "{}"\nstatus = "active"\n{}\n'
    texts = {
        "good": 'project = "Good"\n' + feature.format("A", ""),
        "trap": f'project = "{TRAP}"\nsummary = "{TRAP}"\n' + feature.format(TRAP, ""),
        "types": "project = { a = 1 }\nsummary = [nan, 2026-01-02]\n"
        + feature.format("A", "goal = 3\nreview = 3\ndelivered = []"),
        "unread": f"{TRAP} = ",
        "thrown": 'project = { toString = "Demo" }\n' + feature.format("A", ""),
        "far": 'project = "Far"\n' + feature.format("A", ""),
        "idea": 'project = "Idea"\n[[feature]]\nid = "a"\ntitle = "A"\nstatus = "idea"\n',
    }
    for name, text in texts.items():
        (folder / name).mkdir(parents=True)
        repo = Repo(str(folder / name))
        (repo.root / "roadmap.toml").write_text(text)
        if name == "idea":  # its question waits for a discussion, not for an answer
            (repo.root / "roadmap").mkdir()
            (repo.root / "roadmap" / "a.md").write_text("## To decide\n- Which?\n")
        repo.git("add", ".")
        year = {"GIT_COMMITTER_DATE": "@3093527980800 +0000", "GIT_AUTHOR_DATE": "@3093527980800 +0000"}  # fmt: skip
        os.environ |= year if name == "far" else {}
        repo.commit("chore: start")
        for key in year if name == "far" else ():
            del os.environ[key]
    return azimut.render_folders([folder / name for name in texts])


def looks(data: dict[str, object]) -> tuple[dict[str, str], dict[str, str]]:
    """Return both pages in each theme, in the language with the longest words."""
    pages, gathered = {}, {}
    setting("lang").parent.mkdir(parents=True)
    setting("lang").write_text("fr")
    projects = [
        azimut.summarize(data) | {"folder": f"/projects/{name}", "last": last}
        for name, last in (("third", None), ("first", "2026-03-02"), ("second", "2026-02-03"))
    ]  # fmt: skip
    projects[0]["features"] = [  # as many as a large project has
        feature | {"status": status}
        for feature in projects[0]["features"][:1]
        for status in ["done"] * 200 + ["active"] + ["planned"] * 20
    ]
    for theme in ("neon", "graphite"):
        setting("theme").write_text(theme)
        pages[theme] = render(data | {"lang": "fr"})
        gathered[theme] = azimut.render_all(
            projects, [WORD, (LONG, "/other")], [f"{WORD}: {LONG}", (LONG, "/broken")]
        )
    setting("lang").unlink()
    return pages, gathered


def run(
    chrome: str,
    folder: Path,
    pages: tuple[dict[str, str], dict[str, str]],
    answers: list[list[str | None]],
    odd: str,
    architecture: dict[str, str],
    touch: bool,
) -> list[str]:
    """Open the pages at every width and return what is wrong."""
    html = PROBE.replace("__WIDTHS__", json.dumps(WIDTHS))
    html = html.replace("__TOUCH__", json.dumps(touch))
    for mark, value in (("__PAGES__", pages[0]), ("__GATHERED__", pages[1]), ("__ANSWERS__", answers), ("__ODD__", odd), ("__BROUGHT__", BROUGHT), ("__PLAN__", PLAN), ("__ARCHITECTURE__", architecture), ("__SEEN__", SEEN), ("__STANDS__", STANDS)):  # fmt: skip
        html = html.replace(mark, json.dumps(value).replace("<", "\\u003c"))
    found: list[list[str]] = []

    class Handler(BaseHTTPRequestHandler):
        """Give the probe to Chrome, and take back what it found."""

        def do_GET(self) -> None:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(html.encode())

        def do_POST(self) -> None:
            size = int(self.headers["Content-Length"])
            found.append(json.loads(self.rfile.read(size)))
            self.send_response(204)
            self.end_headers()

        def log_message(self, *args: object) -> None:
            pass

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        server.timeout = 1
        command = [chrome, "--headless", "--disable-gpu", "--window-size=1400,900",
                   "--remote-debugging-port=0", f"--user-data-dir={folder / 'chrome'}",
                   *([TOUCH] if touch else []),
                   f"http://127.0.0.1:{server.server_port}/"]  # fmt: skip
        with subprocess.Popen(
            command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        ) as browser:
            deadline = time.monotonic() + 120
            while not found and time.monotonic() < deadline and browser.poll() is None:
                server.handle_request()
            browser.terminate()
    assert found, "Chrome gave no answer"
    return found[0]


def main() -> int:
    """Return 1 when something overflows, is cut or is too small to press."""
    chrome = os.environ.get("CHROME") or next(filter(None, map(shutil.which, CHROMES)), None)  # fmt: skip
    if not chrome:
        print("skipped: no Chrome or Chromium found, set CHROME")
        return 0
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temporary:
        folder = Path(temporary)
        os.environ |= {"LC_ALL": "C", "XDG_CONFIG_HOME": str(folder / "config")}
        (folder / "repo").mkdir()
        choices = azimut.CHOICES.read_text(encoding="utf-8")
        azimut.CHOICES = folder / "choices.toml"  # an Azimut with more to choose
        # the choices of its own list are not pending: the box is tried with the invented ones
        for name in ("models", "relay", "discuss"):
            choices = choices.replace(f'\nid = "{name}"', f'\nid = "{name}"\noptional = true')
        azimut.CHOICES.write_text(choices + CHOICES, encoding="utf-8")
        data = example(Repo(str(folder / "repo")))
        pages = looks(data)
        answers = answered(folder / "repo", data)
        odd = odd_projects(folder / "odd")
        architecture = architectures(data)
        bad = [line for touch in (False, True) for line in run(chrome, folder, pages, answers, odd, architecture, touch)]  # fmt: skip
    print("\n".join(bad) or "ok")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
