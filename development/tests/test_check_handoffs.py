"""/dev-home check-handoffs: check_handoffs.py, the dev-home skill's own, and its code in
internal/shared/handoff_check.py.

The tests never reach GitHub, so most run the code in this process, from the sandbox's copy, with gh
faked. One runs the skill's commands as processes, with no gh in PATH. Each test finds the
sandbox's dev-home as the first one did.
"""

import json
import os
import re
import shutil
from collections.abc import Iterator
from datetime import date
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from helpers import (
    Sandbox,
    git,
    layouts_checked,
    on_this_pc,
    run_command,
    sandbox_for,
    shared_module,
    skill_command,
    write_text,
)

pytestmark = pytest.mark.xdist_group("check-handoffs")

TODAY = date(2030, 5, 1)
SITE = "handoffs/github/you/site"


@pytest.fixture(scope="module")
def sandbox(request: pytest.FixtureRequest) -> Iterator[Sandbox]:
    yield from sandbox_for(request, "check-handoffs")


@pytest.fixture
def box(sandbox: Sandbox) -> Iterator[Sandbox]:
    """The sandbox, whose dev-home, and its remote, go back afterwards to how the test found
    them."""
    content = str(sandbox.content)
    (before,) = git("-C", content, "rev-parse", "HEAD")
    yield sandbox
    git("-C", content, "reset", "--quiet", "--hard", before)
    git("-C", content, "clean", "--quiet", "-fd")
    git("-C", content, "push", "--quiet", "--force")


@pytest.fixture
def module(sandbox: Sandbox) -> ModuleType:
    return shared_module(sandbox, "handoff_check")


class GitHub:
    """GitHub, by gh api graphql, for an account named you: each repo's ID, its name now, and its
    last push, by each name it answers to. A query that could change anything fails the test."""

    def __init__(self) -> None:
        self.repos: dict[str, dict[str, str | None]] = {}
        self.queries: list[str] = []
        self.failure: tuple[int, str, str] | None = None
        # Each old ID it still finds a repo by, with the repo's new one, which its answers have.
        self.old_ids: dict[str, str] = {}
        # Repos it gives another error for than for one that isn't there, and which.
        self.errors = {"company/secret": "FORBIDDEN", "you/broken": "SERVICE_UNAVAILABLE"}

    def add(self, repo_id: str, now: str, *old: str, pushed: str | None = "2030-04-30") -> None:
        node = {"id": repo_id, "nameWithOwner": now, "pushedAt": pushed and f"{pushed}T10:00:00Z"}
        for name in (now, *old):
            self.repos[name.lower()] = node

    def __call__(self, gh: str, *args: str) -> tuple[int, str, str]:
        # GitHub gives a repo from before its new IDs an old one, unless this header asks.
        header = "X-Github-Next-Global-ID: 1"
        assert args[:5] == ("api", "graphql", "-H", header, "-f"), args
        query = args[5]
        assert query.startswith("query=query {"), args
        assert not re.search(r"\bmutation\b", query), query
        self.queries.append(query)
        if self.failure is not None:
            return self.failure
        data: dict[str, Any] = {"viewer": {"login": "You"}}
        errors = []
        for alias, owner, name in re.findall(
            r'(\w+): repository\(owner: "([^"]*)", name: "([^"]*)"\)', query
        ):
            data[alias] = self.repos.get(f"{owner}/{name}")
            if data[alias] is None:
                kind = self.errors.get(f"{owner}/{name}", "NOT_FOUND")
                errors.append({"type": kind, "path": [alias], "message": "Could not resolve"})
        for alias, repo_id in re.findall(r'(\w+): node\(id: "([^"]*)"\)', query):
            wanted = self.old_ids.get(repo_id, repo_id)
            data[alias] = next((n for n in self.repos.values() if n["id"] == wanted), None)
            if data[alias] is None:
                errors.append({"type": "NOT_FOUND", "path": [alias], "message": "Could not"})
        return (1 if errors else 0), json.dumps({"data": data, "errors": errors}), ""


@pytest.fixture
def github(module: ModuleType, monkeypatch: pytest.MonkeyPatch) -> GitHub:
    fake = GitHub()
    monkeypatch.setattr(module, "run_gh", fake)
    monkeypatch.setattr(module, "find_program", lambda name: "gh")
    return fake


