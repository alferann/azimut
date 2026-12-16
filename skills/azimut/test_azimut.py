"""Self-check on throwaway repositories: python3 test_azimut.py"""

import json
import os
import subprocess
import tempfile
from pathlib import Path

from azimut import (
    build,
    install_hook,
    progress,
    read_lang,
    render,
    setting,
    speak,
    suggest,
    summarize,
    write_all,
)

ROADMAP = """
project = "demo"
[[area]]
id = "journal"
title = "Journal"
[[feature]]
id = "agenda"
title = "Agenda"
area = "journal"
status = "done"
delivered = 2026-01-02
scopes = ["01", "01-*"]
[[feature]]
id = "couleurs"
title = "Couleurs"
area = "journal"
status = "planned"
parent = "agenda"
[[feature]]
id = "perdue"
title = "Perdue"
status = "idea"
parent = "absente"
"""


class Repo:
    """A repository in a temporary folder."""

    def __init__(self, folder: str) -> None:
        self.root = Path(folder)
        self.git("init", "-b", "main")

    def git(self, *args: str) -> bool:
        """Run git and tell whether it succeeded."""
        identity = ["-c", "user.name=t", "-c", "user.email=t@t"]
        command = ["git", *identity, *args]
        return not subprocess.run(
            command, check=False, cwd=self.root, capture_output=True
        ).returncode

    def commit(self, subject: str) -> bool:
        """Create an empty commit."""
        return self.git("commit", "--allow-empty", "-m", subject)


def check_page(repo: Repo) -> None:
    """The page data follows roadmap.toml, the sheets and git."""
    (repo.root / "dev").mkdir()  # a folder named like the branch must not matter
    (repo.root / "dev" / "a.txt").write_text("un\ndeux\n")
    repo.git("add", ".")
    repo.commit("feat(01-02): legacy scope")
    repo.git("tag", "-a", "v1.0", "-m", "Premier pas", "-m", "Tout marche.")
    repo.git("checkout", "-b", "dev")
    repo.commit("fix(agenda): </script> after delivery")
    repo.commit("feat(inconnu): nowhere")
    repo.git("branch", "feature/couleurs_rendu")
    (repo.root / "roadmap.toml").write_text(ROADMAP)
    sheets = repo.root / "roadmap"
    sheets.mkdir()
    (sheets / "agenda.md").write_text(
        "## À décider\n- a\n- b\n\n## Étapes\n- [x] une\n- [ ] deux\n"
    )
    (sheets / "agenda.png").write_bytes(b"x")
    (sheets / "agenda__vue_mois.png").write_bytes(b"x")
    (sheets / "agenda_autre.png").write_bytes(b"x")

    data, problems = build(repo.root)
    agenda, colours, lost = data["features"]
    assert [c["production"] for c in agenda["commits"]] == [True, False]
    assert agenda["steps"] == [1, 2] and agenda["next"] == "deux"
    assert agenda["open"] == 2 and not agenda["ready"]
    assert [p["caption"] for p in agenda["pictures"]] == ["", "vue mois"]
    assert data["releases"][0]["tag"] == "v1.0"
    assert data["releases"][0]["note"] == "Premier pas\nTout marche."
    assert data["releases"][0]["lines"] == [2, 0]
    assert data["releases"][0]["shas"] == [agenda["commits"][0]["sha"]]
    assert colours["branches"] == ["feature/couleurs_rendu"]
    assert lost["parent"] is None and lost["area"] == "journal"
    for expected in (
        "git rules hook missing",
        "agenda: done with 1 unticked step",
        "couleurs: work started",
        "perdue: area missing",
        "perdue: parent absente unknown",
        "commits outside the roadmap, scopes: inconnu",
    ):
        assert any(p.startswith(expected) for p in problems), (expected, problems)
    assert len(problems) == 6, problems
    assert render(data).count("</script>") == 1
    summary = json.loads(json.dumps(summarize(data), default=str))
    assert summary["to_release"] == 1 and summary["version"] == "v1.0"
    text = progress(summary, speak("en"))
    assert "demo · 1/2 delivered · branch dev" in text and "couleurs" in text
    assert text.endswith("Next command: /azimut-discuss couleurs")
    colour = summary["features"][1]
    colour["ready"] = True
    assert suggest(summary) == "/azimut start couleurs"
    colour |= {"status": "active", "steps": [2, 2]}
    assert suggest(summary) == "/azimut deliver couleurs"
    colour["status"] = "done"
    assert suggest(summary) == "/azimut release <x.y>"
    setting().parent.mkdir(parents=True)
    setting().write_text("fr\n")
    assert any(p.startswith("agenda : livrée avec 1") for p in build(repo.root)[1])
    setting().unlink()
    os.environ["LC_ALL"] = "fr_FR.UTF-8"
    assert read_lang() == "fr"
    os.environ["LC_ALL"] = "C"


