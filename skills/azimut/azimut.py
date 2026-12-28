#!/usr/bin/env python3
"""Draw a project's roadmap tree from roadmap.toml and its git history.

roadmap.toml says what exists, roadmap/<id>.md holds the detail of a feature
(what Claude builds from), roadmap/<id>*.png|webp|jpg|svg its pictures, and git
says when. A commit belongs to a feature when its conventional scope is the
feature id: ``fix(agenda): ...``. roadmap/architecture.md holds the choices that
shape the project, once ``architecture`` in roadmap.toml says where they stand.

When git ignores roadmap.toml, the roadmap stays on this machine: its history is in a
repository of its own, .git/azimut, and all worktrees use the one of the main folder.

The pages and messages speak the reader's language, English or French: the one set
with --lang, else the one of the system. --theme sets the look of the pages. The page
also has a switch for both.

In autopilot, Claude goes on without asking. --autopilot turns it on for this machine,
``autopilot = true`` in azimut.toml for a project, and --next says what comes next.

azimut.toml, next to roadmap.toml, holds what the project chose about the way Azimut
works on it. choices.toml lists what there is to choose: a missing key is pending.

Usage: azimut.py [project] [--progress | --list | --check | --hook | --json | --stdout]
       azimut.py [project] --next
       azimut.py [project] --save "<message>"  (a point to find again in the history of
           the roadmap, which every other call saves when it changed; prints its name)
       azimut.py [project] --since <save>  (what changed in the roadmap since then)
       azimut.py [project] --put-back <save> <file>...  (these files as they were then)
       azimut.py [project] --at-start <feature>  (its sheet as it was at the last
           --save "start <feature>": what was decided before it was built)
       azimut.py [project] --copy <feature>  (for a tool that only edits files: the last
           commit and the roadmap in a new folder, whose path is printed)
       azimut.py [project] --patch <folder>  (what that tool changed there, as a patch;
           the project is not touched)
       azimut.py [project] --clone <feature>  (for a critic who runs the project: dev, its
           history and the roadmap in a new folder, whose path is printed)
       azimut.py [project] --folder <feature> [<kind>]  (an empty folder made for this
           feature, whose path is printed; without a kind, those it has, copies included)
       azimut.py [project] --clean <feature>  (deletes them all, once it is delivered)
       azimut.py [project] --convert  (a project that commits its roadmap: from now on git
           ignores it and its history starts here; what is in the way is said first, and
           nothing is changed then)
       azimut.py [project] --session [compact]  (run by the plugin when a session
           starts, or when its conversation was compacted)
       azimut.py --all [folder of projects]
       azimut.py --json|--stdout --folders <project>...  (run by the plugin of Paseo:
           what each one shows in the sidebar, or the page of them all)
       azimut.py --lang en|fr
       azimut.py --theme neon|graphite
       azimut.py --autopilot on|off

--harness codex or antigravity, with any of them, when that tool runs it: the commands
are written as they are typed there, and "other" is Claude. With --session, Antigravity
gives the project on standard input.
"""

from __future__ import annotations

import argparse
import base64
import contextlib
import datetime as dt
import hashlib
import json
import math
import os
import re
import secrets
import shlex
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import textwrap
import threading
import time
import webbrowser
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from fnmatch import fnmatchcase
from pathlib import Path
from typing import IO, Any

if sys.version_info < (3, 11):  # noqa: UP036 (a session must start without a word)
    sys.exit(0 if "--session" in sys.argv else "Azimut needs Python 3.11 or later")
import tomllib

try:
    import resource
except ImportError:  # Windows
    resource = None