def handoff(updated: str = "2030-04-30", items: str = "") -> str:
    return f"# A handoff\n\n**State as of {updated}.**\n\n## To do\n\n{items}"


def project_json(**data: Any) -> str:
    return json.dumps(data, indent=2) + "\n"


def on_github(repo_id: str, **more: Any) -> str:
    return project_json(repo={"host": "github.com", "id": repo_id, **more})


def commit_files(box: Sandbox, files: dict[str, str]) -> None:
    for relative, text in files.items():
        write_text(box.content / relative, text)
    git("-C", str(box.content), "add", "--", *files)
    git("-C", str(box.content), "commit", "--quiet", "-m", "test: files")
    git("-C", str(box.content), "push", "--quiet")


def check(box: Sandbox, module: ModuleType, capsys: pytest.CaptureFixture[str]) -> list[str]:
    """The check's lines, but for the sync's own."""
    capsys.readouterr()
    with layouts_checked(box):
        module.check(
            box.content, lambda name: f"handoffs/github/{name.lower()}", TODAY, box.profile
        )
    lines = capsys.readouterr().out.splitlines()
    return [line for line in lines if not line.startswith(("COMMITTED", "PUSHED", "LEFT"))]


def this_pc(box: Sandbox) -> str:
    name = shared_module(box, "computer").computer_name()
    return f"handoffs/pcs/{shared_module(box, 'rules').pc_folder(name)}"


def test_with_nothing_wrong_says_only_what_it_checked(
    box: Sandbox, module: ModuleType, github: GitHub, capsys: pytest.CaptureFixture[str]
) -> None:
    commit_files(box, {f"{SITE}/HANDOFF.md": handoff(), f"{SITE}/project.json": on_github("R_1")})
    github.add("R_1", "You/Site")
    before = git("-C", str(box.content), "rev-parse", "HEAD")
    assert check(box, module, capsys) == ["OK        Checked 1 on GitHub and 0 on this PC."]
    assert git("-C", str(box.content), "rev-parse", "HEAD") == before, "nothing to commit"


def test_saves_each_missing_id_in_one_commit_and_keeps_what_else_is_there(
    box: Sandbox, module: ModuleType, github: GitHub, capsys: pytest.CaptureFixture[str]
) -> None:
    other = project_json(folder="~/x")
    # Its own repo is gone, so the one with its name now is another.
    gone = project_json(repo={"host": "github.com", "keepWhenGone": True})
    commit_files(
        box,
        {
            f"{SITE}/HANDOFF.md": handoff(),
            "handoffs/github/you/b/HANDOFF.md": handoff(),
            "handoffs/github/you/b/project.json": other,
            "handoffs/github/you/busy/HANDOFF.md": handoff(),
            "handoffs/github/you/busy/project.json": other,
            "handoffs/github/you/gone/HANDOFF.md": handoff(),
            "handoffs/github/you/gone/project.json": gone,
        },
    )
    for number, name in enumerate(("Site", "B", "Busy", "Gone")):
        github.add(f"R_{number}", f"You/{name}")
    # Another session's change waits for the next check.
    busy = box.content / "handoffs/github/you/busy/project.json"
    write_text(busy, project_json(folder="~/y"))
    lines = check(box, module, capsys)
    assert lines[0] == "OK        Saved the GitHub IDs of 2 repos.", lines
    saved = {"host": "github.com", "id": "R_1"}
    text = (box.content / "handoffs/github/you/b/project.json").read_text(encoding="utf-8")
    assert text == project_json(repo=saved, folder="~/x")
    assert busy.read_text(encoding="utf-8") == project_json(folder="~/y")
    (subject, *files) = git(
        "--git-dir", str(box.remote), "log", "-1", "--format=%s", "--name-only", "main"
    )
    assert subject == on_this_pc(box, "handoff: save the GitHub IDs of 2 repos")
    assert files[1:] == ["handoffs/github/you/b/project.json", f"{SITE}/project.json"]


