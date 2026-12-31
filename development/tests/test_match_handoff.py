"""Finding a project's handoff once its address or folder has changed (decision 0119): facts.py's
missing-handoff topic, another PC's handoff that this PC shares, and match_handoff.py, the handoff
skill's own, which says what each match is.

The tests never reach GitHub. Those of match_handoff.py run its code in this process, from a
sandbox's generated copy, with gh faked; others run it as a process, alone and through the skill's
first command, whose prepare.py runs it, with no gh in PATH. Each test finds the sandbox's dev-home
as the first one did.
"""

import importlib.util
import json
import os
import re
import shutil
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from helpers import (
    Run,
    Sandbox,
    git,
    handoff_facts_options,
    new_repo,
    run_command,
    sandbox_for,
    shared_module,
    skill_command,
    write_text,
)

pytestmark = pytest.mark.xdist_group("match-handoff")

TOOL = "handoffs/github/you/tool"
OLD = "handoffs/github/you/old-name"
OTHER_PC = "handoffs/pcs/home-pc"


@pytest.fixture(scope="module")
def sandbox(request: pytest.FixtureRequest) -> Iterator[Sandbox]:
    yield from sandbox_for(request, "match-handoff")


@pytest.fixture
def box(sandbox: Sandbox) -> Iterator[Sandbox]:
    """The sandbox, whose dev-home goes back afterwards to how the test found it."""
    content = str(sandbox.content)
    (before,) = git("-C", content, "rev-parse", "HEAD")
    yield sandbox
    git("-C", content, "reset", "--quiet", "--hard", before)
    git("-C", content, "clean", "--quiet", "-fd")


@pytest.fixture
def repo(box: Sandbox) -> Path:
    """A clone of you/tool on GitHub, with one commit, in a folder of its own for each test."""
    number = len(list(box.root.glob("clone *")))
    return new_repo(box, f"clone {number}", origin="https://github.com/You/Tool.git")


def head(repo: Path) -> str:
    return git("-C", str(repo), "rev-parse", "--short=7", "HEAD")[0]


def handoff(commit: str = "", items: str = "") -> str:
    state = f" Up to date with `{commit}`." if commit else ""
    return f"# A handoff\n\n**State as of 2030-01-05.**{state}\n\n## To do\n\n{items}"


def commit_files(box: Sandbox, files: dict[str, str]) -> None:
    for relative, text in files.items():
        write_text(box.content / relative, text)
    git("-C", str(box.content), "add", "--", *files)
    git("-C", str(box.content), "commit", "--quiet", "-m", "test: files")


def move_in_git(box: Sandbox, old: str, new: str) -> None:
    (box.content / new).parent.mkdir(parents=True, exist_ok=True)
    git("-C", str(box.content), "mv", old, new)
    git("-C", str(box.content), "commit", "--quiet", "-m", "test: move")


def facts(box: Sandbox, project: Path, *topics: str) -> Run:
    result = run_command(box, " ".join([*handoff_facts_options(box), *topics]), cwd=project)
    assert result.code == 0, str(result)
    return result


def missing(box: Sandbox, project: Path) -> list[str]:
    return facts(box, project, "missing-handoff").lines


def folder_place(box: Sandbox, folder: Path) -> str:
    """Where the handoff of a folder on this PC goes."""
    return Path(facts(box, folder, "handoff").facts["handoff"]).parent.as_posix()


def plain_folder(box: Sandbox, name: str) -> Path:
    folder = box.root / name
    folder.mkdir(exist_ok=True)
    return folder


def project_json(**data: Any) -> str:
    return json.dumps(data, indent=2) + "\n"


def on_github(repo_id: str) -> str:
    return project_json(repo={"host": "github.com", "id": repo_id})


# facts.py's topic


def test_a_project_with_a_handoff_gets_no_missing_line(box: Sandbox, repo: Path) -> None:
    commit_files(box, {f"{TOOL}/HANDOFF.md": handoff(), f"{OLD}/HANDOFF.md": handoff(head(repo))})
    assert missing(box, repo) == []