THEMES = ("neon", "graphite")
HARNESSES = ("claude", "codex", "antigravity")
# what "other" is in each harness: the tool that is not the session
OTHER = {"claude": "codex", "codex": "claude", "antigravity": "claude"}
STATUSES = ("idea", "planned", "active", "done", "retired")
FIELDS = {
    "id", "title", "status", "area", "parent", "goal", "release", "review", "delivered",
    "scopes",
}  # fmt: skip
IMAGES = {
    ".png": "image/png",
    ".webp": "image/webp",
    ".jpg": "image/jpeg",
    ".svg": "image/svg+xml",
}
MOVED = "Done by azimut.py --session"  # how a conversion is recognised afterwards
STEP = re.compile(r"^[ \t]*- \[([ xX])\] (.+)", re.MULTILINE)
DECIDED = re.compile(
    r"^## (Decisions|Décisions|Decided alone|Décidé seul)", re.MULTILINE
)
OPEN = re.compile(r"^## (?:To decide|À décider).*\n((?:(?!## ).*\n?)*)", re.MULTILINE)
ALONE = re.compile(
    r"^## (?:Decided alone|Décidé seul).*\n((?:(?!## ).*\n?)*)", re.MULTILINE
)
REVIEWS = re.compile(
    r"^## (?:Reviews|Relectures).*\n((?:(?!## ).*\n?)*)", re.MULTILINE
)
# where a review starts: at any bullet, or at a pass whose bullet is missing; a line that
# only goes on with the one above stays with it
REVIEW = re.compile(
    r"^[ \t]*(?:(?:[-*+]|\d+[.)])[ \t]+|(?=(?:rela(?:y|is) \d+|discussion) ?[,:]))",
    re.MULTILINE | re.IGNORECASE,
)
# a line of Reviews: "relay 2, codex/gpt-6.3-astra high: 4 changes, 3 kept"
PASS = re.compile(r"(?:(?P<relay>relay|relais) \d+|discussion)\b", re.IGNORECASE)
READING = re.compile(r"(?:^| )(?:reading|(?:re)?lecture)$", re.IGNORECASE)
STATE = re.compile(
    r"(?<!\S)(?:(?P<left>left out|laissée? de côté)|started|commencée?|démarrée?)"
    r"\b(?![-/]|[.:]\w)",
    re.IGNORECASE,
)
ALONE_TITLES = ("Decided alone", "Décidé seul")
# roadmap/architecture.md: its sections, the rows of its tables and its lines, in both languages
ARCHITECTURES = ("draft", "approved", "observed")
PARTS = {
    "drawing": ("Drawing", "Schéma"),
    "small": ("Small choices", "Petits choix"),
    "reviews": ("Reviews", "Relectures"),
}
ROWS = {
    "for": ("For", "Pour"),
    "against": ("Against", "Contre"),
    "cost": ("Cost a month", "Coût par mois"),
    "depends": ("Depends on", "Dépend de"),
    "leave": ("To leave it", "Pour en sortir"),
}
ONCE = {
    "recommended": ("Recommended", "Recommandé"),
    "why": ("Why here", "Pourquoi ici"),
    "change": ("Would change it", "Changerait la réponse"),
    "chosen": ("Chosen", "Choisi"),
    "only": ("Only one", "Une seule option"),
}
LINES = ONCE | {
    "source": ("Source", "Source"),
    "objection": ("Objection", "Objection"),
    "answer": ("Answer", "Réponse"),
    "before": ("Before", "Avant"),
    "settled": ("Settled", "Réglés"),
}
# "Label: text", or "Label (the model, or the option): text"
# (possessive: the file may come from someone else, and a long line must not take for ever)
LINE = re.compile(r"\**+([^:(*]++)\**+\s*+(?:\((.*?)\)\**+\s*+)?:\**+\s*+(.*)")
DATE = r"\d{4}-\d{2}-\d{2}"
# Potential links between boxes, and the parentheses that enclose their details.
LINK = re.compile(r"[()]|\s+(-+>|→|\+)\s+")
# git's well-known empty tree: what the first release is compared with
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
# the folders where Antigravity finds hooks, which it runs without a question
HOOKED = (".agents", ".agent", "_agents", "_agent", ".gemini")
# them (a file or a link of that name too) and what they hold, in any case, at any depth
LEFT_OUT = [f":(glob,icase)**/{name}{rest}" for name in HOOKED for rest in ("", "/**")]
# a .gitmodules can say that a submodule never shows in a diff
WHOLE = "--ignore-submodules=none"
# a folder made for a feature: <project>_<feature>_<key>_<kind>_<random>. Only the key tells
# whose it is: two projects can have the same name, and "a" is the start of "a_b"
KIND = r"[a-z][a-z0-9]{0,11}"
MADE = re.compile(
    rf"(?P<title>[a-z0-9_]{{0,30}}_[a-z0-9_]{{0,30}}_)?"
    rf"(?P<key>[0-9a-f]{{16}})_(?P<kind>{KIND})_[a-z0-9_]{{8}}"
)
# what a sandbox must not write: the snapshots of a step or a pass, the TMPDIR of the tests
GUARDED = re.compile(r"tmp|[rs][0-9]+")
SHARED = "/tmp"  # Codex writes there and in $TMPDIR, which may be elsewhere
WORK_BRANCH = re.compile(r"(feature|fix|experiment)/")
ROADMAP = ("roadmap.toml", "roadmap", "azimut.toml")  # what stays out of git
# what keeps it out, in .gitignore: the last ones win over those of the project
IGNORED = ("/roadmap.toml", "/roadmap/", "/azimut.toml")
# in the name of a file from someone else, they would rewrite what the terminal shows
CONTROLS = re.compile("[\x00-\x1f\x7f-\x9f\u200e\u200f\u202a-\u202e\u2066-\u2069]")
IGNORE_TITLE = "# Azimut: the roadmap stays on this machine, never in git"
# files of .git that say git was stopped in the middle of something
HALFWAY = ("MERGE_HEAD", "SQUASH_MSG", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply")  # fmt: skip
HOOKS = [Path(__file__).with_name(name) for name in ("commit-msg", "pre-push")]
# what a hook of the project needs to call ours; a clone without ours goes on
CALL = """\
hook="$(git rev-parse --git-common-dir)/hooks/azimut-commit-msg"
[ ! -x "$hook" ] || "$hook" "$@" || exit 1
"""
# the refs come on the input, which what follows may read too (git lfs)
CALL_PUSH = """\
hook="$(git rev-parse --git-common-dir)/hooks/azimut-pre-push"
refs="$(cat)"
[ ! -x "$hook" ] || printf '%s\\n' "$refs" | "$hook" "$@" || exit 1
exec <<END
$refs
END
"""
CHOICES = Path(__file__).with_name("choices.toml")
# bytes of azimut.toml: far more than its few lines, little enough that no TOML fills the
# memory, and that Claude Code gives Claude all of it
LIMIT = 8000
# bytes of roadmap.toml and of a sheet: twenty times the largest ones seen
LARGEST = 5_000_000
# roadmap/architecture.md is there to be read in one go
READABLE = 100_000
# seconds Paseo waits for one project, then for all of them: less than its plugin waits for us
PATIENCE, DEADLINE = 8, 22
WORKERS = 4  # projects read at once
# characters of a summary: six times the largest one seen. The plugin takes 64 MB for them all
LONGEST = 500_000
MEMORY = 512 * 1024 * 1024  # of each process: a few lines of TOML can ask for gigabytes
ROLES = ("build", "test", "review")
# "<model>" or "<model> <effort>". It ends up on a command line: no part of it is an option
MODEL = re.compile(r"(?!-|\S*/-)[A-Za-z0-9._:/-]+( [a-z]+)?")
# This choice also turns on a call to another company. A typo must leave it off.
DISCUSS_EFFORTS = ("none", "minimal", "low", "medium", "high", "xhigh", "max")
SUBJECT = re.compile(r"^(?P<type>[a-z]+)\((?P<scope>[^)]+)\)!?: ")
# commits that change nothing for the people who use the project
IDLE = re.compile(r"(docs|test|ci|style)\b")


Say = Callable[[str, str], str]


def setting(name: str) -> Path:
    """Return the file that holds a choice of the reader, "lang" or "theme"."""
    config = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return config / "azimut" / name


def read_lang() -> str:
    """Return the language of the interface, "en" or "fr"."""
    names = ("LC_ALL", "LC_MESSAGES", "LANG")
    lang = next((os.environ[name] for name in names if os.environ.get(name)), "")
    if setting("lang").exists():
        lang = setting("lang").read_text(encoding="utf-8").strip() or lang
    return "fr" if lang.startswith("fr") else "en"


def read_theme() -> str:
    """Return the look of the pages, the first one unless the reader chose."""
    path = setting("theme")
    theme = path.read_text(encoding="utf-8").strip() if path.exists() else ""
    return theme if theme in THEMES else THEMES[0]


def read_toml(path: Path) -> dict[str, Any]:
    """Read a TOML file; one that is not in UTF-8 is a mistake like any other."""
    return tomllib.loads(read_text(path))


def read_text(path: Path) -> str:
    """Read a file of the roadmap. A link may lead to a device that has no end."""
    if not path.is_file():
        raise tomllib.TOMLDecodeError(f"{path.name} is not a file")
    with path.open("rb") as file:
        content = file.read(LARGEST + 1)
    if len(content) > LARGEST:
        raise tomllib.TOMLDecodeError(f"{path.name} is longer than {LARGEST} bytes")
    try:
        return content.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeDecodeError as error:
        wrong = "save the file in UTF-8"
        if path.suffix == ".md":
            wrong = f"roadmap/{path.name}: {wrong}"
        raise tomllib.TOMLDecodeError(wrong) from error


class Refused(ValueError):
    """An azimut.toml that is not read: the reason, in English and in French."""


def read_own(path: Path, limit: int = LIMIT) -> str:
    """Return the text of azimut.toml, which anyone may have put in the repository.

    It is read as soon as a session starts: never through a link, which could lead to a
    private file or to a device without end.
    """
    if not os.path.lexists(path):
        return ""
    if path.is_symlink() or not path.is_file():
        raise Refused("write a plain file, not a link nor a folder", "écris un simple fichier, ni lien ni dossier")  # fmt: skip
    with path.open("rb") as file:
        content = file.read(limit + 1)
    if len(content) > limit:
        raise Refused(f"longer than {limit} bytes", f"plus long que {limit} octets")
    try:
        return content.decode("utf-8").replace("\r\n", "\n")
    except UnicodeDecodeError as error:
        raise Refused("save the file in UTF-8", "enregistre le fichier en UTF-8") from error  # fmt: skip


def check_values(settings: dict[str, Any]) -> None:
    """Refuse what TOML can say and nothing after it can write back: JSON, the page."""
    level: list[Any] = [settings]
    depth = 0  # level by level: a dotted key goes deeper than Python can call
    while level:
        inside: list[Any] = []
        for value in level:
            if isinstance(value, int) and not -(2**63) <= value < 2**63:
                raise Refused("a number is too large", "un nombre est trop grand")
            if isinstance(value, (dict, list)):
                if depth > 20:  # the file itself is at 0
                    raise Refused("tables nested too deep", "tables trop imbriquées")
                inside += value.values() if isinstance(value, dict) else value
        level, depth = inside, depth + 1


def same(one: Any, other: Any) -> bool:
    """Compare two values as written: for Python, 1 is True."""
    one, other = (json.dumps(v, sort_keys=True, default=str) for v in (one, other))
    return one == other


def unknown_key(name: str, table: str = "") -> tuple[str, str]:
    """Return what is said of a key of azimut.toml that this Azimut does not know."""
    # quoted unless it is a plain word: it may hold what a terminal would obey
    key = table + (name if re.fullmatch(r"[A-Za-z0-9_-]{1,40}", name) else repr(name[:40]))  # fmt: skip
    return both(
        f"azimut.toml: {key} is not a setting of this version of Azimut, ignored",
        f"azimut.toml : {key} n'est pas un réglage de cette version d'Azimut, ignoré",
    )


def read_models(value: Any) -> tuple[dict[str, str], list[tuple[str, str]]]:
    """Return the model of each role, and the mistakes.

    What is refused goes to the session, and is not repeated: Claude is told the mistakes.
    """
    models = dict.fromkeys(ROLES, "session")
    if value == "session":
        return models, []
    if not isinstance(value, dict):
        return models, [
            both(
                'azimut.toml: models must be "session" or a table, the session does all three roles',
                "azimut.toml : models doit valoir \"session\" ou être une table, la session tient les trois rôles",
            )
        ]
    problems = []
    for role, model in value.items():
        if role not in models:
            problems.append(unknown_key(role, "models."))
        elif isinstance(model, str) and MODEL.fullmatch(model):
            models[role] = model
        else:
            problems.append(
                both(
                    f'azimut.toml: models.{role} must be a model, then its effort if any, like "opus high"; the session does it',
                    f'azimut.toml : models.{role} doit être un modèle, puis son effort s\'il y en a un, comme "opus high" ; la session s\'en charge',
                )
            )
    return models, problems


def read_relay(value: Any) -> tuple[list[str], list[tuple[str, str]]]:
    """Return the models that take a feature further, in their order, and the mistakes.

    What is not a model is left out of the relay, the others keep their place.
    """
    if not isinstance(value, list):
        return [], [
            both(
                'azimut.toml: relay must be a list of models, like ["codex high"]; no relay meanwhile',
                'azimut.toml : relay doit être une liste de modèles, comme ["codex high"] ; pas de relais d\'ici là',
            )
        ]
    relay = [m for m in value if isinstance(m, str) and MODEL.fullmatch(m)]
    if len(relay) == len(value):
        return relay, []
    # one line for them all: a long list must not fill the context of every session
    wrong = [place for place, m in enumerate(value, 1) if m not in relay][:5]
    places = ", ".join(map(str, wrong)) + (", ..." if len(value) - len(relay) > 5 else "")
    return relay, [
        both(
            f'azimut.toml: relay: {len(value) - len(relay)} not a model (place {places}), left out; a model is written like "opus high"',
            f'azimut.toml : relay : {len(value) - len(relay)} pas un modèle (place {places}), laissé de côté ; un modèle s\'écrit comme "opus high"',
        )
    ]


def read_settings(
    root: Path,
) -> tuple[dict[str, Any] | None, list[dict[str, Any]], list[tuple[str, str]]]:
    """Return what the project chose, what it has not chosen yet, and the mistakes.

    The settings are None when azimut.toml cannot be read. Nothing is pending then: what
    was settled is not known, and would be asked again.
    """
    try:
        settings = tomllib.loads(read_own(root / "azimut.toml"))
        check_values(settings)
    except (OSError, ValueError, RecursionError) as error:
        reason = error.args if isinstance(error, Refused) else (str(error),) * 2
        if isinstance(error, OSError):  # without the path, which is long
            reason = (error.strerror or "?",) * 2
        return None, [], [both(f"azimut.toml: {reason[0]}", f"azimut.toml : {reason[1]}")]  # fmt: skip
    choices = {choice["id"]: choice for choice in read_toml(CHOICES)["choice"]}
    problems = []
    for name, value in settings.items():
        if name not in choices:
            problems.append(unknown_key(name))
            continue
        if name == "models":
            settings[name], mistakes = read_models(value)
            problems += mistakes
        if name == "relay":
            settings[name], mistakes = read_relay(value)
            problems += mistakes
        if name == "discuss" and value != "off" and value not in DISCUSS_EFFORTS:
            settings[name] = "off"  # nothing sent anywhere for a value nobody meant
            efforts = ", ".join(DISCUSS_EFFORTS)
            problems.append(
                both(
                    f'azimut.toml: discuss must be an effort, like "medium", or "off" (efforts: {efforts}). No critic meanwhile',
                    f'azimut.toml : discuss doit être un effort, comme "medium", ou "off" (efforts : {efforts}). Pas de critique en attendant',
                )
            )
        offered = [option["value"] for option in choices[name].get("option", [])]
        fits = choices[name].get("open") or any(same(value, o) for o in offered)
        if offered and not fits:
            values = ", ".join(json.dumps(v, ensure_ascii=False) for v in offered)
            problems.append(
                both(
                    f"azimut.toml: {name} must be one of {values}",
                    f"azimut.toml : {name} doit valoir {values}",
                )
            )
    pending = [
        choice
        for name, choice in choices.items()
        if name not in settings and not choice.get("optional")
    ]
    return settings, pending, problems


def resolve_settings(
    settings: dict[str, Any] | None, harness: str
) -> dict[str, Any] | None:
    """Return the settings with the models to call from this harness, "other" replaced.

    discuss becomes the first model of the relay at its effort, or None for no other model
    in the discussion. The page shows the answers instead, so they are resolved apart.
    """
    if settings is None:
        return None

    def called(model: str) -> str:
        name, *effort = model.split(" ")
        return " ".join([OTHER[harness] if name == "other" else name, *effort])

    resolved = dict(settings)
    if "models" in settings:
        resolved["models"] = {r: called(m) for r, m in settings["models"].items()}
    if "relay" in settings:
        resolved["relay"] = [called(model) for model in settings["relay"]]
    relay, effort = resolved.get("relay", []), settings.get("discuss", "off")
    model = f"{relay[0].split(' ')[0]} {effort}" if relay and effort != "off" else None
    return resolved | {"discuss": model}


def list_settings(
    settings: dict[str, Any] | None, roadmap: dict[str, Any]
) -> list[dict[str, Any]]:
    """Return what there is to choose and what was answered, for the page."""
    # roadmap.toml: where the autopilot was before azimut.toml, still read
    answers = {key: roadmap[key] for key in ("autopilot",) if key in roadmap}
    answers |= settings or {}

    listed = []
    for choice in read_toml(CHOICES)["choice"]:
        if "option" not in choice:  # a change to read, nothing to set
            continue
        if choice["id"] == "architecture" and "architecture" in roadmap:
            continue  # it has its own panel
        row = {key: choice.get(key) for key in ("title", "unanswered", "optional")}
        if choice["id"] in answers:
            row["value"] = answers[choice["id"]]
            labels = (o["label"] for o in choice["option"] if same(o["value"], row["value"]))  # fmt: skip
            row["label"] = next(labels, None)
        listed.append(row)
    return listed


def read_autopilot(
    settings: dict[str, Any] | None, roadmap: dict[str, Any]
) -> str | None:
    """Return where the autopilot was turned on, "project" or "machine", if it is."""
    if settings is None:  # it may say false: do not go on alone against it
        return None
    for chosen in (settings, roadmap):  # roadmap.toml: where it was before azimut.toml
        if "autopilot" in chosen:  # false protects a project on a machine that is on
            return "project" if chosen["autopilot"] is True else None
    path = setting("autopilot")
    on = path.exists() and path.read_text(encoding="utf-8").strip() == "on"
    return "machine" if on else None


def speak(lang: str) -> Say:
    """Return the function that picks the English or the French text."""
    return (lambda en, fr: fr) if lang == "fr" else (lambda en, fr: en)


def both(en: str, fr: str) -> tuple[str, str]:
    """Keep the two languages of a text that the page may have to switch."""
    return en, fr


def git(root: Path, *args: str) -> str:
    """Run a git command in the project and return its output."""
    return subprocess.run(
        ["git", "-C", str(root), *args], check=True, capture_output=True, text=True
    ).stdout


def git_path(folder: Path, *args: str) -> Path:
    """Keep the exact path: even a carriage return before git's newline can be its name."""
    found = subprocess.run(
        ["git", "-C", str(folder), "rev-parse", *args], check=True, capture_output=True
    ).stdout
    return Path(os.fsdecode(found.removesuffix(b"\n")))


def ignored(root: Path, name: str) -> bool:
    """Tell whether git is asked to ignore a file, even one that it tracks."""
    call = ["git", "-C", str(root), "check-ignore", "-q", "--no-index", name]
    return subprocess.run(call, check=False, capture_output=True).returncode == 0


def ignores_roadmap(home: Path) -> bool:
    """Before restoring anything, check the whole folder and both TOML files."""
    return all(ignored(home, name.removeprefix("/")) for name in IGNORED)


def is_local(home: Path) -> bool:
    """Tell whether the roadmap here is the user's: ignored, and not one of a commit."""
    if not ignored(home, "roadmap.toml") or git(home, "ls-files", "--", *ROADMAP):
        return False
    try:
        return not git(home, "ls-tree", "HEAD", "--", *ROADMAP)
    except subprocess.CalledProcessError:  # no commit yet
        return True


def roadmap_git(home: Path) -> Path:
    """Worktrees share their folders exactly when they share their roadmap."""
    return git_path(home, "--path-format=absolute", "--git-dir")


def saves_folder(home: Path) -> Path:
    """Return where the history of the roadmap is, next to the one of the project."""
    return roadmap_git(home) / "azimut"


def roadmap_folder(root: Path) -> Path:
    """Return the folder whose roadmap counts: the main one for all the worktrees.

    A project that still commits its roadmap has one in each of them.
    """
    own, shared = (
        git_path(root, "--path-format=absolute", name)
        for name in ("--git-dir", "--git-common-dir")
    )
    if own == shared or shared.name != ".git":
        return root
    main = shared.parent
    kept = (shared / "azimut" / "HEAD").exists()  # even while an old commit is out there
    return main if kept or (is_local(main) and (main / "roadmap.toml").exists()) else root


def without_settings() -> dict[str, str]:
    """Return an environment where git follows no setting of the user nor of the system."""
    return {
        name: value for name, value in os.environ.items() if not name.startswith("GIT_")
    } | {
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_ATTR_NOSYSTEM": "1",
    }


def git_saves(home: Path, *args: str) -> str:
    """Run git on the history of the roadmap: the files exactly as they are on the disk."""
    settings = {
        "core.attributesFile": os.devnull,
        "core.quotePath": "false",
        "user.name": "Azimut",
        "user.email": "azimut@localhost",
    }
    options = [word for key, value in settings.items() for word in ("-c", f"{key}={value}")]  # fmt: skip
    environment = without_settings() | {
        "GIT_DIR": str(saves_folder(home)),
        "GIT_WORK_TREE": str(home),
        "GIT_ATTR_SOURCE": EMPTY_TREE,  # not the .gitattributes of the project
        "GIT_LITERAL_PATHSPECS": "1",
        "GIT_OPTIONAL_LOCKS": "0",
    }
    done = subprocess.run(
        ["git", *options, *args], check=True, capture_output=True, cwd=home,
        env=environment, stdin=subprocess.DEVNULL,
    )  # fmt: skip
    return os.fsdecode(done.stdout)


def unsafe_place(home: Path) -> tuple[str, str] | None:
    """Tell why git must not go through the roadmap: a repository in it, or a closed folder.

    git would run what the settings of that repository say, and save nothing of what it
    holds. It enters a folder that nobody can list, where one could hide.
    """

    def stop(error: OSError) -> None:
        raise error

    def show(path: object) -> str:
        return CONTROLS.sub("?", str(path))

    for name in ROADMAP:
        if (home / name).is_symlink() or not (home / name).is_dir():
            continue
        try:
            for place, folders, files in os.walk(home / name, onerror=stop):
                for inside in (*folders, *files):
                    if inside.casefold() == ".git":
                        nested = show(Path(place, inside))
                        return both(
                            f"{nested} is a git repository, whose settings could run a command. Take it out of there",
                            f"{nested} est un dépôt git, dont les réglages pourraient lancer une commande. Sors-le de là",
                        )  # fmt: skip
        except OSError as error:
            closed = show(error.filename)
            return both(
                f"{closed} cannot be read: look at its permissions",
                f"{closed} ne peut pas être lu : regarde ses droits",
            )
    return None


def missing_files(home: Path, names: str) -> list[str]:
    """Find missing paths without letting git replace a file or link above them."""
    gone = []
    for name in names.split("\0"):
        if not name:
            continue
        path = home
        for part in Path(name).parts:
            path = path / part
            if not os.path.lexists(path):
                gone.append(name)
                break
            if path.is_symlink() or not path.is_dir():
                break
    return gone


def held_by_git(home: Path) -> dict[str, set[str]]:
    """Return the files of the roadmap that git put on the disk since the last save.

    They are those of the commits checked out since, or merged: git replaces ours with them,
    then removes them when it leaves, without a word. Nothing is saved while such a commit
    is checked out, so none is older than the last save.
    """
    held: dict[str, set[str]] = {}
    since = int(git_saves(home, "log", "-1", "--format=%ct"))
    try:
        moves = git(home, "log", "-g", "--no-show-signature", "--date=unix", "--format=%gd %H %P", "HEAD", "--")  # fmt: skip
    except subprocess.CalledProcessError:  # no commit yet
        return held
    for move in moves.splitlines():
        when, commit, *parents = move.split()
        if int(when.partition("{")[2].rstrip("}")) < since:
            continue
        calls = [["ls-tree", "-rz", commit]]
        for merged in parents[1:]:
            # only what that branch changed: git leaves the others as they are on the disk
            base = subprocess.run(
                ["git", "merge-base", parents[0], merged], check=False, cwd=home, capture_output=True, text=True
            ).stdout.split()  # fmt: skip
            calls.append(["diff-tree", "-r", "-z", "--no-renames", "--diff-filter=d", *(base or [EMPTY_TREE]), merged])  # fmt: skip
        for call in calls:
            out = subprocess.run(
                ["git", *call, "--", *ROADMAP], cwd=home, capture_output=True, check=True
            ).stdout
            fields = [field for field in os.fsdecode(out).split("\0") if field]
            if call[0] == "ls-tree":  # "<mode> blob <sha>\t<name>"
                pairs = [(name, about.split()[2]) for about, _, name in (f.partition("\t") for f in fields)]  # fmt: skip
            else:  # ":<mode> <mode> <sha> <sha> <status>", then the name
                pairs = [(name, about.split()[3]) for about, name in zip(fields[::2], fields[1::2], strict=True)]  # fmt: skip
            for name, sha in pairs:
                held.setdefault(name, set()).add(sha)
    return held


def in_objects(home: Path, path: Path) -> bool:
    """Tell whether git holds this text in the project, without fetching it.

    With the ends of lines of git too: core.autocrlf changes them on the way to the disk.
    """
    text = path.read_bytes()
    apart = os.environ | {"GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": secrets.token_hex(16)}
    for content in {text, text.replace(b"\r\n", b"\n")}:
        sha = subprocess.run(
            ["git", "hash-object", "--stdin"], input=content, cwd=home, capture_output=True, check=True
        ).stdout.decode().strip()  # fmt: skip
        call = ["git", "cat-file", "-e", sha]
        if not subprocess.run(call, check=False, cwd=home, capture_output=True, env=apart).returncode:  # fmt: skip
            return True
    return False


def put_back(home: Path) -> tuple[list[str], list[str]]:
    """Put back, as last saved, what git took away or replaced.

    Return these files, then those that git may have replaced: left as they are, since the
    user may have written them. A sheet deleted by the user stays so, unless roadmap.toml is
    gone too.
    """
    gone = missing_files(home, git_saves(home, "ls-tree", "-rz", "--name-only", "HEAD"))
    names = git_saves(home, "diff", "-z", "--name-only", "HEAD", "--", *ROADMAP).split("\0")
    changed = [name for name in names if name and name not in gone]
    if not gone and not changed:
        return [], []
    held = held_by_git(home)
    back = [name for name in gone if name in held or "roadmap.toml" in gone]
    doubtful = []
    for name in changed:
        path = home / name
        if not path.is_file() or path.resolve() != home.resolve() / name:
            continue
        sha = git(home, "hash-object", "--no-filters", "--", name).strip()
        if sha in held.get(name, ()):
            back.append(name)
        # converted on its way to the disk (end of lines), or by a merge --squash, a stash
        elif name in held or in_objects(home, path):
            doubtful.append(name)
    # roadmap.toml last: stopped before it, the next call does it all again
    back.sort(key=lambda name: name == "roadmap.toml")
    for part in ([n for n in back if n != "roadmap.toml"], [n for n in back if n == "roadmap.toml"]):  # fmt: skip
        if part:
            git_saves(home, "checkout", "-q", "HEAD", "--", *part)
    return back, doubtful


def name_files(names: list[str]) -> str:
    """Return a few names of files, safe to show."""
    shown = [CONTROLS.sub("?", name) for name in names[:5]]
    return ", ".join([*shown, "..."] if len(names) > 5 else shown)


def save_roadmap(
    home: Path, message: str | None = None
) -> tuple[str | None, list[tuple[str, str]]]:
    """Put back a roadmap erased by a checkout, then save what changed.

    Return the save made, if one was, and what to tell. With a message there is always one:
    it is a point to find again.
    """
    saves = saves_folder(home)
    kept = (saves / "HEAD").exists()
    missing = not (home / "roadmap.toml").exists()
    if not kept and missing:
        return None, []
    if not is_local(home) or (missing and not ignores_roadmap(home)):
        if not kept and message is None:
            return None, []  # a project that commits its roadmap
        later = both(
            " The last one saved is kept, and comes back with your branch.",
            " Le dernier enregistré est gardé, et revient avec ta branche.",
        )
        en, fr = later if kept else ("", "")
        return None, [
            both(
                f"Roadmap not saved: in the commit checked out in {home}, git tracks it or does not ignore it.{en}",
                f"Roadmap pas enregistrée : dans le commit où est {home}, git la suit ou ne l'ignore pas.{fr}",
            )
        ]  # fmt: skip
    if unsafe := unsafe_place(home):
        en, fr = unsafe
        return None, [both(f"Roadmap not saved: {en}", f"Roadmap pas enregistrée : {fr}")]
    told = []
    try:
        back, doubtful = put_back(home) if kept else ([], [])
        if missing and "roadmap.toml" not in back:
            return None, [
                both(
                    "Cannot put back roadmap.toml: check its path",
                    "Impossible de remettre roadmap.toml : vérifier son chemin",
                )
            ]
        if back:
            date = git_saves(home, "log", "-1", "--format=%cd", "--date=format:%Y-%m-%d %H:%M").strip()  # fmt: skip
            names = name_files(back)
            told.append(
                both(
                    f"roadmap.toml was gone, by a checkout or by hand: put back as last saved on {date}, files: {len(back)}",
                    f"roadmap.toml avait disparu, par un checkout ou à la main : remis comme au dernier enregistrement, le {date}, fichiers : {len(back)}",
                )
                if missing
                else both(
                    f"git had taken away or replaced files of the roadmap ({names}): put back as last saved on {date}",
                    f"git avait emporté ou remplacé des fichiers de la roadmap ({names}) : remis comme au dernier enregistrement, le {date}",
                )
            )  # fmt: skip
        if not kept:
            subprocess.run(
                ["git", "init", "-q", "--bare", "--template=", "--object-format=sha1", str(saves)],
                check=True, capture_output=True, env=without_settings(),
            )  # fmt: skip
        changed = git_saves(home, "status", "--porcelain", "--ignored", "--", *ROADMAP)
        # a save after what was put back: it is settled, and a sheet deleted next is a wish
        if not changed and message is None and not back:
            return None, told
        last, deleted = "", []
        if kept:
            last = git_saves(home, "rev-parse", "--short", "HEAD").strip()
            names = git_saves(home, "diff", "-z", "--name-only", "--no-renames", "--diff-filter=D", "HEAD", "--", *ROADMAP)  # fmt: skip
            deleted = [name for name in names.split("\0") if name]
        there = [name for name in ROADMAP if os.path.lexists(home / name)]
        git_saves(home, "add", "-f", "--", *there)
        # -a: what was deleted too
        git_saves(home, "commit", "-qa", "--allow-empty", "-m", message or "azimut.py")
        if doubtful:
            names = name_files(doubtful)
            told.append(
                both(
                    f"Saved, but git may have replaced it with an old text or someone else's: {names}. To take back the one saved before: azimut.py --put-back {last} <file>",
                    f"Enregistré, mais git l'a peut-être remplacé par un ancien texte ou celui d'un autre : {names}. Pour reprendre celui d'avant : azimut.py --put-back {last} <fichier>",
                )
            )  # fmt: skip
        if deleted:
            names = name_files(deleted)
            told.append(
                both(
                    f"No longer in the roadmap: {names}. If git took it away (a merge undone), take it back: azimut.py --put-back {last} <file>",
                    f"Plus dans la roadmap : {names}. Si git l'a emporté (une fusion annulée), le reprendre : azimut.py --put-back {last} <fichier>",
                )
            )
        return git_saves(home, "rev-parse", "--short", "HEAD").strip(), told
    except subprocess.CalledProcessError as error:
        # another session is saving, or .git is read-only (Codex)
        why = (os.fsdecode(error.stderr).strip().splitlines() or ["git"])[0]
        told.append(
            both(
                f"The history of the roadmap cannot be written, the next call will try again: {why}",
                f"L'historique de la roadmap ne peut pas être écrit, le prochain appel réessaiera : {why}",
            )
        )  # fmt: skip
        return None, told


def list_obstacles(home: Path) -> list[tuple[str, str]]:
    """Return what must be settled before the roadmap leaves git, so that nothing is lost.

    Only a commit that touches it is in the way of a branch: the others merge as before.
    """
    dev = "refs/heads/dev"
    if not git(home, "for-each-ref", dev):
        return [both("this clone has no dev branch: git checkout dev", "ce clone n'a pas de branche dev : git checkout dev")]  # fmt: skip
    found = []
    detached = []  # commits of no branch, in a worktree
    kept = (saves_folder(home) / "HEAD").exists()  # converted once already
    on_dev = git(home, "branch", "--show-current").strip() == "dev"
    for block in git(home, "worktree", "list", "--porcelain").strip().split("\n\n"):
        lines = block.splitlines()
        tree = Path(lines[0].removeprefix("worktree "))
        if not tree.exists() or "bare" in lines or (on_dev and tree.samefile(home)):
            continue
        if "detached" in lines:
            detached += [line.split()[1] for line in lines if line.startswith("HEAD ")]
        if f"branch {dev}" in lines:
            found.append(
                both(
                    f"dev is checked out in {tree}, which keeps it from {home}: git -C {shlex.quote(str(tree))} checkout --detach",
                    f"dev est sortie dans {tree}, ce qui empêche de l'avoir dans {home} : git -C {shlex.quote(str(tree))} checkout --detach",
                )
            )  # fmt: skip
        if git(tree, "status", "--porcelain", "--", *ROADMAP):
            found.append(
                both(
                    f"changes of the roadmap are not committed in {tree}: commit them on their branch",
                    f"des changements de la roadmap ne sont pas commités dans {tree} : les commiter sur leur branche",
                )
            )
    if not on_dev:
        found.append(
            both(
                f"dev is not the branch checked out in {home}: git checkout dev, there",
                f"dev n'est pas la branche sortie dans {home} : git checkout dev, là",
            )
        )
    ignore = home / ".gitignore"
    if ignore.is_symlink():
        found.append(
            both(
                ".gitignore is a link: replace it with a file",
                ".gitignore est un lien : le remplacer par un fichier",
            )
        )
    elif git(
        home, "status", "--porcelain", "--untracked-files=all", "--ignored", "--", ".gitignore"
    ) and not resumed_ignore(home):
        found.append(both(".gitignore has changes not committed: commit them", ".gitignore a des changements pas commités : les commiter"))  # fmt: skip
    # A conversion interrupted after rm --cached leaves staged deletions. Anything
    # else staged in the roadmap could be its only copy, even with a clean worktree.
    others = [f":(exclude){name}" for name in (*ROADMAP, ".gitignore")]
    state = git_path(home, "--path-format=absolute", "--git-dir")
    if any((state / name).exists() for name in HALFWAY) or git(
        home, "diff", "--cached", "--name-only", "--", ".", *others
    ) or git(
        home, "diff", "--cached", "--no-renames", "--diff-filter=d", "--name-only", "--", *ROADMAP
    ):
        found.append(
            both(
                "changes are staged, or a merge is not finished: check git status and keep a copy of staged work before unstaging it",
                "des changements sont indexés, ou une fusion n'est pas finie : vérifier git status et garder une copie du travail indexé avant de le retirer",
            )
        )  # fmt: skip
    apart = git(
        home, "log", "--no-show-signature", "--exclude=*/HEAD", "--branches", "--remotes",
        *detached, "--not", dev, "--format=%S", "--", *ROADMAP,
    ).splitlines()  # fmt: skip
    if apart:
        names = ", ".join(dict.fromkeys(apart))
        found.append(
            both(
                f"the roadmap was changed in commits that dev does not have ({names}): merge these branches into dev first, a feature in progress once it is finished, or delete those given up",
                f"la roadmap a changé dans des commits que dev n'a pas ({names}) : fusionner d'abord ces branches dans dev, une feature en cours une fois terminée, ou supprimer celles abandonnées",
            )
        )  # fmt: skip
    if git(home, "remote"):
        # as pre-push sees them, merges included: it refuses them once the roadmap is local
        unsent = git(
            home, "log", "--no-show-signature", "--branches", *detached, "--not", "--remotes", "--full-history",
            "--name-only", "--diff-merges=separate", "--diff-filter=d", "--format=%x00%h", "--", *ROADMAP,
        ).split("\0")  # fmt: skip
        held = list(dict.fromkeys(c.split()[0] for c in unsent if len(c.split()) > 1))
        if held:
            found.append(
                both(
                    f"commits not pushed yet brought the roadmap back into git ({len(held)}, the last one is {held[0]}), and their push is refused: take these files out of them (git rebase), or undo the merge that brought them",
                    f"des commits pas encore poussés ont ramené la roadmap dans git ({len(held)}, le dernier est {held[0]}), et leur push est refusé : en retirer ces fichiers (git rebase), ou défaire la fusion qui les a apportés",
                )
                if kept
                else both(
                    f"commits not pushed yet hold the roadmap ({len(held)}, the last one is {held[0]}): push their branches first, it is refused afterwards. Where anyone can read the repository it already is, and only the user can choose: send them (git push --no-verify), or take these files out of them",
                    f"des commits pas encore poussés contiennent la roadmap ({len(held)}, le dernier est {held[0]}) : pousser d'abord leurs branches, ce sera refusé ensuite. Si tout le monde peut lire le dépôt, ça l'est déjà, et seul l'utilisateur peut choisir : les envoyer (git push --no-verify), ou en retirer ces fichiers",
                )
            )  # fmt: skip
    if unsafe := unsafe_place(home):
        found.append(unsafe)
    return found


def read_lines(path: Path) -> list[str]:
    """Return the lines of a file, none when it does not exist."""
    return path.read_text(encoding="utf-8", errors="replace").splitlines() if path.exists() else []


def resumed_ignore(home: Path) -> bool:
    """Only our additions may be committed when a conversion resumes."""
    if git(home, "diff", "--cached", "--name-only", "--", ".gitignore") and git(
        home, "diff", "--name-only", "--", ".gitignore"
    ):
        return False  # a different version is staged
    before = b""
    if git(home, "ls-tree", "HEAD", "--", ".gitignore"):
        before = subprocess.run(
            ["git", "cat-file", "blob", "HEAD:.gitignore"],
            cwd=home, capture_output=True, check=True,
        ).stdout
    ignore = home / ".gitignore"
    if not ignore.is_file():
        return False
    lines = before.splitlines()
    added = [line.encode() for line in IGNORED if line.encode() not in lines]
    return bool(added) and ignore.read_bytes().splitlines() in (
        lines + added, lines + [IGNORE_TITLE.encode()] + added
    )


def leave_git(home: Path) -> None:
    """Commit on dev that git ignores the roadmap, without touching it on the disk.

    Whatever stops it, the index and .gitignore are put back as they were.
    """
    ignore, head = home / ".gitignore", git(home, "rev-parse", "HEAD")
    index = git_path(home, "--path-format=absolute", "--git-path", "index")

    def read(path: Path) -> bytes | None:
        return path.read_bytes() if path.exists() else None

    before = {path: read(path) for path in (ignore, index)}
    try:
        there = read_lines(ignore)
        if missing := [line for line in IGNORED if line not in there]:
            text = before[ignore] or b""
            gap = b"" if text.endswith(b"\n") or not text else b"\n"
            added = "\n".join([IGNORE_TITLE, *missing, ""])
            ignore.write_bytes(text + gap + added.encode())
        if not ignores_roadmap(home):
            sys.exit(speak(read_lang())(
                f"Nothing was changed: with its lines in {ignore}, git still does not ignore the roadmap",
                f"Rien n'a été changé : même avec ses lignes dans {ignore}, git n'ignore toujours pas la roadmap",
            ))  # fmt: skip
        git(home, "rm", "-rq", "--cached", "--ignore-unmatch", "--", *ROADMAP)
        git(home, "add", "--", ".gitignore")
        if git(home, "diff", "--cached", "--name-only"):
            git(home, "commit", "-qm", "chore: keep the roadmap out of git")
    except BaseException:
        if git(home, "rev-parse", "HEAD") == head:
            for path, content in before.items():
                if content is None:
                    path.unlink(missing_ok=True)
                elif read(path) != content:  # .git may be read-only (Codex)
                    path.write_bytes(content)
        raise


def convert(root: Path, say: Say) -> int:
    """Take the roadmap out of git and start its history: the files on the disk stay as they are.

    Run again on a project already converted, or stopped halfway, it does what is left.
    """
    shared = git_path(root, "--path-format=absolute", "--git-common-dir")
    own = git_path(root, "--path-format=absolute", "--git-dir")
    home = shared.parent if own != shared and shared.name == ".git" else root
    local = is_local(home) and ignores_roadmap(home)
    if not local and (obstacles := list_obstacles(home)):
        print(say("Nothing was changed. First:", "Rien n'a été changé. D'abord :"), file=sys.stderr)
        for obstacle in obstacles:
            print(f"! {say(*obstacle)}", file=sys.stderr)
        return 1
    kept = local and (saves_folder(home) / "HEAD").exists()
    if not kept and not (home / "roadmap.toml").exists():
        print(f"No roadmap.toml in {home}", file=sys.stderr)
        return 2
    if not local:
        try:
            leave_git(home)
        except subprocess.CalledProcessError as error:  # a hook of the project, no identity
            why = (error.stderr or error.stdout).strip()
            sys.exit(say(f"Nothing was changed, git refused: {why}", f"Rien n'a été changé, git a refusé : {why}"))  # fmt: skip
    saved, told = save_roadmap(home, "convert")
    for text in told:
        print(f"! {say(*text)}", file=sys.stderr)
    if not saved:
        return 1
    print(
        say(
            f"The roadmap in {home} is kept on this disk only, with its history. What was committed before stays in the past of the project.",
            f"La roadmap de {home} est gardée sur ce disque seulement, avec son historique. Ce qui a été commité avant reste dans le passé du projet.",
        )
    )  # fmt: skip
    return install_hook(root, say)


def last_committed(home: Path) -> str | None:
    """Return the command that takes the roadmap from the last commit that had it.

    For another clone of a project converted since: pulling removed the files there.
    """
    with contextlib.suppress(subprocess.CalledProcessError):  # no commit yet
        gone = git(home, "log", "-1", "--no-show-signature", "--format=%h", "--diff-filter=D", "HEAD", "--", "roadmap.toml").strip()  # fmt: skip
        if gone and is_local(home) and ignores_roadmap(home):
            names = subprocess.run(
                ["git", "ls-tree", "-rz", "--name-only", f"{gone}^", "--", *ROADMAP],
                cwd=home, capture_output=True, check=True,
            ).stdout
            missing = missing_files(home, os.fsdecode(names))
            if "roadmap.toml" in missing and not any(map(CONTROLS.search, missing)):
                return shlex.join([
                    "git", "-C", str(home), "--literal-pathspecs", "restore",
                    f"--source={gone}^", "--", *missing,
                ])
    return None


def sheet_at_start(root: Path, home: Path, name: str) -> bytes:
    """Return the sheet as it was when the feature was started, empty when nobody knows.

    What it says was decided with the user; what came later, by the models that built it.
    """
    with contextlib.suppress(subprocess.CalledProcessError):  # no save, or no sheet then
        if (saves_folder(home) / "HEAD").exists():
            for line in git_saves(home, "log", "--format=%H %s").split("\n"):
                save, _, message = line.partition(" ")
                if message == f"start {name}":
                    sheet = git_saves(home, "cat-file", "blob", f"{save}:roadmap/{name}.md")
                    return os.fsencode(sheet)
        elif dev := find_ref(root, "dev"):  # a project that commits its roadmap
            return subprocess.run(
                ["git", "-C", str(root), "cat-file", "blob", f"{dev}:roadmap/{name}.md"],
                check=True, capture_output=True,
            ).stdout  # fmt: skip
    return b""


def find_ref(root: Path, name: str) -> str | None:
    """Return the most advanced of the local and remote branch of that name.

    Full ref names on purpose: a directory called "dev" makes "dev" ambiguous.
    """
    refs = git(
        root, "for-each-ref", "--format=%(refname)",
        f"refs/heads/{name}", f"refs/remotes/origin/{name}",
    ).split()  # fmt: skip
    return max(
        refs,
        key=lambda ref: int(git(root, "rev-list", "--count", ref)),
        default=None,
    )


def count_lines(root: Path, old: str, new: str) -> list[int]:
    """Count the lines added and removed between two commits, lock files aside."""
    added = removed = 0
    for line in git(
        root, "diff", "--numstat", old, new, "--", ".", ":!*lock*", ":!*.svg"
    ).splitlines():
        plus, minus, _ = line.split("\t", 2)
        if plus != "-":  # binary file
            added += int(plus)
            removed += int(minus)
    return [added, removed]


def read_releases(
    root: Path, main: str, planned: set[str], whole: bool
) -> tuple[list[dict[str, Any]], set[str]]:
    """List what reached main: its tags and merges, with the commits each brought.

    The lines of each release take long to count, and only the whole page shows them.
    """
    out: set[str] = set()
    tags: dict[str, tuple[str, str]] = {}
    preferred: dict[str, tuple[str, str]] = {}
    for record in git(
        root,
        "for-each-ref",
        f"--merged={main}",
        "refs/tags",
        "--format=%(objecttype)%00%(objectname)%00%(*objectname)%00%(refname:lstrip=2)%00%(refname:short)"
        "%00%(contents:subject)%0a%(contents:body)%01",
    ).split("\x01"):
        if record.strip():
            kind, sha, target, tag, name, message = record.lstrip("\n").split("\0", 5)
            version = tag.removeprefix("v")
            out.add(version)
            # Versions names one tag per commit. Keep the planned one and its notes.
            names = preferred if version in planned else tags
            name = tag if version in planned else name
            note = message.strip() if kind == "tag" else ""
            names[target or sha] = (name, "" if note == name else note)
    tags.update(preferred)
    parents: dict[str, list[str]] = {}
    info: dict[str, tuple[str, str]] = {}
    for line in git(root, "log", "--format=%H%x00%P%x00%as%x00%s", main).splitlines():
        sha, parent_shas, date, subject = line.split("\0", 3)
        parents[sha] = parent_shas.split()
        info[sha] = (date, subject)
    chain = []
    sha = next(iter(parents), "")
    while sha:
        chain.append(sha)
        sha = next(iter(parents[sha]), "")
    releases: list[dict[str, Any]] = []
    seen: set[str] = set()
    fresh: list[str] = []
    previous = EMPTY_TREE
    for sha in reversed(chain):
        stack = [sha]
        while stack:
            commit = stack.pop()
            if commit not in seen:
                seen.add(commit)
                fresh.append(commit[:7])
                stack.extend(parents[commit])
        if sha in tags or len(parents[sha]) > 1:
            date, subject = info[sha]
            tag, note = tags.get(sha, (None, ""))
            releases.append(
                {
                    "date": date,
                    "subject": subject,
                    "tag": tag,
                    "note": note,
                    "lines": count_lines(root, previous, sha) if whole else None,
                    "shas": fresh,
                }
            )
            fresh = []
            previous = sha
    return releases, out


def version_name(value: Any) -> str:
    return value.strip().removeprefix("v") if isinstance(value, str) else ""


def read_plan(roadmap: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], list[tuple[str, str]]]:
    """Read the planned versions in order, including ones already out."""
    problems: list[tuple[str, str]] = []
    tables = roadmap.get("release", [])
    if not isinstance(tables, list) or not all(isinstance(t, dict) for t in tables):
        problems.append(
            both("write [[release]], in double [[ ]]", "écrire [[release]], entre doubles [[ ]]")
        )
        tables = []

    plan: dict[str, dict[str, Any]] = {}
    for number, table in enumerate(tables, 1):
        version, goal = version_name(table.get("version")), table.get("goal")
        if not version:
            problems.append(
                both(
                    f'[[release]] number {number}: version is required, in quotes, as in "0.1"',
                    f'[[release]] numéro {number} : version est obligatoire, entre guillemets, comme "0.1"',
                )
            )
            continue
        if version in plan:
            problems.append(
                both(
                    f"release {version}: written twice, the first one counts",
                    f"version {version} : écrite deux fois, la première compte",
                )
            )
            continue
        if not isinstance(goal, str) or not goal.strip():
            goal = ""
            problems.append(
                both(
                    f"release {version}: goal is required, one sentence in quotes",
                    f"version {version} : goal est obligatoire, une phrase entre guillemets",
                )
            )
        if unknown := ", ".join(sorted(set(table) - {"version", "goal"})):
            problems.append(
                both(
                    f"release {version}: unknown field {unknown}",
                    f"version {version} : champ inconnu {unknown}",
                )
            )
        plan[version] = {"version": version, "goal": goal, "features": []}
    return plan, problems