def test_an_id_saved_in_githubs_old_format_is_replaced_by_the_new_one(
    box: Sandbox, module: ModuleType, github: GitHub, capsys: pytest.CaptureFixture[str]
) -> None:
    # GitHub is retiring the old format. One it no longer finds would read as a repo that's gone.
    kept = "handoffs/github/you/kept"
    commit_files(
        box,
        {
            f"{SITE}/HANDOFF.md": handoff(),
            f"{SITE}/project.json": on_github("MDEwOlJlcG8x"),
            f"{kept}/HANDOFF.md": handoff(),
            f"{kept}/project.json": on_github("MDEwOlJlcG8y", keepWhenGone=True),
        },
    )
    github.add("R_1", "You/Site")
    github.add("R_2", "You/Kept")
    github.old_ids = {"MDEwOlJlcG8x": "R_1", "MDEwOlJlcG8y": "R_2"}
    lines = check(box, module, capsys)
    assert lines == [
        "OK        Saved the GitHub IDs of 2 repos.",
        "OK        Checked 2 on GitHub and 0 on this PC.",
    ]
    texts = [(box.content / f / "project.json").read_text(encoding="utf-8") for f in (SITE, kept)]
    assert texts == [on_github("R_1"), on_github("R_2", keepWhenGone=True)]
    assert check(box, module, capsys) == lines[1:]


def test_a_renamed_repo_is_found_by_its_id_though_another_has_its_old_name(
    box: Sandbox, module: ModuleType, github: GitHub, capsys: pytest.CaptureFixture[str]
) -> None:
    commit_files(box, {f"{SITE}/HANDOFF.md": handoff(), f"{SITE}/project.json": on_github("R_1")})
    github.add("R_1", "You/New-Site")
    github.add("R_2", "You/Site")
    assert check(box, module, capsys)[0] == f"RENAMED   {SITE}/HANDOFF.md: You/New-Site"


def test_with_no_id_a_renamed_repo_is_found_by_its_old_address(
    box: Sandbox, module: ModuleType, github: GitHub, capsys: pytest.CaptureFixture[str]
) -> None:
    commit_files(box, {f"{SITE}/HANDOFF.md": handoff()})
    github.add("R_1", "Other/Site", "you/site")
    lines = check(box, module, capsys)
    assert lines[0] == "OK        Saved the GitHub IDs of 1 repo.", lines
    assert lines[1] == f"RENAMED   {SITE}/HANDOFF.md: Other/Site", lines


def test_a_repo_is_gone_only_when_the_account_owns_it(
    box: Sandbox, module: ModuleType, github: GitHub, capsys: pytest.CaptureFixture[str]
) -> None:
    items = (
        "- One (agent).\n- Two (agent).\n\n## Bugs\n\n- Three (agent).\n\n## Private notes\n\n- 4\n"
    )
    commit_files(
        box,
        {
            f"{SITE}/HANDOFF.md": handoff(items=items),
            "handoffs/github/you/empty/HANDOFF.md": handoff(),
            "handoffs/github/you/empty/project.json": on_github("R_gone"),
            "handoffs/github/you/kept/HANDOFF.md": handoff("2020-01-01"),
            "handoffs/github/you/kept/project.json": on_github("R_kept", keepWhenGone=True),
            "handoffs/github/other/private/HANDOFF.md": handoff(),
            "handoffs/github/company/secret/HANDOFF.md": handoff(),
            "handoffs/github/you/broken/HANDOFF.md": handoff(),
        },
    )
    assert check(box, module, capsys) == [
        "GONE      handoffs/github/you/empty/HANDOFF.md: no items",
        f"GONE      {SITE}/HANDOFF.md: 2 to-dos, 1 bug, 1 other item",
        "UNCHECKED repos that couldn't be found with this GitHub account: company/secret, "
        "other/private, you/broken",
        "OK        Checked 3 on GitHub and 0 on this PC.",
    ]


def test_two_handoffs_for_one_repo_are_named_together(
    box: Sandbox, module: ModuleType, github: GitHub, capsys: pytest.CaptureFixture[str]
) -> None:
    old = "handoffs/github/you/old-site"
    commit_files(
        box,
        {
            f"{SITE}/HANDOFF.md": handoff(),
            f"{SITE}/project.json": on_github("R_1"),
            f"{old}/HANDOFF.md": handoff(),
        },
    )
    github.add("R_1", "You/Site", "you/old-site")
    lines = check(box, module, capsys)
    expected = f"TWICE     You/Site: {old}/HANDOFF.md and {SITE}/HANDOFF.md"
    assert expected in lines, lines
    assert not any(line.startswith("RENAMED") for line in lines), "a move would find one there"