def test_a_new_project_matches_nothing(box: Sandbox, repo: Path) -> None:
    # A commit the repo lacks, and a word and a number that only look like one.
    commit_files(
        box,
        {
            f"{OLD}/HANDOFF.md": handoff("3f9c2ab"),
            "handoffs/github/a/a/HANDOFF.md": handoff("deadbee"),
            "handoffs/github/a/b/HANDOFF.md": handoff("20300105"),
            f"{OTHER_PC}/{repo.name}-0123abcd/HANDOFF.md": handoff(),
        },
    )
    assert missing(box, repo) == ["missing: no match"], "a repo never matches by its folder's name"


def test_history_says_where_a_handoff_went_through_each_move(box: Sandbox, repo: Path) -> None:
    commit_files(box, {f"{TOOL}/HANDOFF.md": handoff(items="- One.\n"), f"{TOOL}/one.md": "# 1\n"})
    move_in_git(box, TOOL, "handoffs/github/you/été [1]")
    move_in_git(box, "handoffs/github/you/été [1]", OLD)
    # A later delete that the [1] would match, read as a pattern.
    commit_files(box, {"handoffs/github/you/été 1/HANDOFF.md": handoff()})
    git("-C", str(box.content), "rm", "--quiet", "-r", "handoffs/github/you/été 1")
    git("-C", str(box.content), "commit", "--quiet", "-m", "test: delete")
    assert missing(box, repo) == ["missing: 1 match"]