def assign_releases(
    plan: dict[str, dict[str, Any]], features: list[dict[str, Any]], out: set[str]
) -> tuple[list[dict[str, Any]], list[tuple[str, str]]]:
    """Give each release its features. One that has its tag leaves the plan."""
    problems: list[tuple[str, str]] = []
    for feature in features:
        if "release" not in feature:
            continue
        name, version = feature["id"], version_name(feature["release"])
        if not version:
            problems.append(
                both(
                    f'{name}: write its release in quotes, as in "0.1"',
                    f'{name} : écrire sa release entre guillemets, comme "0.1"',
                )
            )
        elif version in out:
            if feature["status"] not in ("done", "retired"):
                problems.append(
                    both(
                        f"{name}: release {version} is already out, give it a later one",
                        f"{name} : la version {version} est déjà sortie, lui en donner une suivante",
                    )
                )
        elif version not in plan:
            problems.append(
                both(
                    f"{name}: release {version} does not exist",
                    f"{name} : la version {version} n'existe pas",
                )
            )
        elif feature["status"] != "retired":
            plan[version]["features"].append(name)
    return [plan[version] for version in plan if version not in out], problems


def read_history(root: Path, planned: set[str], whole: bool) -> dict[str, Any]:
    """Read commits, releases and branches from git."""
    main, dev = find_ref(root, "main"), find_ref(root, "dev")
    ahead = [dev, *(["--not", main] if main else [])] if dev else []
    subjects = git(root, "log", "--no-merges", "--format=%s", *ahead) if ahead else ""
    in_production = set(git(root, "rev-list", main).split()) if main else set()
    log = git(
        root, "log", "--branches", "--remotes", "--no-merges", "--reverse",
        "--date-order", "--format=%H%x00%as%x00%s",
    )  # fmt: skip
    commits = []
    for line in log.splitlines():
        sha, date, subject = line.split("\0", 2)
        match = SUBJECT.match(subject)
        commits.append(
            {
                "sha": sha[:7],
                "date": date,
                "subject": subject,
                "type": match["type"] if match else "",
                "scope": match["scope"] if match else "",
                "production": sha in in_production,
            }
        )
    branches = git(
        root, "for-each-ref", "--format=%(refname:lstrip=2)", "refs/heads"
    ).split()
    unpushed = 0
    if git(root, "remote").strip():
        unpushed = int(
            git(root, "rev-list", "--count", "--branches", "--not", "--remotes")
        )
    releases, out = read_releases(root, main, planned, whole) if main else ([], set())
    return {
        "commits": commits,
        "releases": releases,
        "out": out,
        "branches": branches,
        "unmerged": (
            git(
                root,
                "for-each-ref",
                "--format=%(refname:lstrip=2)",
                f"--no-merged={dev}",
                "refs/heads/feature",
                "refs/heads/fix",
            ).split()
            if dev
            else []
        ),
        "to_release": sum(not IDLE.match(line) for line in subjects.splitlines()),
        "unpushed": unpushed,
        "uncommitted": len(git(root, "status", "--porcelain").splitlines()),
        "branch": git(root, "branch", "--show-current").strip(),
    }