@pytest.mark.parametrize(
    ("failure", "why"),
    [
        ((1, "", "error connecting to api.github.com\n"), "error connecting to api.github.com"),
        ((4, "", "run: gh auth login"), "gh isn't signed in to GitHub"),
        ((1, '{"message": "Bad credentials"}', ""), "gh gave no answer"),
    ],
)
def test_when_github_cant_be_asked_no_repo_is_called_gone(
    box: Sandbox,
    module: ModuleType,
    github: GitHub,
    capsys: pytest.CaptureFixture[str],
    failure: tuple[int, str, str],
    why: str,
) -> None:
    commit_files(box, {f"{SITE}/HANDOFF.md": handoff()})
    github.failure = failure
    assert check(box, module, capsys) == [
        f"UNCHECKED 1 on GitHub, which couldn't be asked ({why})",
        "OK        Checked 0 on GitHub and 0 on this PC.",
    ]


def test_looks_only_for_this_pcs_folders_and_never_on_a_network(
    box: Sandbox,
    module: ModuleType,
    github: GitHub,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    here = this_pc(box)
    (box.profile / "There").mkdir(exist_ok=True)
    folders = {
        "there": "~/There",
        "gone": "~/Gone",
        "network": "//nas.example.com/share/x",
        "strange": "x/y",
    }
    if os.name == "nt":
        free = next(letter for letter in "QRSTUVW" if not Path(f"{letter}:/").exists())
        folders["unplugged"] = f"{free}:/x"
    files = {f"{here}/none-0123abcd/HANDOFF.md": handoff()}
    for name, folder in folders.items():
        files[f"{here}/{name}-0123abcd/HANDOFF.md"] = handoff(items="- One (agent).\n")
        files[f"{here}/{name}-0123abcd/project.json"] = project_json(folder=folder)
    files["handoffs/pcs/other-pc/gone-0123abcd/HANDOFF.md"] = handoff()
    files["handoffs/pcs/other-pc/gone-0123abcd/project.json"] = project_json(folder="~/Gone")
    files["handoffs/gitlab/team/app/HANDOFF.md"] = handoff()
    files["handoffs/pcs/work-pc/gone-4567abcd/project.json"] = project_json(
        folder="~/Gone", sharedHandoff=f"{here}/gone-0123abcd/"
    )
    commit_files(box, files)
    looked: list[str] = []
    really = Path.exists

    def exists(self: Path) -> bool:
        looked.append(str(self))
        return really(self)

    monkeypatch.setattr(Path, "exists", exists)
    lines = check(box, module, capsys)
    unknown = len(folders) - 1
    assert lines == [
        f"FOLDER    {here}/gone-0123abcd/HANDOFF.md: ~/Gone isn't there; 1 to-do; "
        "also used on work-pc",
        "UNCHECKED 1 on hosts other than GitHub; 1 for folders on other PCs; "
        f"{unknown} for folders on this PC whose place isn't recorded or can't be looked at",
        "OK        Checked 0 on GitHub and 2 on this PC.",
    ]
    assert not any("nas.example.com" in path for path in looked), looked
    assert github.queries == [], "there's no repo to ask about"


def test_lists_the_ten_updated_longest_ago_with_each_repos_last_push(
    box: Sandbox, module: ModuleType, github: GitHub, capsys: pytest.CaptureFixture[str]
) -> None:
    files = {}
    for number in range(12):
        name = f"p{number:02}"
        files[f"handoffs/github/you/{name}/HANDOFF.md"] = handoff(f"2029-01-{number + 1:02}")
        files[f"handoffs/github/you/{name}/project.json"] = on_github(f"R_{number}")
        github.add(f"R_{number}", f"You/{name}", pushed=None if number == 1 else "2030-04-30")
    # Exactly 60 days ago counts, and a day later doesn't. Nor does a date that isn't one.
    files["handoffs/gitlab/team/sixty/HANDOFF.md"] = handoff("2030-03-02")
    files["handoffs/gitlab/team/later/HANDOFF.md"] = handoff("2030-03-03")
    files["handoffs/gitlab/team/odd/HANDOFF.md"] = handoff("2030-13-45")
    commit_files(box, files)
    old = [line for line in check(box, module, capsys) if line.startswith("OLD")]
    path = "handoffs/github/you/p{:02}/HANDOFF.md"
    assert old[0] == f"OLD       {path.format(0)}: updated 2029-01-01, last push 2030-04-30", old
    assert old[1] == f"OLD       {path.format(1)}: updated 2029-01-02", old
    assert len(old) == 11 and old[-1] == "OLD       and 3 more", old


def test_says_how_many_repos_the_failed_request_was_about(
    box: Sandbox,
    module: ModuleType,
    github: GitHub,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(module, "REPOS_AT_ONCE", 2)
    files = {f"handoffs/github/you/{name}/HANDOFF.md": handoff() for name in "abc"}
    commit_files(box, files)

    def ask(gh: str, *args: str) -> tuple[int, str, str]:
        if github.queries:
            github.failure = (1, "", "timed out\n")
        return github(gh, *args)

    monkeypatch.setattr(module, "run_gh", ask)
    assert check(box, module, capsys) == [
        "GONE      handoffs/github/you/a/HANDOFF.md: no items",
        "GONE      handoffs/github/you/b/HANDOFF.md: no items",
        "UNCHECKED 1 on GitHub, which couldn't be asked (timed out)",
        "OK        Checked 2 on GitHub and 0 on this PC.",
    ]


def test_asks_about_many_repos_in_requests_windows_can_start(
    box: Sandbox, module: ModuleType, github: GitHub
) -> None:
    # Each as long as an address GitHub allows whole.
    owner = "o" * 39
    handoffs = [
        module.Handoff(f"handoffs/github/{owner}/{number:03}{'r' * 19}", {}, "")
        for number in range(250)
    ]
    answers = module.ask_github(handoffs)
    assert len(github.queries) == 3 and not answers.failed
    assert len(answers.missing) == 250
    assert max(map(len, github.queries)) < 32_000


def test_a_folder_cut_to_fit_is_never_looked_up_by_its_name(module: ModuleType) -> None:
    cut = f"handoffs/github/{'o' * 39}/{'r' * 12}-0123abcd"
    assert module.lookup("r0", module.Handoff(cut, {}, "")) == ""
    known = {"repo": {"host": "github.com", "id": "R_1"}}
    assert 'node(id: "R_1")' in module.lookup("r0", module.Handoff(cut, known, ""))
    # A short name that ends like one is whole.
    whole = module.Handoff("handoffs/github/you/tool-0123abcd", {}, "")
    assert 'name: "tool-0123abcd"' in module.lookup("r0", whole)
    odd = {"repo": {"host": "github.com", "id": 'x") { id } y(id: "'}}
    assert "y(id" not in module.lookup("r0", module.Handoff("handoffs/github/a/b", odd, ""))


def test_the_skills_commands_check_then_act_on_any_handoff_from_any_folder(box: Sandbox) -> None:
    folders = os.environ["PATH"].split(os.pathsep)
    path = {"PATH": os.pathsep.join(f for f in folders if not shutil.which("gh", path=f))}
    old = "handoffs/github/you/old-site"
    files = {f"{old}/HANDOFF.md": handoff(), f"{SITE}/HANDOFF.md": handoff()}
    commit_files(box, files | {f"{old}/project.json": on_github("R_1")})
    # A folder no handoff can be named after, so nothing here can be about the current project.
    anywhere = Path(box.root.anchor)
    command = skill_command(box, "dev-home", "check_handoffs.py")
    result = run_command(box, command, cwd=anywhere, env=path)
    assert result.code == 0, str(result)
    assert result.has_line(r"^UNCHECKED 2 on GitHub, .*isn't installed"), str(result)
    assert result.has_line(r"^OK\s+Checked 0 on GitHub"), str(result)

    place = skill_command(box, "dev-home", "place_handoff.py")
    assert place.endswith(" <words>"), place

    def act(*words: str) -> None:
        line = " ".join([place.removesuffix(" <words>"), *words])
        done = run_command(box, line, cwd=anywhere, env=path)
        assert done.code == 0 and done.has_line(r"^PUSHED\s"), str(done)

    act("move-to", "You/New-Site", f"{old}/HANDOFF.md")
    act("keep", f"{SITE}/HANDOFF.md")
    data = json.loads((box.content / SITE / "project.json").read_text(encoding="utf-8"))
    assert data == {"repo": {"host": "github.com", "keepWhenGone": True}}
    act("keep", "handoffs/github/you/new-site/HANDOFF.md")
    moved = box.content / "handoffs/github/you/new-site"
    data = json.loads((moved / "project.json").read_text(encoding="utf-8"))
    assert data == {"repo": {"host": "github.com", "id": "R_1", "keepWhenGone": True}}
    act("delete", "handoffs/github/you/new-site/HANDOFF.md")
    assert not moved.exists()