def test_a_commit_that_happens_to_be_all_digits_matches(
    box: Sandbox, repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # About 1 in 27 short hashes has no letter.
    module = load(box, "skills/_shared/scripts/facts.py")
    commit_files(box, {f"{OLD}/HANDOFF.md": handoff("1234567")})
    asked: list[str] = []

    def git_says(*args: str, stdin: str = "", cwd: str | None = None) -> Any:
        asked.append(stdin)
        return module.GitResult(0, [f"{'1234567' + '0' * 33} commit 200"], "")

    monkeypatch.setattr(module, "run_git", git_says)
    assert module.folders_with_a_commit([OLD]) == [OLD]
    assert asked == ["1234567^{commit}\n"]


def test_a_handoff_that_was_deleted_matches_nothing(box: Sandbox, repo: Path) -> None:
    # Even when an earlier one there had moved.
    commit_files(box, {f"{TOOL}/HANDOFF.md": handoff()})
    move_in_git(box, TOOL, OLD)
    commit_files(box, {f"{TOOL}/HANDOFF.md": handoff()})
    git("-C", str(box.content), "rm", "--quiet", "-r", TOOL)
    git("-C", str(box.content), "commit", "--quiet", "-m", "test: delete")
    assert missing(box, repo) == ["missing: no match"]


def test_a_repo_just_published_matches_its_folders_handoff(box: Sandbox, repo: Path) -> None:
    git("-C", str(repo), "remote", "remove", "origin")
    place = folder_place(box, repo)
    commit_files(box, {f"{place}/HANDOFF.md": handoff()})
    git("-C", str(repo), "remote", "add", "origin", "https://github.com/you/tool")
    assert missing(box, repo) == ["missing: 1 match"]


def test_each_handoff_that_names_a_commit_the_repo_has_matches(box: Sandbox, repo: Path) -> None:
    named = handoff(head(repo))
    commit_files(
        box,
        {
            f"{OLD}/HANDOFF.md": named,
            "handoffs/gitlab/team/app/HANDOFF.md": named,
            # Only the State line's commit counts.
            "handoffs/github/a/a/HANDOFF.md": handoff(items=f"- See `{head(repo)}`.\n"),
        },
    )
    assert missing(box, repo) == ["missing: 2 matches"]


def test_a_folder_matches_another_pcs_of_the_same_name(box: Sandbox) -> None:
    folder = plain_folder(box, "My Notes")
    commit_files(
        box,
        {
            f"{OTHER_PC}/my notes-0123abcd/HANDOFF.md": handoff(),
            # The recorded folder's name counts, not the handoff's own, which may be cut.
            f"{OTHER_PC}/my no-1123abcd/HANDOFF.md": handoff(),
            f"{OTHER_PC}/my no-1123abcd/project.json": project_json(folder="~/x/My Notes"),
            f"{OTHER_PC}/other-2123abcd/HANDOFF.md": handoff(),
            "handoffs/github/you/my notes/HANDOFF.md": handoff(),
        },
    )
    assert missing(box, folder) == ["missing: 2 matches"]


# Another PC's handoff that this PC shares


def test_a_shared_handoff_is_the_folders_and_is_followed_when_it_moves(box: Sandbox) -> None:
    folder = plain_folder(box, "Shared notes")
    own = folder_place(box, folder)
    target = f"{OTHER_PC}/shared notes-0123abcd"
    pointer = project_json(folder="~/Shared notes", sharedHandoff=f"{target}/")
    commit_files(box, {f"{target}/HANDOFF.md": handoff(), f"{own}/project.json": pointer})
    result = facts(box, folder, "handoff", "missing-handoff")
    assert result.facts["handoff"] == f"{target}/HANDOFF.md", str(result)
    assert result.facts["name"] == "home-pc/shared notes-0123abcd", str(result)
    assert "missing" not in result.facts, str(result)
    moved = "handoffs/pcs/desk/shared notes-0123abcd"
    move_in_git(box, target, moved)
    assert facts(box, folder, "handoff").facts["handoff"] == f"{moved}/HANDOFF.md"


@pytest.mark.parametrize(
    "named",
    [
        "handoffs/pcs/home-pc/gone-0123abcd",
        "handoffs/github/you/old-name",
        "handoffs/pcs/../../knowledge",
        "",
        7,
    ],
)
def test_a_shared_handoff_that_isnt_one_leaves_the_folder_its_own(
    box: Sandbox, named: object
) -> None:
    folder = plain_folder(box, "Lost notes")
    own = folder_place(box, folder)
    commit_files(
        box,
        {
            f"{OLD}/HANDOFF.md": handoff(),
            f"{own}/project.json": project_json(sharedHandoff=named),
        },
    )
    result = facts(box, folder, "handoff", "missing-handoff")
    assert result.facts["handoff"] == f"{own}/HANDOFF.md", str(result)
    assert result.facts["missing"] == "no match", str(result)


def test_both_copies_write_a_folder_the_same(box: Sandbox) -> None:
    written = shared_module(box, "projects").written_folder
    module = load(box, "skills/_shared/scripts/facts.py")
    home = Path.home()
    folders = [home, home / "Notes", home / "A b" / "c", box.root, Path(f"{home}-other")]
    for folder in folders:
        assert module.from_home(str(folder)) == written(os.path.realpath(folder), home), folder


# match_handoff.py


def load(box: Sandbox, relative: str) -> ModuleType:
    """One of the sandbox's generated scripts, whose paths setup has filled in."""
    path = box.generated / relative
    spec = importlib.util.spec_from_file_location(f"{path.stem}_{box.root.name[-8:]}", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class GitHub:
    """GitHub, by gh api graphql: each repo's ID and its name now, by each name it answers to. A
    query that could change anything fails the test."""

    def __init__(self) -> None:
        self.repos: dict[str, tuple[str, str]] = {}
        # Each old ID it still finds a repo by, with the repo's new one, which its answers have.
        self.old_ids: dict[str, str] = {}
        self.queries: list[str] = []
        self.failure: tuple[int, str, str] | None = None
        self.module: Any = None

    def add(self, repo_id: str, now: str, *old: str) -> None:
        for name in (now, *old):
            self.repos[name.lower()] = (repo_id, now)

    def __call__(self, gh: str, text: str) -> Any:
        if not text.startswith("query {") or re.search(r"\bmutation\b", text):
            pytest.fail(f"a query that could change GitHub: {text}")
        self.queries.append(text)
        if self.failure is not None:
            return self.module.GhResult(*self.failure)
        data: dict[str, Any] = {}
        errors = []
        for alias, owner, name in re.findall(
            r'(\w+): repository\(owner: "([^"]*)", name: "([^"]*)"\)', text
        ):
            known = self.repos.get(f"{owner}/{name}".lower())
            data[alias] = {"id": known[0], "nameWithOwner": known[1]} if known else None
            if not known:
                errors.append({"path": [alias], "message": "Could not resolve to a Repository"})
        for alias, repo_id in re.findall(r'(\w+): node\(id: "([^"]*)"\)', text):
            wanted = self.old_ids.get(repo_id, repo_id)
            now = next((now for found, now in self.repos.values() if found == wanted), None)
            data[alias] = {"id": wanted, "nameWithOwner": now} if now else None
        answer = {"data": data, "errors": errors} if errors else {"data": data}
        return self.module.GhResult(1 if errors else 0, json.dumps(answer), "")


@pytest.fixture
def github() -> GitHub:
    return GitHub()


def match(
    box: Sandbox,
    project: Path,
    github: GitHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> list[str]:
    """match_handoff.py's lines in the project's folder, with gh faked."""
    module = load(box, "skills/handoff/match_handoff.py")
    issues = load(box, "skills/handoff/issue_status.py")
    github.module = issues
    monkeypatch.setattr(issues, "run_gh", github)
    monkeypatch.setattr(issues, "find_gh", lambda facts: "gh")
    monkeypatch.setattr(module, "load_issue_status", lambda: issues)
    monkeypatch.chdir(project)
    capsys.readouterr()
    assert module.main() == 0
    return capsys.readouterr().out.splitlines()


def words_to_run(line: str) -> list[str]:
    """What a line says to run place_handoff.py with, in order."""
    return re.findall(r"`((?:create|move|move-to|renew|share|unshare|delete)\b[^`]*)`", line)


def test_a_renamed_repos_handoff_is_offered_a_move(
    box: Sandbox,
    repo: Path,
    github: GitHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Its ID is saved, though a new repo has its old name.
    commit_files(
        box, {f"{OLD}/HANDOFF.md": handoff(head(repo)), f"{OLD}/project.json": on_github("R_tool")}
    )
    github.add("R_tool", "You/Tool")
    github.add("R_new", "You/Old-Name")
    (line,) = match(box, repo, github, monkeypatch, capsys)
    assert line.startswith(f"SAME      {OLD}/HANDOFF.md is this repo's"), line
    assert words_to_run(line) == [f'move "{OLD}/HANDOFF.md"'], line
    assert "On a no, use it where it is this time" in line, line
    assert len(github.queries) == 1, "one request for them all"


def test_an_id_saved_in_githubs_old_format_is_still_the_same_repos(
    box: Sandbox,
    repo: Path,
    github: GitHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    saved = on_github("MDEwOlJlcG8x")
    github.add("R_tool", "You/Tool")
    github.old_ids = {"MDEwOlJlcG8x": "R_tool"}
    commit_files(box, {f"{OLD}/HANDOFF.md": handoff(head(repo)), f"{OLD}/project.json": saved})
    (line,) = match(box, repo, github, monkeypatch, capsys)
    assert line.startswith("SAME "), line
    commit_files(box, {f"{TOOL}/HANDOFF.md": handoff("3f9c2ab"), f"{TOOL}/project.json": saved})
    (line,) = match(box, repo, github, monkeypatch, capsys)
    assert line.startswith("BEHIND "), line


def test_an_id_that_isnt_saved_is_looked_up_by_the_handoffs_address(
    box: Sandbox,
    repo: Path,
    github: GitHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    commit_files(box, {f"{OLD}/HANDOFF.md": handoff(head(repo))})
    github.add("R_tool", "You/Tool", "you/old-name")
    (line,) = match(box, repo, github, monkeypatch, capsys)
    assert line.startswith("SAME "), line


@pytest.mark.parametrize(
    ("origin", "new"),
    [
        ("https://github.com/You/Tool.git", "https://github.com/You/Toolbox.git"),
        ("git@github.com:you/tool.git", "git@github.com:You/Toolbox.git"),
        ("ssh://git@github.com/You/Tool", "ssh://git@github.com/You/Toolbox"),
    ],
)
def test_a_clone_with_the_old_address_is_offered_the_new_one_and_no_move(
    box: Sandbox,
    repo: Path,
    github: GitHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    origin: str,
    new: str,
) -> None:
    # Another PC has moved the handoff to the repo's new name.
    git("-C", str(repo), "remote", "set-url", "origin", origin)
    commit_files(box, {f"{TOOL}/HANDOFF.md": handoff(), f"{TOOL}/project.json": on_github("R_t")})
    move_in_git(box, TOOL, "handoffs/github/you/toolbox")
    github.add("R_t", "You/Toolbox", "you/tool")
    (line,) = match(box, repo, github, monkeypatch, capsys)
    assert line.startswith("ADDRESS   This repo is You/Toolbox on GitHub now"), line
    assert f"`git remote set-url origin {new}`" in line, line
    assert words_to_run(line) == [], "nothing moves back"


@pytest.mark.parametrize(
    "origin",
    ["https://you:s3cret@github.com/You/Tool.git", "https://s3cret@github.com/You/Tool.git"],
)
def test_a_sign_in_in_the_origin_is_never_printed(
    box: Sandbox,
    repo: Path,
    github: GitHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    origin: str,
) -> None:
    git("-C", str(repo), "remote", "set-url", "origin", origin)
    commit_files(box, {f"{TOOL}/HANDOFF.md": handoff(), f"{TOOL}/project.json": on_github("R_t")})
    move_in_git(box, TOOL, "handoffs/github/you/toolbox")
    github.add("R_t", "You/Toolbox", "you/tool")
    (line,) = match(box, repo, github, monkeypatch, capsys)
    assert line.startswith("ADDRESS ") and "s3cret" not in line, line
    assert "You/Toolbox goes in place of you/tool" in line, line


def test_a_repo_that_shares_history_with_another_isnt_offered_its_handoff(
    box: Sandbox,
    repo: Path,
    github: GitHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    commit_files(
        box, {f"{OLD}/HANDOFF.md": handoff(head(repo)), f"{OLD}/project.json": on_github("R_up")}
    )
    github.add("R_fork", "You/Tool")
    (line,) = match(box, repo, github, monkeypatch, capsys)
    assert line.startswith("NONE      No other handoff is this project's."), line


def test_when_github_cant_be_asked_a_match_is_only_a_clue(
    box: Sandbox,
    repo: Path,
    github: GitHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    commit_files(
        box, {f"{OLD}/HANDOFF.md": handoff(head(repo)), f"{OLD}/project.json": on_github("R_tool")}
    )
    github.failure = (1, "", "error connecting to api.github.com")
    lines = match(box, repo, github, monkeypatch, capsys)
    assert lines[0].startswith("UNKNOWN   GitHub couldn't be asked about this repo (gh failed: "), (
        lines
    )
    assert lines[1].startswith(f"CLUE      {OLD}/HANDOFF.md may be this project's: "), lines
    assert "as a fork's can too" in lines[1], lines
    assert words_to_run(lines[-1]) == [f'move "{OLD}/HANDOFF.md"'], lines


def test_on_another_host_a_commit_is_only_a_clue_and_github_is_never_asked(
    box: Sandbox,
    repo: Path,
    github: GitHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    git("-C", str(repo), "remote", "set-url", "origin", "https://gitlab.com/team/new-name.git")
    old = "handoffs/gitlab/team/old-name"
    commit_files(box, {f"{old}/HANDOFF.md": handoff(head(repo))})
    lines = match(box, repo, github, monkeypatch, capsys)
    assert lines[0].startswith(f"CLUE      {old}/HANDOFF.md"), lines
    assert words_to_run(lines[-1]) == [f'move "{old}/HANDOFF.md"'], lines
    assert github.queries == []


def test_another_pcs_folder_of_the_same_name_shows_what_helps_to_tell(
    box: Sandbox,
    github: GitHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    folder = plain_folder(box, "Trips")
    write_text(folder / "plans" / "spring.md", "# Spring\n")
    place = f"{OTHER_PC}/trips-0123abcd"
    items = (
        "- Sort the travel notes in `plans/spring.md` before the long trip that starts in May.\n"
        "- Export `plans/autumn.md`, `README.md`, and `C:/x/y.md`.\n"
        "- Three.\n- Four.\n"
    )
    commit_files(
        box,
        {
            f"{place}/HANDOFF.md": handoff(items=items),
            f"{place}/project.json": project_json(folder="~/Documents/Trips"),
        },
    )
    lines = match(box, folder, github, monkeypatch, capsys)
    here = load(box, "skills/_shared/scripts/facts.py").from_home(str(folder))
    assert lines[:-1] == [
        f"CLUE      {place}/HANDOFF.md may be this project's: it's for a folder of the same name.",
        "on-pc: HOME-PC",
        "folder-there: ~/Documents/Trips",
        f"folder-here: {here}",
        "updated: 2030-01-05",
        "to-do: Sort the travel notes in `plans/spring.md` before the long trip...",
        "to-do: Export `plans/autumn.md`, `README.md`, and `C:/x/y.md`.",
        "to-do: Three.",
        "files-here: 1 of the 2 it names",
    ]
    assert lines[-1].startswith("ASK "), lines
    path = f"{place}/HANDOFF.md"
    assert words_to_run(lines[-1]) == [f'share "{path}"', f'move "{path}"', "create"], lines


def test_a_folder_on_this_pc_that_is_still_there_says_so_and_cant_be_shared(
    box: Sandbox,
    github: GitHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    first = plain_folder(box, "one")
    second = plain_folder(box, "two")
    old, new = plain_folder(box, "one/Album"), plain_folder(box, "two/Album")
    assert old.parent == first and new.parent == second
    place = folder_place(box, old)
    recorded = load(box, "skills/_shared/scripts/facts.py").from_home(str(old))
    files = {
        f"{place}/HANDOFF.md": handoff(),
        f"{place}/project.json": project_json(folder=recorded),
    }
    commit_files(box, files)
    lines = match(box, new, github, monkeypatch, capsys)
    assert "still-there: yes" in lines, lines
    assert words_to_run(lines[-1]) == [f'move "{place}/HANDOFF.md"'], lines
    old.rmdir()
    lines = match(box, new, github, monkeypatch, capsys)
    assert "still-there: yes" not in lines, lines


def test_a_network_folder_is_never_looked_at(box: Sandbox, monkeypatch: pytest.MonkeyPatch) -> None:
    # One that's offline took 42 seconds to answer.
    module = load(box, "skills/handoff/match_handoff.py")
    facts_module = load(box, "skills/_shared/scripts/facts.py")
    pc = facts_module.pc_folder(facts_module.computer_name())
    monkeypatch.setattr(Path, "is_dir", lambda self: pytest.fail(f"looked at {self}"))
    assert not module.still_there(facts_module, f"handoffs/pcs/{pc}/x-0123abcd", "//nas/share/x")


# A clone that lacks the commit its handoff names


def test_a_clone_that_lacks_the_commit_is_told_whether_the_handoff_is_its_repos(
    box: Sandbox,
    repo: Path,
    github: GitHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    files = {f"{TOOL}/HANDOFF.md": handoff("3f9c2ab"), f"{TOOL}/project.json": on_github("R_tool")}
    commit_files(box, files)
    github.add("R_tool", "You/Tool")
    (line,) = match(box, repo, github, monkeypatch, capsys)
    assert line.startswith("BEHIND    The handoff is this repo's."), line

    # A new repo has the name, and the old one another.
    github.repos.clear()
    github.add("R_new", "You/Tool")
    github.add("R_tool", "You/Toolbox")
    (line,) = match(box, repo, github, monkeypatch, capsys)
    assert line.startswith("OTHER "), line
    assert words_to_run(line) == ["renew", 'move-to "You/Toolbox"', "create"], line
    assert line.endswith("On a no to that too, change nothing, and use no handoff here."), line

    # The old one is gone, as when a repo is deleted and made again.
    github.repos.clear()
    github.add("R_new", "You/Tool")
    (line,) = match(box, repo, github, monkeypatch, capsys)
    assert line.startswith("OTHER ") and "gone from GitHub" in line, line
    assert words_to_run(line) == ["renew", f'delete "{TOOL}/HANDOFF.md"', "create"], line
    assert line.endswith("On a no to that too, change nothing, and use no handoff here."), line

    github.failure = (4, "", "")
    (line,) = match(box, repo, github, monkeypatch, capsys)
    assert line.startswith("UNKNOWN ") and "isn't signed in" in line, line


def test_a_handoff_with_no_id_is_taken_as_the_repos(
    box: Sandbox,
    repo: Path,
    github: GitHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    commit_files(box, {f"{TOOL}/HANDOFF.md": handoff("3f9c2ab")})
    (line,) = match(box, repo, github, monkeypatch, capsys)
    assert line.startswith("UNKNOWN   The handoff has no ID to compare."), line
    assert github.queries == [], "with no ID to compare, there's nothing to ask"


def test_an_id_that_isnt_one_never_reaches_the_query(
    box: Sandbox,
    repo: Path,
    github: GitHub,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    files = {
        f"{TOOL}/HANDOFF.md": handoff("3f9c2ab"),
        f"{TOOL}/project.json": on_github('x") { id } mutation: y(id: "'),
    }
    commit_files(box, files)
    (line,) = match(box, repo, github, monkeypatch, capsys)
    assert line.startswith("UNKNOWN "), line
    assert github.queries == []


def no_gh() -> dict[str, str]:
    """The environment change that leaves gh out of PATH."""
    folders = os.environ["PATH"].split(os.pathsep)
    return {"PATH": os.pathsep.join(f for f in folders if not shutil.which("gh", path=f))}


def states(result: Run) -> list[str]:
    """The first words of match_handoff.py's lines in a run's output, in order."""
    words = "SAME|ADDRESS|CLUE|ASK|NONE|BEHIND|OTHER|UNKNOWN"
    return [line.split()[0] for line in result.lines if re.match(rf"(?:{words}) ", line)]


def test_run_alone_it_changes_nothing(box: Sandbox, repo: Path) -> None:
    # Through the launcher that fails at anything it changes, which prepare.py's runs don't get,
    # since the sync before it does change things.
    commit_files(box, {f"{OLD}/HANDOFF.md": handoff(head(repo))})
    script = box.generated / "skills" / "handoff" / "match_handoff.py"
    command = f"{box.python.as_posix()} -I {script.as_posix()}"
    result = run_command(box, command, cwd=repo, env=no_gh())
    assert result.code == 0, str(result)
    assert result.has_line(r"^UNKNOWN\s+GitHub couldn't be asked .*isn't installed"), str(result)
    assert result.has_line(rf"^CLUE\s+{OLD}/HANDOFF\.md"), str(result)
    assert states(result) == ["UNKNOWN", "CLUE", "ASK"], str(result)


def test_the_skills_first_command_compares_after_the_facts_and_only_when_they_leave_it_open(
    box: Sandbox, repo: Path
) -> None:
    command = skill_command(box, "handoff", "prepare.py")

    def run() -> Run:
        result = run_command(box, command, cwd=repo, env=no_gh())
        assert result.code == 0 and not result.has_line(r"^PROBLEM\s"), str(result)
        return result

    result = run()
    assert result.facts["missing"] == "no match" and states(result) == [], str(result)

    commit_files(box, {f"{OLD}/HANDOFF.md": handoff(head(repo))})
    result = run()
    assert states(result) == ["UNKNOWN", "CLUE", "ASK"], str(result)
    last_fact = next(i for i, line in enumerate(result.lines) if line.startswith("offerUpdates:"))
    assert result.lines[last_fact + 1].startswith("UNKNOWN "), str(result)

    # Its own handoff, naming a commit the clone has, then one it lacks.
    commit_files(box, {f"{TOOL}/HANDOFF.md": handoff(head(repo))})
    assert states(run()) == []
    commit_files(box, {f"{TOOL}/HANDOFF.md": handoff("3f9c2ab")})
    result = run()
    assert result.facts["checked"] == "missing 3f9c2ab", str(result)
    assert states(result) == ["UNKNOWN"], str(result)


def test_only_the_handoff_skill_asks_for_the_facts_that_say_to_compare(box: Sandbox) -> None:
    words = skill_command(box, "handoff", "prepare.py").split()
    assert {"handoff", "missing-handoff", "newer-commits"} <= set(words), words
    for skill in ("knowledge", "dev-home"):
        others = skill_command(box, skill, "prepare.py").split()
        assert not {"missing-handoff", "newer-commits"} & set(others), others