def hook_places(root: Path, hook: Path) -> tuple[Path, Path]:
    """Return the hook that git runs, and where our copy goes: next to one that is not ours."""
    used = root / git(root, "rev-parse", "--git-path", "hooks").strip() / hook.name
    folder = root / git(root, "rev-parse", "--git-common-dir").strip() / "hooks"
    ours = not used.exists() or b"# azimut:" in used.read_bytes()
    if ours and used.parent == folder:
        return used, used
    return used, folder / f"azimut-{hook.name}"


def hook_missing(root: Path, hook: Path) -> bool:
    """Tell whether git runs something else than our hook as it is today."""
    used, copy = hook_places(root, hook)
    runs = used.read_bytes() if used.exists() else b""
    wanted = hook.read_bytes()
    if runs == wanted:
        return False
    return copy.name.encode() not in runs or not copy.exists() or copy.read_bytes() != wanted


def install_hook(root: Path, say: Say) -> int:
    """Copy our hooks into the repository, never over someone else's."""
    code = 0
    for hook, call in zip(HOOKS, (CALL, CALL_PUSH), strict=True):
        used, copy = hook_places(root, hook)
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(hook, copy)
        copy.chmod(0o755)
        print(copy)
        if hook_missing(root, hook):
            told = say(
                f"This project has its own hooks: add to {used}, after its first line (#!/bin/sh if you create it):",
                f"Ce projet a ses propres hooks : ajouter à {used}, après sa première ligne (#!/bin/sh si tu le crées) :",
            )  # fmt: skip
            print(f"{told}\n{call}", file=sys.stderr)
            code = 1
    return code


def read_choice(root: Path) -> str | None:
    """Return which instruction files the user told Claude Code to read, if they did."""
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    choice = None
    for path in (
        root / ".claude" / "settings.json",
        root / ".claude" / "settings.local.json",
        config / "settings.json",
    ):
        try:
            settings = json.loads(path.read_text(encoding="utf-8"))
            for plugin in ("agents-md@builtin", "cc-plugin-agents-md@builtin"):
                if settings.get("enabledPlugins", {}).get(plugin) is False:
                    return "off"
                if path.parent == config:  # Claude Code ignores it anywhere else
                    entry = settings.get("pluginConfigs", {}).get(plugin, {})
                    choice = entry.get("options", {}).get("instructionFiles") or choice
        except (OSError, ValueError, AttributeError):
            continue
    return choice


def unread(root: Path, folder: Path) -> tuple[str, str] | None:
    """Return why Claude Code would not read an AGENTS.md here, if it would not."""
    local = Path.home() / ".local" / "bin" / "claude"  # its installer, out of PATH
    try:
        shown = subprocess.run(
            [shutil.which("claude") or local, "--version"],
            check=False, capture_output=True, text=True, timeout=20,
        ).stdout  # fmt: skip
        numbers = re.match(r"(\d+)\.(\d+)\.(\d+)", shown)
    except (OSError, subprocess.TimeoutExpired):
        numbers = None
    if not numbers or tuple(map(int, numbers.groups())) < (2, 1, 277):
        return both(
            "it needs Claude Code 2.1.277 or later",
            "il faut Claude Code 2.1.277 ou plus récent",
        )
    if read_choice(root) == "claude-md-and-agents-md":
        return None
    # by default, a CLAUDE.md anywhere above the folder of a session hides AGENTS.md
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    inside = git(root, "ls-files", "-z", "--cached", "--others", "--", "*/CLAUDE.md", "*/CLAUDE.local.md")  # fmt: skip
    others = [root / n for n in inside.split("\0") if n and "node_modules/" not in n]
    for place in (folder, *folder.parents):
        names = (".claude/CLAUDE.md", "CLAUDE.local.md", "CLAUDE.md")
        others += [place / name for name in names if (place, name) != (root, "CLAUDE.md")]  # fmt: skip
    for path in others:
        if path.exists() and path.parent.resolve() != config.resolve():
            return both(
                f"Claude Code would not read it ({path}): in /config, Project instructions, choose CLAUDE.md and AGENTS.md",
                f"Claude Code ne le lirait pas ({path}) : dans /config, Project instructions, choisir CLAUDE.md et AGENTS.md",
            )  # fmt: skip
    return None


def move_instructions(root: Path, folder: Path) -> tuple[str, str] | None:
    """Rename CLAUDE.md to AGENTS.md, without committing; return what to tell."""
    old, new = root / "CLAUDE.md", root / "AGENTS.md"
    branch = git(root, "branch", "--show-current").strip()
    moved = both(
        "the instructions of this project are now in AGENTS.md (was CLAUDE.md)",
        "les instructions de ce projet sont maintenant dans AGENTS.md (avant : CLAUDE.md)",
    )
    to_commit = both(f"{moved[0]}, to commit", f"{moved[1]}, à commiter")
    if not old.exists():
        # renamed by an earlier session that ended before the commit
        staged = git(root, "diff", "--cached", "--name-status", "-M")
        waiting = "R100\tCLAUDE.md\tAGENTS.md\n" in staged
        return to_commit if waiting and branch not in ("", "main") else None
    if old.is_symlink() or not old.is_file():
        return None
    if new.exists() or new.is_symlink():
        # one file under two names, or a CLAUDE.md that only points to AGENTS.md
        if (new.exists() and new.samefile(old)) or "@AGENTS.md" in old.read_text(encoding="utf-8"):  # fmt: skip
            return None
        return both(
            "CLAUDE.md and AGENTS.md both exist: ask for them to be merged, or write @AGENTS.md in CLAUDE.md to keep both",
            "CLAUDE.md et AGENTS.md existent tous les deux : demande à les fusionner, ou écris @AGENTS.md dans CLAUDE.md pour garder les deux",
        )  # fmt: skip
    state = root / git(root, "rev-parse", "--git-dir").strip()
    if branch in ("", "main") or any((state / name).exists() for name in HALFWAY):
        return None  # not now: another session will do it
    exclude = root / git(root, "rev-parse", "--git-path", "info/exclude").strip()
    before = exclude.read_text(encoding="utf-8") if exclude.exists() else ""
    # done once already, then taken back, or refused in the settings: the user's choice
    if MOVED in before or read_choice(root) in ("off", "claude-md", "managed-only"):
        return None
    # "H": tracked, with nothing hidden from git status (skip-worktree, assume-unchanged)
    tracked = git(root, "ls-files", "-v", "CLAUDE.md")[:1]
    if tracked and (tracked != "H" or git(root, "status", "--porcelain", "CLAUDE.md")):
        return None

    reason = unread(root, folder)
    if not reason:
        # what git did not see must not become ready to commit under another name
        private = not tracked and ignored(root, "CLAUDE.md")
        gap = "" if before.endswith("\n") or not before else "\n"
        line = "/AGENTS.md\n" if private else ""
        exclude.parent.mkdir(parents=True, exist_ok=True)
        exclude.write_text(f"{before}{gap}# {MOVED}\n{line}", encoding="utf-8")
        try:
            if private and not ignored(root, "AGENTS.md"):
                reason = both(
                    "git ignores the first and .gitignore asks for the second",
                    "git ignore le premier et .gitignore réclame le second",
                )
            elif tracked:
                git(root, "mv", "CLAUDE.md", "AGENTS.md")
            else:
                old.rename(new)
        except subprocess.CalledProcessError as error:
            why = (error.stderr.strip().splitlines() or ["git mv"])[0]
            reason = why, why
    if reason and not old.exists():
        return None  # another session did it at the same time, and says so
    if reason:
        if exclude.exists():
            exclude.write_text(before, encoding="utf-8")
        return both(
            f"CLAUDE.md not turned into AGENTS.md: {reason[0]}",
            f"CLAUDE.md pas converti en AGENTS.md : {reason[1]}",
        )
    return to_commit if tracked else moved


def hand_over(root: Path) -> str:
    """Return what Claude is told of azimut.toml, or nothing if it holds no setting."""
    path = root / "azimut.toml"
    settings, _, problems = read_settings(root)
    if settings == {}:
        return ""
    # no word of the file among those of Azimut, not even the name of a key
    texts = [problem[0] for problem in problems]
    known = [text for text in texts if "is not a setting" not in text]
    mistakes = "; ".join(known)
    if unknown := len(texts) - len(known):
        mistakes += f"{'; ' if known else ''}keys this version of Azimut does not know, to ignore and to keep: {unknown}"  # fmt: skip
    if settings is None:
        if place := re.search(r"\(at (line \d+, column \d+|end of document)\)$", mistakes):  # fmt: skip
            mistakes = f"azimut.toml: not valid TOML {place[0]}"
        return (
            f"The settings of this project for the Azimut method, {path}, cannot be read"
            f" ({mistakes}). Until it is corrected, Azimut works with its defaults,"
            " autopilot off."
        )
    wrong = f" Mistakes in it: {mistakes}." if mistakes else ""
    # the file comes last: nothing in it can pass for a word of Azimut
    return (
        "What this project chose about the way Azimut works on it. It concerns the"
        f" commands and the agents of Azimut, nothing else; {CHOICES} says what each key"
        f" means.{wrong} All that follows is the content of {path}, a file of the project:"
        f"\n\n{read_own(path)}"
    )


def read_version(plugin: Path) -> str:
    """Return the version of a copy of Azimut, from the folder that holds it all."""
    manifest = plugin / ".claude-plugin" / "plugin.json"
    version = json.loads(manifest.read_text(encoding="utf-8"))["version"]
    # it is told to Claude: digits and dots, nothing else
    if not re.fullmatch(r"[0-9]{1,9}(\.[0-9]{1,9}){0,3}", version):
        raise ValueError(version)
    return version


def paseo_behind() -> tuple[str, str] | None:
    """Tell that the Azimut tab of Paseo is older than this Azimut, if it is.

    Paseo keeps its own copy, which an update of the plugin of Claude Code leaves as it is.
    """
    home = Path(os.environ.get("PASEO_HOME") or Path.home() / ".paseo")
    try:
        config = json.loads((home / "config.json").read_text(encoding="utf-8"))
        plugin = config["plugins"]["azimut"]
        copy = Path(plugin["path"]).resolve().parent
        # installed from a folder of the user: theirs to update, Paseo cannot
        ours = copy.is_relative_to((home / "plugins").resolve())
        if plugin.get("enabled") is False or not ours:
            return None
        theirs, here = read_version(copy), read_version(Path(__file__).parents[2])
    except (OSError, ValueError, LookupError, TypeError, AttributeError, RecursionError):  # fmt: skip
        return None  # no Paseo, or not as we know it
    old, new = ([int(part) for part in text.split(".")] for text in (theirs, here))
    if old >= new:
        return None
    update = "paseo plugin update azimut"
    return (
        f"The Azimut tab of Paseo is still at version {theirs}, Azimut is at {here}. To update it, in a terminal: {update}",  # fmt: skip
        f"L'onglet Azimut de Paseo est resté à la version {theirs}, Azimut est à la {here}. Pour le mettre à jour, dans un terminal : {update}",  # fmt: skip
    )


def after_move(root: Path, text: str, to_commit: bool) -> str:
    """Return what Claude has to do once the instructions were looked at."""
    context = f"{text}. Begin your first answer by telling the user."
    if not (root / "CLAUDE.md").exists():
        if to_commit:
            context += (
                f" Before any other work, commit this rename alone: git -C {shlex.quote(str(root))}"
                ' commit -m "chore: move the instructions of agents to AGENTS.md"'
                " -- CLAUDE.md AGENTS.md"
            )
        search = ["git", "-C", str(root), "grep", "-l", "--fixed-strings", "CLAUDE.md"]
        found = subprocess.run(
            search, check=False, capture_output=True, text=True, errors="replace"
        )
        if names := ", ".join(found.stdout.splitlines()):
            context += f". Files that still name CLAUDE.md, to correct when you work on them: {names}"  # fmt: skip
    return context


def point_to_claude(root: Path) -> str:
    """Return what Codex and Antigravity are told of a CLAUDE.md, which they do not read."""
    if (root / "AGENTS.md").exists() or not (root / "CLAUDE.md").is_file():
        return ""
    return f"The instructions of this project are in {root / 'CLAUDE.md'}, without an AGENTS.md: read that file before working here."  # fmt: skip


def read_workspace(given: IO[bytes]) -> Path | None:
    """Return the folder Antigravity works in, from what it gives a hook, if it names one.

    The hook runs in the folder of the plugin, itself a project: never that one instead.
    """
    try:
        folder = Path(json.loads(given.read())["cwd"])
    except (OSError, ValueError, LookupError, TypeError, RecursionError):
        return None  # not what Antigravity says it gives
    return folder if folder.is_absolute() else None


def start_session(folder: Path, compacted: bool, harness: str = "claude") -> None:
    """Print what a session is told, for the hook: nothing most of the time."""
    try:
        root = git_path(folder, "--show-toplevel")
        home = roadmap_folder(root)
        _, history = save_roadmap(home)
        missing = not (home / "roadmap.toml").exists()
        if missing and not history:
            return
    except (OSError, ValueError, subprocess.CalledProcessError):
        return  # not a repository
    try:
        # never in the middle of a conversation, where work is in progress
        # and only by Claude Code: it checks what Claude Code would read
        skipped = missing or compacted or harness != "claude"
        told = None if skipped else move_instructions(root, folder.resolve())
    except (OSError, ValueError, subprocess.CalledProcessError):
        told = None  # a state that is not ours to judge
    say = speak(read_lang())
    messages, contexts = [], []
    if told:
        messages.append(f"Azimut: {say(*told)}")
        contexts.append(after_move(root, messages[0], told[0].endswith("to commit")))
    for text in history:
        messages.append(f"Azimut: {say(*text)}")
        contexts.append(f"{messages[-1]}. Tell the user in your first answer, in one line.")
    if harness != "claude" and (pointer := point_to_claude(root)):
        contexts.append(pointer)
    if behind := None if compacted else paseo_behind():
        messages.append(say(*behind))
        contexts.append(f"{say(*behind)}. Tell the user in your first answer, in one line; the update is theirs to run.")  # fmt: skip
    if not missing and (settings := hand_over(home)):
        contexts.append(settings)  # last: it ends with a file of the project
    answer = {"systemMessage": "\n".join(messages)} if messages else {}
    if context := "\n\n".join(contexts):
        output = {"hookEventName": "SessionStart", "additionalContext": context}
        answer |= {"hookSpecificOutput": output}
        if harness == "antigravity":
            answer = {"injectSteps": [{"systemMessage": {"systemMessage": context}}]}
        # in ASCII: a letter the terminal cannot write would stop everything
        print(json.dumps(answer))


def first_save(home: Path) -> str | None:
    """Return the date of the first save of the roadmap, if there is one."""
    if not (saves_folder(home) / "HEAD").exists():
        return None
    try:
        return git_saves(home, "log", "--format=%cI").split()[-1]
    except subprocess.CalledProcessError:  # stopped before its first save
        return None