def check_rules(repo: Repo) -> None:
    """The hook refuses what --check would report later."""
    (repo.root / "roadmap.toml").write_text(ROADMAP)
    repo.git("add", ".")
    repo.commit("chore: start")
    repo.git("checkout", "-b", "dev")
    repo.commit("fix(agenda): straight on dev before the rules")
    assert install_hook(repo.root, speak("en")) == 0
    assert not repo.commit("feat(agenda): straight on dev")
    assert not repo.commit("docs(agenda): straight on dev")
    assert repo.commit("docs(roadmap): add an idea")
    repo.git("checkout", "-b", "feature/agenda")
    assert not repo.commit("work in progress")
    assert not repo.commit("feat(nowhere): unknown feature")
    assert not repo.commit("feat: no feature")
    assert repo.commit("feat(agenda): on its branch")
    repo.git("checkout", "dev")
    assert repo.git(
        "merge", "--no-ff", "-m", "chore: merge feature/agenda", "feature/agenda"
    )
    repo.git("branch", "feature/couleurs")
    problems = build(repo.root)[1]
    assert "branch feature/agenda merged into dev, to delete" in problems
    assert not any("branch feature/couleurs" in p for p in problems)
    assert not any("hook" in p for p in problems)
    assert sum("directly on dev" in p for p in problems) == 1
    repo.git("checkout", "-b", "release/1.0")
    assert not repo.commit("feat(agenda): too late")
    assert repo.commit("fix(agenda): last fix")


def check_foreign_hook(repo: Repo) -> None:
    """Someone else's hook is never overwritten."""
    hook = repo.root / ".git" / "hooks" / "commit-msg"
    hook.parent.mkdir(exist_ok=True)
    hook.write_text("#!/bin/sh\n")
    assert install_hook(repo.root, speak("en")) == 1
    assert hook.read_text() == "#!/bin/sh\n"
    hook.unlink()
    repo.git("config", "core.hooksPath", "elsewhere")
    assert install_hook(repo.root, speak("en")) == 1


def check_all(repo: Repo) -> None:
    """The page of all projects survives one that cannot be read."""
    for name, text in (("good", ROADMAP), ("bad", "not toml"), ("other", "")):
        project = repo.root / name
        project.mkdir()
        Repo(str(project)).commit("chore: start")
        if text:
            (project / "roadmap.toml").write_text(text)
    os.environ["XDG_CACHE_HOME"] = str(repo.root / "cache")
    page = write_all(repo.root).read_text()
    assert '"page": "good.html"' in page and '"others": ["other"]' in page
    assert '"broken": ["bad:' in page
    assert (repo.root / "cache" / "azimut" / "good.html").exists()


if __name__ == "__main__":
    for check in (check_page, check_rules, check_foreign_hook, check_all):
        with tempfile.TemporaryDirectory() as temporary:
            # neither the language nor the settings of whoever runs the tests
            os.environ |= {
                "LC_ALL": "C",
                "XDG_CONFIG_HOME": f"{temporary}/.git/config_home",
            }
            check(Repo(temporary))
    print("ok")