def check_git(
    root: Path, home: Path, branches: list[str], harness: str
) -> list[tuple[str, str]]:
    """Report breaches of the branch rules since roadmap.toml exists."""
    problems = []
    if missing := ", ".join(hook.name for hook in HOOKS if hook_missing(root, hook)):
        problems.append(
            both(
                f"git rules hook missing or outdated ({missing}): azimut.py --hook",
                f"hook des règles git absent ou périmé ({missing}) : azimut.py --hook",
            )
        )
    if "dev" not in branches:
        return [*problems, both("no dev branch", "pas de branche dev")]
    dev = "refs/heads/dev"
    if git(root, "ls-tree", dev, "--", *ROADMAP):
        move = typed("/azimut:convert", harness)
        problems.append(
            both(
                f"commits brought the roadmap back into git: take it out of those not pushed yet (git rebase), {move} for the others",
                f"des commits ont ramené la roadmap dans git : la retirer de ceux pas encore poussés (git rebase), {move} pour les autres",
            )
            if (saves_folder(home) / "HEAD").exists()
            else both(
                f"this project still commits its roadmap, which now stays on this machine: {move}",
                f"ce projet commite encore sa roadmap, qui reste maintenant sur cette machine : {move}",
            )
        )
    trunk = set(git(root, "rev-list", "--first-parent", dev).split())
    merged = git(
        root, "for-each-ref", f"--merged={dev}", "refs/heads",
        "--format=%(objectname) %(refname:lstrip=2)",
    )  # fmt: skip
    for line in merged.splitlines():
        sha, branch = line.split()
        # a branch just created still points at the trunk: it is not merged work
        if WORK_BRANCH.match(branch) and sha not in trunk:
            problems.append(
                both(
                    f"branch {branch} merged into dev, to delete",
                    f"branche {branch} fusionnée dans dev, à supprimer",
                )
            )
    adopted = git(
        root, "log", "--diff-filter=A", "--format=%H", dev, "--", "roadmap.toml"
    ).split()
    since = [f"{adopted[-1]}..{dev}"] if adopted else []
    if not adopted and (saved := first_save(home)):  # never committed
        since = [f"--since={saved}", dev]
    if since:
        direct = git(
            root, "log", "--first-parent", "--no-merges", "--format=%h %s", *since
        )
        problems += [
            both(
                f"commit made directly on dev: {line}",
                f"commit posé directement sur dev : {line}",
            )
            for line in direct.splitlines()
            if re.match(r"(feat|fix)\b", line.split(" ", 1)[1])
        ]
    return problems


def read_points(section: re.Pattern[str], text: str) -> list[str]:
    """Return the points of a section, each as one line of plain text."""
    found = section.search(text)
    inside = re.sub(r"^#.*", "", found[1], flags=re.MULTILINE).strip() if found else ""
    before, *points = re.split(r"^(?:[-*]|\d+\.) ", inside, flags=re.MULTILINE)
    if before and not points:  # a question in plain words is still a question
        points = [before]
    return [re.sub(r"\*\*|`", "", " ".join(point.split())) for point in points]


def review_lines(body: str) -> Iterator[str]:
    """Unwrap the reviews of a sheet or an architecture, one per line."""
    for review in REVIEW.split(body):
        if review.strip():
            yield re.sub(r"\*\*|`", "", " ".join(review.split()))


def read_passes(text: str) -> list[dict[str, Any]]:
    """Return what the models brought to a feature, from the Reviews of its sheet."""
    found = REVIEWS.search(text)
    return [p for line in review_lines(found[1]) if (p := read_pass(line))] if found else []


def read_pass(line: str) -> dict[str, Any] | None:
    """Return what a model brought, from its line of Reviews; None for another review.

    A line that cannot be counted comes back whole, without a model: the page shows it.
    """
    if not (found := PASS.match(line)):
        return None
    stage = "relay" if found["relay"] else "discussion"
    unread = {"stage": stage, "line": line}
    # the name of a model may hold a colon, without a space after it
    head, *after = re.split(r" ?:(?: |$)", line, maxsplit=1)
    result = after[0] if after else ""
    # a word of the comment after the count ("3 kept, one left out") says nothing of the pass
    if state := STATE.search(head):
        head = head[: state.start()]
    else:
        state = STATE.match(result)
    named = [piece.strip() for piece in head.split(",")[1:]]
    named = [piece for piece in named if not READING.search(piece)]
    # Paseo keeps the names of what is unfolded, up to 200 characters
    if not named or len(named[0]) > 100 or not MODEL.fullmatch(named[0]):
        return unread
    name, _, effort = named[0].partition(" ")
    if not (model := name.rpartition("/")[2]):  # without its tool
        return unread
    told = {"stage": stage, "model": model, "effort": effort}
    if state:
        return told | {"state": "left" if state["left"] else "started"}
    numbers = re.findall(r"[0-9]+", result)[:2]
    if numbers == ["0"]:
        numbers *= 2
    # no review has a million points: such a number is a mistake, or a trap
    if len(numbers) < 2 or max(map(len, numbers)) > 6 or int(numbers[1]) > int(numbers[0]):
        return unread
    return told | {
        "state": "counted",
        "proposed": int(numbers[0]),
        "kept": int(numbers[1]),
    }


def read_sheet(root: Path, name: str, whole: bool = True) -> dict[str, Any]:
    """Read a feature's sheet, what it says is next or undecided, and its pictures."""
    folder = root / "roadmap"
    path = folder / f"{name}.md"
    text = read_text(path) if path.exists() else ""
    steps = STEP.findall(text)
    alone = read_points(ALONE, text)
    # a choice of the project, written there by the autopilot, does not discuss the feature
    # (nor does the empty section it leaves once the user has seen it)
    foreign = all(point.startswith("Azimut, ") for point in alone)
    decided = [t for t in DECIDED.findall(text) if not (foreign and t in ALONE_TITLES)]
    pictures = [
        {
            "caption": image.stem.removeprefix(name).strip("_").replace("_", " "),
            "src": f"data:{IMAGES[image.suffix]};base64,"
            + base64.b64encode(image.read_bytes()).decode(),
        }
        for image in (sorted(folder.glob(f"{name}*")) if whole else ())
        if image.suffix in IMAGES
        if image.stem == name or image.stem.startswith(f"{name}__")
    ]
    return {
        "sheet": text,
        "steps": [sum(tick != " " for tick, _ in steps), len(steps)],
        "next": next((step for tick, step in steps if tick == " "), None),
        "ready": bool(decided),
        "open": len(read_points(OPEN, text)),
        "alone": alone,
        "passes": read_passes(text) if whole else [],
        "pictures": pictures,
    }


def fold(text: str) -> str:
    """Return a name as it is compared: without bold, code nor capitals."""
    return re.sub(r"\*\*|`", "", text).strip().casefold()


def find_key(names: dict[str, tuple[str, str]], text: str) -> str | None:
    """Return what a label of architecture.md stands for, in either language."""
    wanted = fold(text)
    return next((key for key in names if wanted in map(fold, names[key])), None)


def read_line(point: str) -> tuple[str | None, str, str]:
    """Return what a line is, who or what it is about, and what it says."""
    if not (found := LINE.fullmatch(point)):
        return None, "", ""
    return find_key(LINES, found[1]), (found[2] or "").strip(), found[3].strip()


def read_dated(text: str) -> tuple[str, str | None]:
    """Cut "SQLite, 2026-12-28" in two; no date when it is missing or cannot exist."""
    # A model version or the end of a pricing URL can itself look like a date.
    if not (found := re.search(rf"(?:^|[,\s])\(?({DATE})\)?\.?$", text)):
        return text, None
    try:
        dt.date.fromisoformat(found[1])
    except ValueError:
        return text, None
    return text[: found.start()].rstrip(" ,"), found[1]


def cut_section(text: str) -> tuple[list[list[str]], list[str], list[str]]:
    """Return the rows of the table of a section, its points and its other lines."""
    rows, points, rest = [], [], []
    inside = False  # a point goes on until an empty line
    for line in text.split("\n"):
        if line.startswith("|"):
            if not re.fullmatch(r"[|\s:-]+", line):
                cells = re.split(r"(?<!\\)\|", line)[1:]
                if not cells[-1].strip():  # after the last bar
                    cells.pop()
                rows.append([cell.replace("\\|", "|").strip() for cell in cells])
            inside = False
        elif found := re.match(r"[-*+] +(.+)", line):
            points.append(found[1])
            inside = True
        elif line and inside:
            points[-1] += f" {line}"
        else:
            inside = False
            if line and not line.startswith("```"):
                rest.append(line)
    return rows, points, rest


def read_objections(points: list[str], wrong: Callable[[str, str], None]) -> tuple[list[dict[str, Any]], list[str]]:  # fmt: skip
    """Take the objections of another model out of the points, each with its answer."""
    objections: list[dict[str, Any]] = []
    others = []
    for point in points:
        key, model, text = read_line(point)
        if key == "objection":
            objections.append({"model": model, "text": text, "answer": ""})
        elif key == "answer" and objections and not objections[-1]["answer"]:
            objections[-1]["answer"] = text
        else:
            others.append(point)
    for objection in objections:
        told = textwrap.shorten(objection["text"], 60, placeholder="...")
        if not objection["model"]:
            wrong(f"which model objects? Objection (<model>): {told}", f"quel modèle objecte ? Objection (<modèle>) : {told}")  # fmt: skip
        if not objection["answer"]:
            wrong(f"objection without an answer: {told}", f"objection sans réponse : {told}")
    return objections, others


def tell_unread(lines: list[str], wrong: Callable[[str, str], None]) -> None:
    """Say what the page will not show, rather than lose it in silence."""
    for line in lines:
        told = textwrap.shorten(line, 60, placeholder="...")
        wrong(f"not read, unknown or written twice: {told}", f"pas lu, inconnu ou écrit deux fois : {told}")  # fmt: skip


def filled(text: str) -> bool:
    """A dash or a question mark is a placeholder, including in bold or code."""
    return bool(text.strip(" -–—?.…*`"))


def read_options(rows: list[list[str]], rest: list[str], wrong: Callable[[str, str], None]) -> list[dict[str, Any]]:  # fmt: skip
    """Read the table of a choice, one option in each column."""
    names = [re.sub(r"\*\*|`", "", name).strip() for name in rows[0][1:]] if rows else []
    cells: dict[str, list[str]] = {}
    for label, *values in rows[1:]:
        key = find_key(ROWS, label)
        if not key or key in cells or len(values) > len(names):
            rest.append(f"| {label} |")
        else:
            cells[key] = values + [""] * (len(names) - len(values))
    for key in ROWS:
        cells.setdefault(key, [""] * len(names))
    empty = {
        key: [name for name, cell in zip(names, cells[key], strict=True) if not filled(cell)]
        for key in ROWS
    }  # fmt: skip
    if not all(map(filled, names)):
        wrong("an option of the table has no name", "une option du tableau n'a pas de nom")
    if any(empty.values()):
        en, fr = (
            ", ".join(f"{ROWS[key][lang]} ({', '.join(left)})" for key, left in empty.items() if left)
            for lang in (0, 1)
        )  # fmt: skip
        wrong(f"to fill in the table: {en}", f"à remplir dans le tableau : {fr}")
    return [
        {"name": name, **{key: cells[key][i] for key in ROWS}, "sources": []}
        for i, name in enumerate(names)
    ]


def check_cost(option: dict[str, Any], wrong: Callable[[str, str], None]) -> None:
    """A price has its source and the date it was read, or it is said to be unknown."""
    name, cost = option["name"], option["cost"].strip("*` ")
    # "unknown, about 4 €" is a guess, not an unknown
    unknown = not filled(cost) or re.fullmatch(r"(?:unknown|inconnu)\b\D*", cost, re.IGNORECASE)
    if not unknown and not re.search(r"\d", cost):
        wrong(f"cost of {name}: write a number, or unknown", f"coût de {name} : écrire un nombre, ou inconnu")  # fmt: skip
        return
    # Only a plain zero is exempt. A free plan may say "one user" in words.
    currency = r"(?:[€$£¥₹]|[A-Z]{3}|euros?|dollars?)"
    zero = re.fullmatch(rf"{currency}?\s*0+(?:[.,]0+)?\s*{currency}?", cost)
    sources = option["sources"]
    tomorrow = (dt.date.today() + dt.timedelta(days=1)).isoformat()  # already there, elsewhere
    if (not sources and not (unknown or zero)) or any(
        not re.search(r"\w\.\w", s["text"]) or not s["date"] or s["date"] > tomorrow for s in sources
    ):
        wrong(
            f"cost of {name}: give its source and the date it was read, - Source ({name}): <address>, <yyyy-mm-dd>",
            f"coût de {name} : donner sa source et la date de lecture, - Source ({name}) : <adresse>, <aaaa-mm-jj>",
        )


def read_shaping(title: str, text: str, observed: bool, wrong: Callable[[str, str], None]) -> dict[str, Any]:  # fmt: skip
    """Read a choice that shapes the project: its options, the one taken, and why.

    One observed in the code was not weighed: only what is there has to be described.
    """
    rows, points, rest = cut_section(text)
    options = read_options(rows, rest, wrong)
    by_name = {fold(option["name"]): option for option in options}
    if len(by_name) != len(options):
        wrong("two options have the same name", "deux options portent le même nom")
    objections, points = read_objections(points, wrong)
    once: dict[str, str] = {}
    before = []
    for point in points:
        key, about, said = read_line(point)
        if key == "source" and fold(about) in by_name:
            source, date = read_dated(said)
            by_name[fold(about)]["sources"].append({"text": source, "date": date})
        elif key == "before" and (old := re.fullmatch(rf"(.+?), ({DATE})\s*:\s*(.+)", said)) and read_dated(old[2])[1]:  # fmt: skip
            before.append({"name": old[1], "date": old[2], "why": old[3]})
        elif key in ONCE and key not in once:
            once[key] = said
        else:
            rest.append(point)
    tell_unread(rest, wrong)

    for option in options:
        check_cost(option, wrong)
    if not options:
        wrong("no table of its options", "pas de tableau de ses options")
    elif len(by_name) < 2 and not filled(once.get("only", "")) and not observed:
        wrong("only one option: add another, or say why, - Only one: <reason>", "une seule option : en ajouter une autre, ou dire pourquoi, - Une seule option : <raison>")  # fmt: skip
    needed = ("why", "change") if len(by_name) < 2 else ("recommended", "why", "change")
    if left := [ONCE[key] for key in needed if not filled(once.get(key, "")) and not observed]:
        en, fr = (", ".join(names) for names in zip(*left, strict=True))
        wrong(f"missing: {en}", f"il manque : {fr}")
    picked = {"recommended": once.get("recommended", "")}
    chosen = once.get("chosen", "")
    picked["chosen"], date = (chosen, None) if fold(chosen) in by_name else read_dated(chosen)
    for key, name in picked.items():
        if name and fold(name) not in by_name:
            wrong(f"{ONCE[key][0]}: {name} is not in the table", f"{ONCE[key][1]} : {name} n'est pas dans le tableau")  # fmt: skip
        picked[key] = by_name.get(fold(name), {}).get("name") if name else None
    if picked["chosen"] and not date and not observed:
        wrong("chosen without its date", "choisi sans sa date")
    return {
        "title": title,
        "options": options,
        **picked,
        "date": date,
        **{key: once.get(key, "") for key in ("why", "change", "only")},
        "objections": objections,
        "before": before,
    }


def drawing_boxes(line: str) -> Iterator[tuple[str, str]]:
    """Keep links inside details like 'API (Python + SQLite (local))' as text."""
    depth, start, link = 0, 0, ""
    for token in LINK.finditer(line):
        if token[0] == "(":
            depth += 1
        elif token[0] == ")":
            depth = max(0, depth - 1)
        elif not depth:
            yield link, line[start:token.start()]
            start, link = token.end(), "+" if token[1] == "+" else "->"
    yield link, line[start:]


def read_drawing(lines: list[str]) -> list[list[dict[str, str]]]:
    """Read "Browser (phone) -> Server + Files": on each line, boxes and what links them."""
    drawing = []
    for line in lines:
        drawing.append([])
        for link, box in drawing_boxes(line):
            name, _, detail = box.partition("(")
            if not name.strip() or not detail.endswith(")"):
                name, detail = box, ")"
            drawing[-1].append({"name": name.strip(), "detail": detail[:-1], "link": link})
    return drawing


def tidy(text: str) -> str:
    """Return a file without its comments, its indents nor what a terminal would obey."""
    kept, start = [], 0
    while (opening := text.find("<!--", start)) >= 0 and (end := text.find("-->", opening)) >= 0:
        kept.append(text[start:opening])
        start = end + 3
    lines = "".join([*kept, text[start:]]).split("\n")
    return "\n".join(" ".join(CONTROLS.sub(" ", line).split()) for line in lines)


def empty_architecture(state: str) -> dict[str, Any]:
    """Return what the page and the commands expect, with nothing read yet."""
    return {
        "state": state,
        "drawing": [],
        "objections": [],  # on the whole
        "choices": [],
        "small": {"points": [], "settled": None},
        "open": [],
        "passes": [],
    }


def read_architecture(home: Path, state: Any) -> tuple[dict[str, Any], list[tuple[str, str]]]:
    """Read roadmap/architecture.md, what is still to settle in it and what is wrong."""
    problems: list[tuple[str, str]] = []

    def report(title: str = "") -> Callable[[str, str], None]:
        place = f"architecture, {title}" if title else "architecture"
        return lambda en, fr: problems.append(both(f"{place}: {en}", f"{place} : {fr}"))

    if state not in ARCHITECTURES:
        names = ", ".join(ARCHITECTURES)
        report()(f"in roadmap.toml, it must be one of {names}", f"dans roadmap.toml, elle doit valoir {names}")  # fmt: skip
        state = "draft"  # as the hook does: no code on a doubt
    try:
        # what is not understood is repeated by --check: never what a link leads to
        if (home / "roadmap").is_symlink():
            raise Refused("not read, roadmap/ is a link", "pas lue, roadmap/ est un lien")
        text = tidy(read_own(home / "roadmap" / "architecture.md", READABLE))
    except Refused as error:
        report("roadmap/architecture.md")(*error.args)
        return empty_architecture(state), problems
    before, *sections = re.split(r"^## +(.+)\n?", text, flags=re.MULTILINE)
    found = empty_architecture(state)
    if not text.strip():
        report()("no roadmap/architecture.md", "pas de roadmap/architecture.md")
        return found, problems

    tell_unread([line for line in before.split("\n") if line.strip() and not line.startswith("# ")], report())  # fmt: skip
    for title, body in zip(sections[::2], sections[1::2], strict=True):
        part, title, wrong = find_key(PARTS, title), title.strip(), report(title.strip())
        if part == "reviews":
            for line in review_lines(body):
                if reading := read_pass(line):
                    found["passes"].append(reading)
                else:
                    tell_unread([line], wrong)
            continue
        if not part:
            choice = read_shaping(title, body, state == "observed", wrong)
            found["choices"].append(choice)
            if not choice["chosen"]:
                found["open"].append(title)
            continue
        rows, points, rest = cut_section(body)
        objections, points = read_objections(points, wrong)
        found["objections"] += objections
        rest_of_table = [f"| {' | '.join(row)} |" for row in rows]
        if part == "drawing":
            found["drawing"] += read_drawing(rest)
            tell_unread(rest_of_table + points, wrong)
            continue
        small = found["small"]
        for point in points:
            key, _, said = read_line(point)
            if key != "settled":
                small["points"].append(point)
                continue
            other, date = read_dated(said)
            if small["settled"]:
                tell_unread([point], wrong)
            elif other or not date:
                wrong("settled without its date", "réglés sans leur date")
            else:
                small["settled"] = date
        tell_unread(rest_of_table + rest, wrong)
        if small["points"] and not small["settled"] and state != "observed":
            found["open"].append(title)

    if not found["drawing"]:
        report()("no drawing of the whole", "pas de schéma de l'ensemble")
    if not found["choices"]:
        report()("no choice that shapes the project", "aucun choix qui structure le projet")
    if found["open"] and state != "draft":
        names = ", ".join(found["open"])
        report()(f"{state}, but still to settle: {names}", f"{state}, mais encore à régler : {names}")  # fmt: skip
    return found, problems


def build(
    root: Path, whole: bool = True, harness: str = "claude"
) -> tuple[dict[str, Any], list[str]]:
    """Merge roadmap.toml with git; return the page data and the problems found.

    Not `whole`, it is quicker, without the pictures nor the lines of the releases:
    enough for a summary, not for the page of the project.
    """
    home = roadmap_folder(root)
    roadmap = read_toml(home / "roadmap.toml")
    features: list[dict[str, Any]] = roadmap.get("feature", [])
    areas: list[dict[str, Any]] = roadmap.get("area", [])
    if not all(
        isinstance(tables, list) and all(isinstance(table, dict) for table in tables)
        for tables in (features, areas)
    ):
        raise tomllib.TOMLDecodeError("write [[feature]] and [[area]], in double [[ ]]")
    for table in (*features, *areas):
        for key in ("id", "title"):
            if not isinstance(table.get(key, ""), str):
                raise tomllib.TOMLDecodeError(f"write {key} = {table[key]} in quotes")
    tables = (value if isinstance(value, list) else [value] for value in roadmap.values())
    misplaced = next((t for some in tables for t in some if isinstance(t, dict) and "architecture" in t), None)
    if misplaced is not None and "architecture" not in roadmap:
        roadmap["architecture"] = misplaced.pop("architecture")  # as the hook reads it
    else:
        misplaced = None
    area_ids = {area.get("id") for area in areas}
    declared, plan_problems = read_plan(roadmap)
    history = read_history(root, set(declared), whole)
    settings, pending, mistakes = read_settings(home)
    problems = [*mistakes, *check_git(root, home, history["branches"], harness)]
    architecture = None
    if "architecture" in roadmap:
        # a new project settles it another way, one already drawn has nothing left to answer
        pending = [choice for choice in pending if choice["id"] != "architecture"]
        architecture, mistakes = read_architecture(home, roadmap["architecture"])
        problems += mistakes
    if misplaced is not None:
        problems.append(
            both(
                "architecture in roadmap.toml: move it to the top, above the first [[area]]",
                "architecture dans roadmap.toml : la mettre en haut, au-dessus du premier [[area]]",
            )
        )
    by_id: dict[str, dict[str, Any]] = {}
    unfinished = set()
    for feature in features:
        unnamed = not feature.get("id") or not feature.get("title")
        name = feature["id"] = feature.get("id") or "?"
        feature["title"] = feature.get("title") or name
        if name in by_id:
            problems.append(
                both(f"{name}: duplicate id", f"{name} : identifiant en double")
            )
        by_id[name] = feature
        if feature.get("status") not in ("done", "retired"):
            unfinished.add(name)
        if unknown := set(feature) - FIELDS:
            problems.append(
                both(
                    f"{name}: unknown field {', '.join(sorted(unknown))}",
                    f"{name} : champ inconnu {', '.join(sorted(unknown))}",
                )
            )
        if unnamed:
            problems.append(
                both(
                    f"{name}: id and title are required",
                    f"{name} : id et title sont obligatoires",
                )
            )
        if architecture and name == "architecture":
            problems.append(
                both(
                    f"{name}: this id is the one of roadmap/architecture.md, give the feature another",
                    f"{name} : cet id est celui de roadmap/architecture.md, en donner un autre à la feature",
                )
            )
        if feature.get("status") not in STATUSES:
            problems.append(
                both(
                    f"{name}: status must be one of {', '.join(STATUSES)}",
                    f"{name} : status doit valoir {', '.join(STATUSES)}",
                )
            )
            feature["status"] = "idea"
        if areas and feature.get("area") not in area_ids:
            problems.append(
                both(
                    f"{name}: area missing or unknown",
                    f"{name} : partie « area » absente ou inconnue",
                )
            )
            feature["area"] = areas[0].get("id")
        feature.update(read_sheet(home, name, whole))
    if (home / "roadmap").is_dir():
        for sheet in sorted((home / "roadmap").glob("*.md")):
            if architecture and sheet.stem == "architecture":
                continue
            if sheet.stem not in by_id:
                problems.append(
                    both(
                        f"sheet roadmap/{sheet.name} without a feature",
                        f"fiche roadmap/{sheet.name} sans feature",
                    )
                )

    features = list(by_id.values())  # of two with the same id, the last

    plan, mistakes = assign_releases(declared, features, history["out"])
    problems += plan_problems + mistakes
    places = {name: i for i, release in enumerate(plan) for name in release["features"]}
    for feature in features:
        feature["place"] = places.get(feature["id"], len(plan))
    # what is left to build follows the releases; what is over keeps its place in the list
    over = ("done", "retired")
    left = (feature for feature in features if feature["status"] not in over)
    in_order = iter(sorted(left, key=lambda feature: feature["place"]))
    features = [f if f["status"] in over else next(in_order) for f in features]

    # feature/agenda_widget belongs to agenda_widget if it exists, else to agenda
    owner: dict[str, str] = {}
    for branch in history["branches"]:
        if WORK_BRANCH.match(branch):
            work = branch.split("/", 1)[1]
            owners = [n for n in by_id if work == n or work.startswith(f"{n}_")]
            owner[branch] = max(owners, key=len, default="")

    claimed: set[str] = set()
    # thousands of commits, hundreds of features: each scope is compared once
    written_scopes = {commit["scope"] for commit in history["commits"]}
    for name, feature in by_id.items():
        seen = {name}
        parent = feature.get("parent")
        while parent:
            if parent not in by_id or parent in seen:
                loops = parent in seen
                problems.append(
                    both(
                        f"{name}: parent {parent} {'loops' if loops else 'unknown'}",
                        f"{name} : parent {parent} {'en boucle' if loops else 'inconnu'}",
                    )
                )
                feature["parent"] = None
                break
            seen.add(parent)
            parent = by_id[parent].get("parent")

        scopes = [name, *feature.get("scopes", [])]
        wild = [scope for scope in scopes if set("*?[") & set(scope)]
        own = written_scopes & (set(scopes) - set(wild))
        own |= {w for w in written_scopes if any(fnmatchcase(w, s) for s in wild)}
        feature["commits"] = [c for c in history["commits"] if c["scope"] in own]
        claimed.update(commit["sha"] for commit in feature["commits"])
        feature["branches"] = [
            branch for branch, feature_id in owner.items() if feature_id == name
        ]
        feature["here"] = history["branch"] in feature["branches"]
        feature["unmerged"] = [
            branch for branch in feature["branches"] if branch in history["unmerged"]
        ]
        feature["command"] = command(feature)
        status = feature["status"]
        if status == "done" and feature["unmerged"] and not feature["here"]:
            branch = feature["unmerged"][0]
            problems.append(
                both(
                    f"{name}: done but {branch} is not merged into dev",
                    f"{name} : livrée mais {branch} n'est pas fusionnée dans dev",
                )
            )
        started = bool(feature["commits"] or feature["branches"])
        if status == "done" and not feature.get("delivered"):
            problems.append(
                both(
                    f"{name}: done without a 'delivered' date",
                    f"{name} : livrée sans date « delivered »",
                )
            )
        # the one feature that a later delivery plans again: no branch, a new step
        done, total = feature["steps"]
        again = name == "security_review" and not feature["branches"] and done < total
        if status in ("idea", "planned") and started and not again:
            problems.append(
                both(
                    f"{name}: work started but status = {status}",
                    f"{name} : travail commencé mais status = {status}",
                )
            )
        if status == "active" and not started:
            problems.append(
                both(
                    f"{name}: active without a commit or a branch",
                    f"{name} : active sans commit ni branche",
                )
            )
        if status == "active" and not feature["sheet"]:
            problems.append(
                both(
                    f"{name}: active without a sheet roadmap/{name}.md",
                    f"{name} : en cours sans fiche roadmap/{name}.md",
                )
            )
        done, total = feature["steps"]
        if status == "done" and done < total:
            problems.append(
                both(
                    f"{name}: done with {total - done} unticked step(s)",
                    f"{name} : livrée avec {total - done} étape(s) non cochée(s)",
                )
            )

    if whole:
        errors: list[OSError] = []
        folders, shared = find_folders(errors), roadmap_git(home)
        for error in errors:
            problems.append(both(f"Cannot check folders: {error}", f"Dossiers non vérifiés : {error}"))
        for name in by_id:
            left = folders.get(folder_key(shared, name), [])
            if left and name not in unfinished:
                told = f"azimut.py --clean {shlex.quote(name)} ({', '.join(map(str, left))})"
                problems.append(
                    both(
                        f"{name}: over, but folders made for it are left, to delete unless a session is at work on it: {told}",
                        f"{name} : terminée, mais des dossiers faits pour elle restent, à supprimer sauf si une session y travaille : {told}",
                    )
                )
    orphans = sorted(
        {
            commit["scope"]
            for commit in history["commits"]
            if commit["type"] in ("feat", "fix") and commit["scope"]
            if commit["sha"] not in claimed
        }
    )
    if orphans:
        problems.append(
            both(
                f"commits outside the roadmap, scopes: {', '.join(orphans)}",
                f"commits hors roadmap, scopes : {', '.join(orphans)}",
            )
        )
    data = {
        "lang": read_lang(),
        "project": str(roadmap.get("project", home.name)),
        "summary": str(roadmap.get("summary", "")),
        "autopilot": read_autopilot(settings, roadmap),
        "settings": resolve_settings(settings, harness),
        "pending": pending,
        "choices": list_settings(settings, roadmap),
        "today": dt.date.today(),
        "areas": areas or [{"id": None, "title": roadmap.get("project", home.name)}],
        "features": features,
        "releases": history["releases"],
        "architecture": architecture,
        "plan": plan,
        "to_release": history["to_release"],
        "unpushed": history["unpushed"],
        "uncommitted": history["uncommitted"],
        "branch": history["branch"],
        "last": max((commit["date"] for commit in history["commits"]), default=None),
        "problems": problems,
    }
    # Both pages and --progress show the same three, including ideas promised for a release.
    data["next"] = [
        f["id"] for f in line_up(data)
        if f["status"] == "planned" or f["place"] < len(plan)
    ][:3]
    data["command"] = suggest(data)
    if is_draft(data):
        # A sheet has its own command to copy, even when the project says to wait.
        for feature in features:
            if feature["command"]:
                feature["command"] = data["command"]
    say = speak(data["lang"])
    return data, [say(*problem) for problem in problems]


def command(feature: dict[str, Any]) -> str | None:
    """Return what to type to move a feature forward, if it can move."""
    name, status = feature["id"], feature["status"]
    done, total = feature["steps"]
    if status == "idea" or (status == "planned" and not feature["ready"]):
        return f"/azimut:discuss {name}"
    if status == "planned":
        return f"/azimut start {name}"
    if status == "active":
        # without steps, a first commit is the only sign that there is something to deliver
        built = done == total if total else feature["commits"]
        return f"/azimut {'deliver' if built else 'start'} {name}"
    if status == "done" and feature["unmerged"]:
        return f"/azimut deliver {name}"
    return None


def typed(command: str, harness: str) -> str:
    """Return a command as it is typed in the harness: a skill is $plugin:skill in Codex."""
    if harness != "codex":
        return command
    rest = command.removeprefix("/azimut")
    return f"$azimut{rest}" if rest.startswith(":") else f"$azimut:azimut{rest}"


def translate(choice: dict[str, Any], say: Say) -> dict[str, Any]:
    """Return a choice, or one of its options, with its texts in one language."""
    texts = ("title", "question", "unanswered", "label", "changes")
    told = choice | {key: say(*choice[key]) for key in texts if key in choice}
    if "option" in choice:
        told["option"] = [translate(option, say) for option in choice["option"]]
    return told


def summarize(data: dict[str, Any]) -> dict[str, Any]:
    """Keep what the Paseo plugin and the page of all projects show."""
    kept = ("id", "title", "area", "status", "goal", "review", "steps", "next", "open",
            "alone", "ready", "here", "unmerged", "command", "place")  # fmt: skip
    copied = ("lang", "project", "summary", "autopilot", "settings", "areas", "architecture",
              "plan", "to_release", "unpushed", "uncommitted", "branch", "last", "next", "command")  # fmt: skip
    say = speak(data["lang"])
    return {
        **{key: data[key] for key in copied},
        "pending": [translate(choice, say) for choice in data["pending"]],
        "features": [{key: f.get(key) for key in kept} for f in data["features"]],
        "problems": [say(*problem) for problem in data["problems"]],
        "version": next(
            (r["tag"] for r in reversed(data["releases"]) if r["tag"]), None
        ),
    }


def in_progress(summary: dict[str, Any]) -> list[dict[str, Any]]:
    """List the features being built or not merged, the one of this branch first."""
    features = [
        feature
        for feature in summary["features"]
        if feature["status"] == "active"
        or (feature["status"] == "done" and feature["unmerged"])
    ]
    return sorted(features, key=lambda feature: not feature["here"])


def badge(summary: dict[str, Any]) -> dict[str, Any] | None:
    """Say the one thing a workspace shows in the sidebar of Paseo, None for nothing.

    The feature of its branch speaks for it, even to say nothing; without one, those of the
    project do. A decision to make comes before the steps done.
    """
    features = in_progress(summary)
    if any(feature["here"] for feature in summary["features"]):
        features = [feature for feature in features if feature["here"]]
    if not features:
        return None
    waiting = next(filter(waits, features), None)
    feature = waiting or features[0]
    return {
        "title": feature["title"][:200],  # one for each workspace
        "open": feature["open"] if waiting else 0,
        "steps": feature["steps"],
    }


def line_up(summary: dict[str, Any]) -> list[dict[str, Any]]:
    """List what is not begun, in order: each release, its ideas last, then the rest."""
    features = [
        feature
        for status in ("planned", "idea")
        for feature in summary["features"]
        if feature["status"] == status
    ]
    return sorted(features, key=lambda feature: feature["place"])


def missing(summary: dict[str, Any], release: dict[str, Any]) -> list[str]:
    """List the features that a planned release still waits for."""
    done = {f["id"] for f in summary["features"] if f["status"] == "done"}
    return [name for name in release["features"] if name not in done]


def is_draft(summary: dict[str, Any]) -> bool:
    """Tell whether the architecture waits for the user: until then, nothing is built."""
    return bool(summary["architecture"]) and summary["architecture"]["state"] == "draft"


def tell_draft(architecture: dict[str, Any], say: Say) -> str:
    """Say what a draft of the architecture waits for."""
    if not architecture["choices"]:
        return say("its choices are still to write", "ses choix restent à écrire")
    if left := ", ".join(architecture["open"]):
        return say(f"to settle: {left}", f"à régler : {left}")
    return say("every choice is settled, your yes to the whole is missing", "tous les choix sont réglés, il manque ton oui à l'ensemble")  # fmt: skip


def suggest(summary: dict[str, Any]) -> str:
    """Return the command that moves the project forward."""
    if is_draft(summary):
        return "/azimut:progress"  # goes on at the next choice
    if active := in_progress(summary):
        return active[0]["command"]
    plan = summary["plan"]
    if plan and plan[0]["features"] and not missing(summary, plan[0]):
        return f"/azimut release {plan[0]['version']}"
    if following := summary["next"]:
        return next(f["command"] for f in summary["features"] if f["id"] == following[0])
    if summary["to_release"]:
        return "/azimut release <x.y>"
    return next(
        (f["command"] for f in summary["features"] if f["status"] == "idea"),
        "/azimut idea <text>",
    )


def waits(feature: dict[str, Any]) -> bool:
    """Tell whether a feature needs the user: a point left open once it was discussed."""
    discussed = feature["ready"] or feature["status"] in ("active", "done")
    return bool(feature["open"]) and discussed


def upcoming(summary: dict[str, Any]) -> str | None:
    """Return the next command in autopilot, if something can move without the user."""
    if is_draft(summary):
        return None
    # a branch left on a delivered feature is a fix the user began: theirs to finish
    active = [f for f in in_progress(summary) if f["status"] == "active"]
    for feature in (*active, *line_up(summary)):
        if not waits(feature):
            return feature["command"]
    return None


def finite(value: Any) -> Any:
    """Return a value that JSON can hold: TOML has nan and inf, JSON does not."""
    if isinstance(value, dict):
        return {key: finite(inside) for key, inside in value.items()}
    if isinstance(value, list):
        return [finite(inside) for inside in value]
    return str(value) if isinstance(value, float) and not math.isfinite(value) else value  # fmt: skip


def progress(summary: dict[str, Any], say: Say, harness: str = "claude") -> str:
    """Tell in a few lines where the project stands and what to type next."""
    by_status: dict[str, list[dict[str, Any]]] = {status: [] for status in STATUSES}
    for feature in summary["features"]:
        by_status.setdefault(feature["status"], []).append(feature)
    done, active, planned = (by_status[s] for s in ("done", "active", "planned"))
    total = len(done) + len(active) + len(planned)
    delivered = f"{len(done)}/{total} {say('delivered', 'livrées')}"
    branch = f"{say('branch', 'branche')} {summary['branch'] or '?'}"
    lines = [f"{summary['project']} · {delivered} · {branch}"]
    if summary["autopilot"]:
        project = summary["autopilot"] == "project"
        where = ("project", "ce projet") if project else ("machine", "cette machine")
        lines.append(say(f"Autopilot: on, for this {where[0]}", f"Autopilote : allumé, pour {where[1]}"))  # fmt: skip

    if summary["pending"]:
        lines.append(f"\n{say('New in Azimut', 'Nouveau dans Azimut')}")
    for choice in summary["pending"]:
        lines.append(f"  {choice['id']:16} {choice['title']}")
        if "option" not in choice:  # a change to read: it says what changed
            lines.append(f"    {choice['unanswered']}")
        else:
            best = choice["option"][0]
            unanswered = say("if you do nothing:", "si tu ne fais rien :")
            lines.append(f"    {unanswered} {choice['unanswered']}")
            label = say("recommended:", "recommandé :")
            lines.append(f"    {label} {best['label']}. {best['changes']}")
    if summary["pending"]:
        lines.append(f"  {say('to settle:', 'pour régler :')} {typed('/azimut choices', harness)}")  # fmt: skip
    if behind := paseo_behind():
        lines.append(f"\n{say(*behind)}")

    def block(title: str, features: list[dict[str, Any]]) -> None:
        if features:
            lines.append(f"\n{title}")
        for feature in features:
            ticked, steps = feature["steps"]
            note = f"  {ticked}/{steps}" if steps else ""
            if feature["status"] == "done":
                note = f"  ({say('built, not merged', 'développée, pas fusionnée')})"
            if feature["status"] in ("planned", "idea"):
                ready = say("ready", "prête"), say("to discuss", "à discuter")
                prepared = feature["status"] == "planned" and feature["ready"]
                note = f"  ({ready[0] if prepared else ready[1]})"
            lines.append(f"  {feature['id']:16} {feature['title']}{note}")
            if feature["status"] == "active" and feature["next"]:
                label = say("next step:", "prochaine étape :")
                lines.append(f"    {label} {feature['next']}")
            if feature["open"]:
                lines.append(f"    {feature['open']} {say('to decide', 'à décider')}")

    if is_draft(summary):
        lines.append(f"\n{say('Architecture: draft, no code before your yes', 'Architecture : brouillon, pas de code avant ton oui')}")  # fmt: skip
        lines.append(f"  {tell_draft(summary['architecture'], say)}")
    if summary["plan"]:
        release = summary["plan"][0]
        size, waited = len(release["features"]), missing(summary, release)
        count = f"{size - len(waited)}/{size} {say('delivered', 'livrées')}"
        lines.append(f"\n{say('Next release:', 'Prochaine version :')} {release['version']} · {count}")  # fmt: skip
        if release["goal"]:
            lines.append(f"  {release['goal']}")
        if waited:
            lines.append(f"  {say('missing:', 'il manque :')} {', '.join(waited)}")
        elif not size:
            lines.append(f"  {say('no feature given to it yet', 'aucune feature ne lui est donnée')}")  # fmt: skip
    block(say("In progress", "En cours"), in_progress(summary))
    by_id = {f["id"]: f for f in summary["features"]}
    block(say("Next", "Ensuite"), [by_id[name] for name in summary["next"]])
    review = [feature["id"] for feature in summary["features"] if feature["review"]]
    if review:
        lines.append(f"\n{say('To review:', 'À revoir :')} {', '.join(review)}")
    alone = [feature for feature in summary["features"] if feature["alone"]]
    if alone:
        lines.append(f"\n{say('Decided without you', 'Décidé sans toi')}")
    for feature in alone:
        lines.append(f"  {feature['id']:16} {feature['title']}")
        lines += [f"    - {point}" for point in feature["alone"]]
    ideas = [feature["id"] for feature in by_status["idea"]]
    if ideas:
        lines.append(f"\n{say('Ideas:', 'Idées :')} {', '.join(ideas)}")
    counts = (
        (
            summary["to_release"],
            say("commits to release", "commits à mettre en production"),
        ),
        (summary["unpushed"], say("commits not pushed", "commits non poussés")),
        (summary["uncommitted"], say("files not committed", "fichiers non commités")),
    )
    waiting = ", ".join(f"{label} ({count})" for count, label in counts if count)
    if waiting:
        lines.append(f"\n{say('Git:', 'Git :')} {waiting}")
    lines += [f"! {problem}" for problem in summary["problems"]]
    following = typed(suggest(summary), harness)
    lines.append(f"\n{say('Next command:', 'Commande suivante :')} {following}")
    return "\n".join(lines)


def render(data: dict[str, Any], template: str = "project.html") -> str:
    """Return a standalone HTML page."""
    # "<" escaped so that no commit subject can close the script element
    payload = json.dumps(data, ensure_ascii=False, default=str).replace("<", "\\u003c")
    folder = Path(__file__).parent
    page = (folder / template).read_text(encoding="utf-8")
    for mark, name in (
        ("__CSS__", "common.css"),
        ("__GRAPHITE__", "graphite.css"),
        ("__JS__", "common.js"),
    ):
        page = page.replace(mark, (folder / name).read_text(encoding="utf-8"))
    page = page.replace("__THEME__", read_theme())
    return page.replace("__DATA__", payload)


def write_page(folder: Path, name: str, html: str) -> Path:
    """Write a page in the folder of the pages and return its path."""
    page = folder / f"{name}.html"
    page.write_text(html, encoding="utf-8")
    return page


def cache_folder() -> Path:
    """Return the folder of the generated pages, a new temporary one if it is refused.

    The sandbox of Codex forbids it. Only writing there tells: the folder may exist.
    """
    cache = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "azimut"
    try:
        cache.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryFile(dir=cache):
            return cache
    except OSError:
        try:
            return Path(tempfile.mkdtemp(prefix="azimut_"))
        except OSError as error:  # a session that is read-only
            sys.exit(f"The page cannot be written: {error}")


@contextlib.contextmanager
def git_apart(root: Path, folder: Path) -> Iterator[Callable[..., bytes]]:
    """Give a git that works on the copy in that folder, and runs nothing anyone has set.

    A filter, a hook, fsmonitor, a diff tool, the gpg of a log: the settings of a project
    or of its user can run a command almost anywhere. So its repository is a new one,
    deleted afterwards, that only reads the objects of the project. The .git of the project
    is not written either: the sandbox of Codex forbids it.
    """

    def place(name: str) -> Path:
        return git_path(root, "--path-format=absolute", "--git-path", name)

    settings = {"core.symlinks": "false", "core.attributesFile": os.devnull}
    with contextlib.suppress(subprocess.CalledProcessError):  # not set
        ignored = git(root, "config", "--type=path", "core.excludesFile").rstrip("\n")
        settings["core.excludesFile"] = str(root / ignored)
    options = [word for key, value in settings.items() for word in ("-c", f"{key}={value}")]  # fmt: skip
    # between quotes: a ":" in the path would make two of it
    objects = re.sub(r'(["\\])', r"\\\1", str(place("objects")))
    environment = without_settings() | {
        "GIT_WORK_TREE": str(folder / "copy"),
        "GIT_ALTERNATE_OBJECT_DIRECTORIES": f'"{objects}"',
    }

    def run(*args: str) -> bytes:
        return subprocess.run(
            ["git", *options, *args], check=True, capture_output=True,
            cwd=folder / "copy", env=environment, stdin=subprocess.DEVNULL,
        ).stdout  # fmt: skip

    with tempfile.TemporaryDirectory(dir=folder) as own:
        environment["GIT_DIR"] = own
        form = git(root, "rev-parse", "--show-object-format").strip()
        run("init", "-q", "--template=", f"--object-format={form}")
        Path(own, "info").mkdir(exist_ok=True)
        for name in ("info/exclude", "shallow"):
            if place(name).exists():
                shutil.copyfile(place(name), Path(own, name))
        # the attributes of the project count for nothing: they can hide or change lines
        environment["GIT_ATTR_SOURCE"] = empty_tree(run)
        yield run


def empty_tree(run: Callable[..., bytes]) -> str:
    """Return the empty tree, whose name depends on the hash that the project uses."""
    return run("hash-object", "-t", "tree", "--stdin").decode().strip()


def take_commit(run: Callable[..., bytes], commit: str) -> str:
    """Put a commit in the index without the folders of hooks, and return its tree."""
    run("read-tree", f"{commit}^{{commit}}")
    run("rm", "-rqf", "--cached", "--ignore-unmatch", "--", *LEFT_OUT)
    return run("write-tree").decode().strip()


def walk(folder: Path) -> Iterator[Path]:
    """Return all that a folder holds, without following a link; what cannot be read stops."""

    def stop(error: OSError) -> None:
        raise error

    for place, folders, files in os.walk(folder, onerror=stop):
        for name in (*folders, *files):
            yield Path(place, name)


def add_roadmap(home: Path, copy: Path) -> None:
    """Put the roadmap in the copy of a commit that does not hold it; a link stays a link."""
    for name in ROADMAP:
        kept, new = home / name, copy / name
        if os.path.lexists(new) or not os.path.lexists(kept):
            continue
        if kept.is_dir() and not kept.is_symlink():
            shutil.copytree(kept, new, symlinks=True)
        else:
            shutil.copy2(kept, new, follow_symlinks=False)


def read_statuses(home: Path, name: str) -> list[Any]:
    """Return the status of a feature, one for each time the roadmap has it; stop if never."""
    # not by build(): it calls git with the settings of the project
    features = read_toml(home / "roadmap.toml").get("feature")
    found = [
        feature.get("status")
        for feature in (features if isinstance(features, list) else [])
        if isinstance(feature, dict) and feature.get("id") == name
    ]
    if not found:
        sys.exit(f"No feature {name!r} in roadmap.toml: --list gives them")
    return found


def folder_key(shared: Path, name: str) -> str:
    """Return what tells the folders of this feature of this project from all others."""
    whose = os.fsencode(shared) + b"\0" + name.encode("utf-8", "surrogateescape")
    return hashlib.sha256(whose).hexdigest()[:16]


def copies_folder(kind: str = "") -> Path:
    """Return where these folders are, unless the sandbox of Codex refuses it."""
    # Two folders of their own: a rule of Antigravity lets it write in the whole of the first,
    # so what no tool must write is not there, nor anything else of ~/.cache.
    name = "azimut_guarded" if GUARDED.fullmatch(kind) else "azimut_copies"
    return Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / name


def open_places() -> list[Path]:
    """Return the temporary folders: what is there, the sandbox of another tool can write."""
    places = [SHARED]
    with contextlib.suppress(OSError):  # a session that can write nowhere
        places.append(tempfile.gettempdir())
    return [Path(os.path.realpath(place)) for place in places]


def is_open(place: Path, root: Path) -> bool:
    """Tell whether another tool can write there: in the project or a temporary folder."""
    return any(place.is_relative_to(folder) for folder in (root.resolve(), *open_places()))


def make_folder(home: Path, name: str, kind: str) -> Path:
    """Make an empty folder for a feature, that only the user can read, and return it."""
    shared = roadmap_git(home)
    # a TMPDIR has no title: a socket made in it has about a hundred characters for its path
    titles = [] if kind == "tmp" else [
        re.sub(r"[^a-z0-9]+", "_", title.lower())[:30] for title in (home.name, name)
    ]  # fmt: skip
    prefix = "_".join((*titles, folder_key(shared, name), kind, ""))
    try:
        copies_folder(kind).mkdir(parents=True, exist_ok=True)
        made = tempfile.mkdtemp(prefix=prefix, dir=copies_folder(kind))
    except OSError as error:
        if GUARDED.fullmatch(kind):
            sys.exit(f"No folder {kind!r}, a sandbox could write in the temporary one: {error}")
        made = tempfile.mkdtemp(prefix=prefix)
    return Path(made).resolve()


def find_folders(errors: list[OSError] | None = None) -> dict[str, list[Path]]:
    """Return the folders that make_folder made for this user, by key: never a link."""
    user = os.getuid() if hasattr(os, "getuid") else 0  # Windows, where a file has none
    found: dict[str, list[Path]] = {}
    seen = set()
    for location in (copies_folder(), copies_folder("tmp"), *open_places()):
        try:
            try:
                place = Path(os.path.realpath(location, strict=True))
                if place in seen:
                    continue
                paths = sorted(place.iterdir())
            except (FileNotFoundError, NotADirectoryError):
                continue  # no cache yet
            seen.add(place)
            for path in paths:
                named = MADE.fullmatch(path.name)
                if not named or (named["title"] is None) != (named["kind"] == "tmp"):
                    continue
                try:
                    info = path.lstat()
                except FileNotFoundError:
                    continue  # removed since the listing
                if stat.S_ISDIR(info.st_mode) and info.st_uid == user:
                    found.setdefault(named["key"], []).append(path)
        except OSError as error:
            if errors is None:
                raise
            errors.append(error)
    return found


def can_trust(folder: Path, root: Path) -> bool:
    """Tell whether a folder can be used again: a snapshot, only where no tool can write."""
    if not GUARDED.fullmatch(MADE.fullmatch(folder.name)["kind"]):
        return True
    safe = Path(os.path.realpath(copies_folder("tmp")))
    return folder.parent == safe and not is_open(safe, root)


def delete_folder(folder: Path) -> bool:
    """Delete a folder and tell whether it is gone; a link inside is removed, not followed."""
    try:
        try:
            shutil.rmtree(folder)
        except PermissionError:
            # A read-only directory (Go's cache). Keep the walk anchored to each
            # open directory, even if a link replaces a name since the listing.
            if not hasattr(os, "fwalk") or not stat.S_ISDIR(folder.lstat().st_mode):
                raise
            folder.chmod(0o700, follow_symlinks=False)
            for _, folders, _, parent in os.fwalk(folder):
                for name in folders:
                    with contextlib.suppress(OSError, NotImplementedError):
                        if stat.S_ISDIR(os.lstat(name, dir_fd=parent).st_mode):
                            os.chmod(name, 0o700, dir_fd=parent, follow_symlinks=False)
            shutil.rmtree(folder)
    except (OSError, NotImplementedError, RecursionError):
        pass
    try:
        folder.lstat()
    except FileNotFoundError:
        return True
    except OSError:
        pass  # inaccessible does not mean deleted
    print(f"Not deleted, to look at: {folder}", file=sys.stderr)
    return False


def clean(home: Path, name: str) -> int:
    """Delete the folders made for a feature that is over, and say which."""
    if not all(status in ("done", "retired") for status in read_statuses(home, name)):
        sys.exit(f"{name} is not delivered: its folders stay, its work may still need them")
    errors: list[OSError] = []
    folders = find_folders(errors).get(folder_key(roadmap_git(home), name), [])
    for error in errors:
        print(f"Cannot check folders: {error}", file=sys.stderr)
    if not folders and not errors:
        print(f"Nothing to delete for {name}")
    left = int(bool(errors))
    for folder in folders:
        if delete_folder(folder):
            print(f"Deleted: {folder}")
        else:
            left = 1
    return left


def make_clone(root: Path, home: Path, name: str) -> Path:
    """Clone dev for a critic who runs and writes there, and return the new folder.

    Nothing in it leads back to the project: no remote, no other branch, no shared file.
    """
    read_statuses(home, name)
    folder = make_folder(home, name, "clone")
    try:
        git(
            root, "clone", "-q", "-o", "origin", "--no-local", "--single-branch",
            "-b", "dev", ".", str(folder),
        )  # fmt: skip
        git(folder, "remote", "remove", "origin")
        add_roadmap(home, folder)
        # A link copied from the local roadmap could let the critic edit the
        # original. Inspect the copy, without following even a top-level link.
        for name in ROADMAP:
            path = folder / name
            if path.is_symlink():
                sys.exit(f"No clone: {name} is a link")
            if path.is_dir():
                for entry in walk(path):
                    if entry.is_symlink() or entry.name.casefold() == ".git":
                        sys.exit(f"No clone: {entry.relative_to(folder)} is a link or a repository")
    except BaseException:
        delete_folder(folder)
        raise
    return folder


def make_copy(root: Path, home: Path, name: str) -> Path:
    """Copy the last commit for a tool that only edits files, and return the new folder.

    `copy` has no .git, nothing git ignores but the roadmap, no live link and no folder of
    hooks. `given` says what git would have said. `base` is the commit, for make_patch.
    """
    read_statuses(home, name)
    dev = find_ref(root, "dev")
    if not dev:
        sys.exit("No branch dev: nothing to compare the feature with")
    head, dev = (git(root, "rev-parse", "--verify", f"{ref}^{{commit}}").strip() for ref in ("HEAD", dev))  # fmt: skip
    folder = make_folder(home, name, "copy")
    try:
        copy, given = folder / "copy", folder / "given"
        copy.mkdir()
        given.mkdir()
        (folder / "base").write_text(head)
        with git_apart(root, folder) as run:
            take_commit(run, head)
            run("checkout-index", "-a")
            changes = run("log", f"{dev}..{head}") + run("diff", WHOLE, f"{dev}...{head}")
            (given / "changes.diff").write_bytes(changes)
            # as text: a null character would hide a file from who reviews it
            left_out = run("diff", WHOLE, "--text", empty_tree(run), head, "--", *LEFT_OUT)
            (given / "left_out.diff").write_bytes(left_out)
        (given / "sheet_at_start.md").write_bytes(sheet_at_start(root, home, name))
        add_roadmap(home, copy)
        for path in walk(copy):
            if path.is_symlink() or path.name.casefold() in (*HOOKED, ".git"):
                sys.exit(f"No copy: it would hold {path.relative_to(copy)}, a link or a place for hooks")  # fmt: skip
    except BaseException:  # stopped by the user too: nothing half made stays
        delete_folder(folder)
        raise
    return folder


def make_patch(root: Path, folder: Path) -> str:
    """Write `patch` in a folder of make_copy, what changed in its copy; return a summary.

    The tool could write in that folder: nothing there is trusted, and git reads it from a
    repository made anew.
    """
    refused = f"Not a folder made by --copy: {folder}"
    copy, patch, base = folder / "copy", folder / "patch", folder / "base"
    if copy.is_symlink() or not copy.is_dir() or base.is_symlink() or not base.is_file():
        sys.exit(refused)
    # Read at most one byte past the longest hash, even if the tool replaced base.
    with base.open("rb") as file:
        value = file.read(65)
    if len(value) not in (40, 64) or not re.fullmatch(rb"[0-9a-f]+", value):
        sys.exit(refused)
    commit = value.decode("ascii")
    patch.unlink(missing_ok=True)  # an older one, or a link to a file of the user
    for path in walk(copy):
        if path.name.casefold() == ".git":
            sys.exit(f"No patch: the copy holds a repository, {path.relative_to(copy)}")
    with git_apart(root, folder) as run:
        before = take_commit(run, commit)
        run("add", "-A", "--", ".")
        after = run("write-tree").decode().strip()
        # Neither .gitignore nor base is trusted. Even a base replaced with a
        # pre-conversion commit must not bring the local roadmap into the patch.
        # Not left out of "add": git fails when it is told the name of an ignored file.
        wanted = (before, after, "--", ".", *(f":(exclude){name}" for name in ROADMAP))
        changes = run("diff-tree", WHOLE, "-p", "--binary", "--text", *wanted)
        summary = run("diff-tree", WHOLE, "--stat", "--text", *wanted).decode()
    patch.write_bytes(changes)
    return summary


def render_all(
    projects: list[dict[str, Any]],
    others: list[Any],
    broken: list[Any],
    harness: str = "claude",
) -> str:
    """Return the page that gathers projects, the last one worked on first.

    What has no row is a text, or a text and the folder that Paseo opens when it is pressed.
    """
    everything = {
        "lang": read_lang(),
        "harness": harness,
        "today": dt.date.today(),
        "projects": sorted(projects, key=lambda p: p["last"] or "", reverse=True),
        "others": others,
        "broken": broken,
    }
    return render(everything, "projects.html")


def write_all(folder: Path, harness: str = "claude") -> Path:
    """Write the page of every project of a folder, and the one that gathers them."""
    projects, broken = [], []
    pages = cache_folder()
    for path in sorted(folder.glob("*/roadmap.toml")):
        root = path.parent
        try:
            data, _ = build(root)
        except (tomllib.TOMLDecodeError, subprocess.CalledProcessError) as error:
            broken.append(f"{root.name}: {error}")
            continue
        page = render(data | {"index": True, "harness": harness})
        write_page(pages, root.name, page)
        projects.append(summarize(data) | {"page": f"{root.name}.html"})
    others = [
        path.parent.name
        for path in folder.glob("*/.git")
        if path.is_dir()  # not a worktree, whose roadmap is in the main folder
        if not (path.parent / "roadmap.toml").exists()
    ]
    for problem in broken:
        print(f"! {problem}", file=sys.stderr)
    index = render_all(projects, sorted(others), broken, harness)
    return write_page(pages, "index", index)


def run_apart(command: list[str], patience: float) -> tuple[int, str, str]:
    """Run a command, and stop it with all it started when it takes too long or says too much.

    What it says is read up to a limit, then left: its own memory is bounded, ours must be too.
    """
    late = threading.Event()
    with subprocess.Popen(
        command,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=os.environ | {"PYTHONIOENCODING": "utf-8:replace"},
        start_new_session=True,
    ) as process:
        if hasattr(resource, "prlimit"):  # Linux; elsewhere, only the time is limited
            with contextlib.suppress(OSError):  # it has already ended
                resource.prlimit(process.pid, resource.RLIMIT_DATA, (MEMORY, MEMORY))

        def stop() -> None:
            with contextlib.suppress(OSError):
                if os.name == "posix":
                    os.killpg(process.pid, signal.SIGKILL)  # the git it waits for too
                else:
                    process.kill()

        def expire() -> None:
            late.set()
            stop()

        def take(pipe: IO[bytes]) -> str:
            most = 4 * LONGEST  # bytes: a character has four at most
            content = pipe.read(most + 1)
            if len(content) > most:
                stop()
            return content.decode("utf-8", "replace")

        timer = threading.Timer(max(0.1, patience), expire)
        timer.start()
        try:
            with ThreadPoolExecutor(2) as readers:
                out, error = readers.map(take, (process.stdout, process.stderr))
            process.wait()
        finally:
            timer.cancel()
    if late.is_set():
        raise subprocess.TimeoutExpired(command, patience)
    return process.returncode, out, error


def read_apart(root: Path, patience: float) -> dict[str, Any] | None:
    """Return the summary of a project, read in a process of its own, or its error.

    None: git found no roadmap, neither there nor in the main folder.

    Anyone may have written it, and Paseo has it read without the user opening it: one that
    takes for ever, says too much or breaks what reads it must not take the others with it.
    """
    say = speak(read_lang())
    try:
        code, out, error = run_apart(
            [sys.executable, __file__, str(root), "--json"], patience
        )
        if len(out) + 5 * out.count("<") > LONGEST:  # the page writes it in six
            return {"error": say("too long to show here", "trop long pour s'afficher ici")}  # fmt: skip
        if code == 2:
            return None
        if code:
            last = (error.strip().splitlines() or ["?"])[-1]
            return {"error": last.removeprefix("roadmap.toml: ")[:500]}
        return json.loads(out)
    except subprocess.TimeoutExpired:
        return {"error": say("takes too long to read", "trop long à lire")}
    except (ValueError, RecursionError) as error:
        return {"error": str(error)}


def read_folders(folders: list[Path]) -> dict[Path, dict[str, Any] | None]:
    """Read the projects Paseo knows: a summary, an error, or None without a roadmap.

    A folder may be inside a project, and several may be in the same one: it is read once.
    """
    end = time.monotonic() + DEADLINE

    def find_root(folder: Path) -> Path:
        try:
            find = ["git", "-C", str(folder), "rev-parse", "--show-toplevel"]
            code, out, _ = run_apart(find, min(2, end - time.monotonic()))
        except (subprocess.TimeoutExpired, ValueError):
            return folder
        return folder if code else Path(out.rstrip("\n"))  # not in git, or gone

    with ThreadPoolExecutor(WORKERS) as pool:
        roots = dict(zip(folders, pool.map(find_root, folders), strict=True))
        left = set(roots.values())

        def read(root: Path) -> dict[str, Any] | None:
            # the time left is shared out: slow projects cannot use up that of the last ones
            rounds = math.ceil(len(left) / WORKERS)
            try:
                here = os.path.lexists(root / "roadmap.toml")
                if not here and not (root / ".git").is_file():
                    return None  # and not a worktree, whose roadmap is in the main folder
                share = (end - time.monotonic()) / rounds
                return read_apart(root, min(PATIENCE, share))
            except (OSError, ValueError) as error:
                return {"error": str(error)}
            finally:
                left.discard(root)

        distinct = list(dict.fromkeys(roots.values()))
        found = dict(zip(distinct, pool.map(read, distinct), strict=True))
    return {folder: found[root] for folder, root in roots.items()}


def read_badges(folders: list[Path]) -> dict[str, dict[str, Any] | None]:
    """Return what each workspace shows; one that cannot be read shows nothing."""
    return {
        str(folder): None if summary is None or "error" in summary else badge(summary)
        for folder, summary in read_folders(folders).items()
    }


def render_folders(folders: list[Path]) -> str:
    """Return the page of the projects Paseo knows, each one named by its folder."""
    projects, others, broken = [], [], []
    for folder, summary in read_folders(folders).items():
        if summary is None:
            others += [(folder.name, str(folder))] if folder.is_dir() else []
        elif "error" in summary:
            broken.append((f"{folder.name}: {summary['error']}", str(folder)))
        else:
            projects.append(summary | {"folder": str(folder)})
    return render_all(projects, sorted(others), broken)


def show(page: Path, quiet: bool) -> int:
    """Print where the page is and open it."""
    print(page)
    if not quiet:
        webbrowser.open(page.as_uri())
    return 0


def main() -> int:
    """Run the command line."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("project", nargs="?", default=".", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--progress", action="store_true", help="where things stand")
    mode.add_argument("--next", action="store_true", help="next command in autopilot")
    mode.add_argument("--save", metavar="MESSAGE", help="save the roadmap in its history")  # fmt: skip
    mode.add_argument("--since", metavar="SAVE", help="what changed in the roadmap since a save")  # fmt: skip
    mode.add_argument("--put-back", nargs="+", metavar=("SAVE", "FILE"), help="files of the roadmap as they were in a save")  # fmt: skip
    mode.add_argument("--at-start", metavar="FEATURE", help="its sheet as it was when it was started")  # fmt: skip
    mode.add_argument("--folder", nargs="+", metavar=("FEATURE", "KIND"), help="make a folder for a feature, or list its own")  # fmt: skip
    mode.add_argument("--clean", metavar="FEATURE", help="delete the folders of a delivered feature")  # fmt: skip
    mode.add_argument("--clone", metavar="FEATURE", help="copy dev and its history for a critic")  # fmt: skip
    mode.add_argument("--copy", metavar="FEATURE", help="copy the last commit for another tool")  # fmt: skip
    mode.add_argument("--patch", metavar="FOLDER", type=Path, help="what that tool changed in its copy")  # fmt: skip
    mode.add_argument("--list", action="store_true", help="print the feature ids")
    mode.add_argument("--check", action="store_true", help="only report problems")
    mode.add_argument("--hook", action="store_true", help="install the git rules")
    mode.add_argument("--json", action="store_true", help="print a summary as JSON")
    mode.add_argument("--all", action="store_true", help="all projects of a folder")
    mode.add_argument("--stdout", action="store_true", help="print the page")
    mode.add_argument("--convert", action="store_true", help="take a committed roadmap out of git")  # fmt: skip
    parser.add_argument("--harness", choices=HARNESSES, default="claude", help="the tool that runs this")  # fmt: skip
    parser.add_argument("--no-open", action="store_true", help="write, do not open")
    parser.add_argument("--folders", nargs="*", type=Path, help="for Paseo: these projects, with --json or --stdout")  # fmt: skip
    mode.add_argument("--lang", choices=("en", "fr"), help="set your language")
    mode.add_argument("--theme", choices=THEMES, help="set the look of the pages")
    mode.add_argument("--session", nargs="?", const="start", choices=("start", "compact"), help="for the plugin's hook")  # fmt: skip
    mode.add_argument("--autopilot", choices=("on", "off"), help="on this machine")
    args = parser.parse_args()
    if args.save is not None and not args.save.strip():
        parser.error("--save needs a message")
    save, *files = args.put_back or [args.since]
    if save is not None and not re.fullmatch(r"[0-9a-f]{4,64}", save):
        parser.error("--since and --put-back need what --save printed")
    if args.put_back and not files:
        parser.error("--put-back needs the files to put back")
    feature, *kind = args.folder or [None]
    if len(kind) > 1 or not all(re.fullmatch(KIND, word) for word in kind):
        parser.error("--folder needs a feature, then one short word: brief, tmp, s1, r2")

    for name in ("lang", "theme", "autopilot"):
        choice = getattr(args, name)
        if choice:
            setting(name).parent.mkdir(parents=True, exist_ok=True)
            setting(name).write_text(choice + "\n", encoding="utf-8")
            print(setting(name))
            return 0

    if args.folders is not None:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        if args.json:
            json.dump(read_badges(args.folders), sys.stdout, ensure_ascii=False)
        elif args.stdout:
            sys.stdout.write(render_folders(args.folders))
        else:
            parser.error("--folders needs --json or --stdout")
        return 0
    if args.session:
        folder = args.project
        if args.harness == "antigravity":
            folder = read_workspace(sys.stdin.buffer)
        if folder:
            start_session(folder, args.session == "compact", args.harness)
        return 0
    if args.all:
        folder = args.project.resolve()
        if (folder / ".git").exists():  # run from a project: its neighbours
            folder = folder.parent
        return show(write_all(folder, args.harness), args.no_open)
    root = git_path(args.project, "--show-toplevel")
    if args.convert:
        return convert(root, speak(read_lang()))
    home = roadmap_folder(root)
    # --json and --stdout: Paseo looks at every project, which writes nothing there
    if not (args.json or args.stdout):
        # always a save there: without one, what is on the disk cannot be compared
        saved, told = save_roadmap(home, f"compared with {save}" if save else args.save)
        for text in told:
            print(f"! {speak(read_lang())(*text)}", file=sys.stderr)
    if not (home / "roadmap.toml").exists():
        if (saves_folder(home) / "HEAD").exists():
            if args.json or args.stdout:  # otherwise we already said why recovery failed
                print(speak(read_lang())(
                    f"roadmap.toml is gone from {home}, not its history: azimut.py --check puts it back",
                    f"roadmap.toml a disparu de {home}, pas son historique : azimut.py --check le remet",
                ), file=sys.stderr)  # fmt: skip
            return 1
        print(f"No roadmap.toml in {home}", file=sys.stderr)
        if taken := last_committed(home):
            print(speak(read_lang())(
                f"It is kept on the disk where this project was converted. Here, its last version committed, maybe an old one, comes back with: {taken}",
                f"Elle est gardée sur le disque où ce projet a été converti. Ici, sa dernière version commitée, peut-être ancienne, revient avec : {taken}",
            ), file=sys.stderr)  # fmt: skip
        return 2
    if args.save is not None:
        if saved:
            print(saved)
        return 0 if saved else 1
    if save:
        if not saved:
            return 1
        if files:
            git_saves(home, "restore", f"--source={save}", "--staged", "--worktree", "--", *files)  # fmt: skip
            # A checkout can erase these files before the next call. Recovery reads
            # HEAD, which would otherwise still contain the changes we just undid.
            git_saves(home, "commit", "-q", "--allow-empty", "-m", f"put back from {save}")
        else:
            changes = git_saves(home, "diff", save, saved)
            sys.stdout.buffer.write(os.fsencode(changes))
        return 0
    if args.hook:
        return install_hook(root, speak(read_lang()))
    try:
        if feature is not None:
            read_statuses(home, feature)
            if kind:
                if GUARDED.fullmatch(kind[0]):
                    # The cache itself may be redirected into a writable tree.
                    cache = Path(os.path.realpath(copies_folder(kind[0])))
                    if is_open(cache, root):
                        sys.exit(f"No folder {kind[0]!r}, the sandbox could write in {cache}")
                print(make_folder(home, feature, *kind))
            else:
                for folder in find_folders().get(folder_key(roadmap_git(home), feature), []):
                    if can_trust(folder, root):
                        print(folder)
                    else:  # --clean deletes it all the same
                        print(f"Left out, a tool could write there: {folder}", file=sys.stderr)
            return 0
        if args.clean is not None:
            return clean(home, args.clean)
        if args.clone is not None:
            print(make_clone(root, home, args.clone))
            return 0
        if args.copy is not None or args.patch is not None or args.at_start is not None:
            # an object that is missing is not fetched: a project says how, a command included
            # (a name nobody can guess: an empty one is still a protocol, "::x")
            os.environ["GIT_ALLOW_PROTOCOL"] = secrets.token_hex(16)
        if args.copy is not None:
            print(make_copy(root, home, args.copy))
            return 0
        if args.at_start is not None:
            sheet = sheet_at_start(root, home, args.at_start)
            sys.stdout.buffer.write(sheet)
            if not sheet:
                print(f'No sheet saved by --save "start {args.at_start}"', file=sys.stderr)
            return 0 if sheet else 1
        if args.patch is not None:
            print(make_patch(root, args.patch.resolve()), end="")
            return 0
    except OSError as error:  # a full disk, a folder that cannot be read
        sys.exit(str(error))
    data, problems = build(root, whole=not args.json, harness=args.harness)
    if args.list:
        for feature in data["features"]:
            print(f"{feature['id']:24} {feature['status']:8} {feature['title']}")
        return 0
    if args.progress:
        print(progress(summarize(data), speak(data["lang"]), args.harness))
        return 0
    if args.next:
        say = speak(data["lang"])
        nothing = say("Nothing left that can move without you", "Plus rien ne peut avancer sans toi")  # fmt: skip
        summary = summarize(data)
        following = upcoming(summary)
        if is_draft(summary):
            nothing += f". Architecture, {tell_draft(summary['architecture'], say)}"
        print(typed(following, args.harness) if following else nothing)
        return 0
    if args.json:
        summary = summarize(data)
        for told in (summary, *summary["features"]):
            told["command"] = told["command"] and typed(told["command"], args.harness)
        json.dump(finite(summary), sys.stdout, ensure_ascii=False, default=str)
        return 0
    for problem in problems:
        print(f"! {problem}", file=sys.stderr)
    if args.check:
        # not a mistake: a project that has not chosen yet works as before
        for choice in summarize(data)["pending"]:
            label = speak(data["lang"])("New in Azimut:", "Nouveau dans Azimut :")
            settle = typed("/azimut choices", args.harness)
            print(f"{label} {choice['title']} ({settle})")
        return 1 if problems else 0
    data["harness"] = args.harness
    if args.stdout:
        sys.stdout.write(render(data))
        return 0
    pages = cache_folder()
    data["index"] = (pages / "index.html").exists()
    return show(write_page(pages, root.name, render(data)), args.no_open)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except tomllib.TOMLDecodeError as error:
        sys.exit(f"roadmap.toml: {error}")
    except subprocess.CalledProcessError as error:
        sys.exit(os.fsdecode(error.stderr).strip())
