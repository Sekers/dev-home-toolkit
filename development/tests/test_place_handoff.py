"""place_handoff.py, which creates a project's handoff or moves an earlier one to where it goes, and
its code in internal/shared/projects.py.

The tests never reach GitHub, so most run the code in this process, from the sandbox's copy, with
gh faked, and commit to the sandbox's dev-home, which each test finds as the first one did. Some run
the skill's command as a process, with no gh in PATH.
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
    Run,
    Sandbox,
    git,
    held,
    hook,
    layouts_checked,
    make_junction,
    new_repo,
    on_this_pc,
    run_command,
    sandbox_for,
    shared_module,
    skill_command,
    write_text,
)

pytestmark = pytest.mark.xdist_group("place-handoff")

TODAY = date.today().isoformat()
TOOL = "handoffs/github/you/tool"
OLD = "handoffs/github/you/old-name"
ITEM = "# old-name handoff\n\n## To do\n\n- Fix the search (the user).\n"


@pytest.fixture(scope="module")
def sandbox(request: pytest.FixtureRequest) -> Iterator[Sandbox]:
    yield from sandbox_for(request, "place-handoff")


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


class FakeGh:
    """gh, answering each lookup of a repo by its address from ids, and recording each command.
    Anything but a lookup fails the test."""

    def __init__(self, ids: dict[str, str]) -> None:
        self.ids = ids
        self.asked: list[str] = []
        self.failure: tuple[int, str, str] | None = None

    def __call__(self, gh: str, *args: str) -> tuple[int, str, str]:
        assert args[0] == "api" and args[2:] == ("--jq", ".node_id"), args
        name = args[1].removeprefix("repos/")
        self.asked.append(name)
        if self.failure is not None:
            return self.failure
        if name not in self.ids:
            return 1, "", "gh: Not Found (HTTP 404)\n"
        return 0, self.ids[name] + "\n", ""


@pytest.fixture
def projects(sandbox: Sandbox) -> ModuleType:
    return shared_module(sandbox, "projects")


@pytest.fixture
def gh(projects: ModuleType, monkeypatch: pytest.MonkeyPatch) -> FakeGh:
    fake = FakeGh({"you/tool": "R_tool"})
    monkeypatch.setattr(projects, "run_gh", fake)
    monkeypatch.setattr(projects, "find_program", lambda name: "gh")
    return fake


def tool(projects: ModuleType, **changes: str) -> Any:
    """The project you/tool on GitHub, with any of its details changed."""
    details = {
        "service": "github",
        "name": "you/tool",
        "handoff": f"{TOOL}/HANDOFF.md",
        "title": "Tool",
        "commit": "3f9c2ab",
    }
    return projects.Project(**(details | changes))


def template(box: Sandbox) -> str:
    path = box.generated / "skills" / "handoff" / "template.md"
    return path.read_text(encoding="utf-8")


def lines(capsys: pytest.CaptureFixture[str]) -> list[str]:
    return capsys.readouterr().out.splitlines()


def handoff_files(box: Sandbox) -> dict[str, str]:
    """The text of every file under dev-home's handoffs/, by its path in dev-home."""
    return {
        path.relative_to(box.content).as_posix(): path.read_text(encoding="utf-8")
        for path in (box.content / "handoffs").rglob("*")
        if path.is_file()
    }


def commit_files(box: Sandbox, files: dict[str, str]) -> dict[str, str]:
    """Commits files to dev-home, by their paths there, and returns every handoff file."""
    for relative, text in files.items():
        write_text(box.content / relative, text)
    git("-C", str(box.content), "add", "--", *files)
    git("-C", str(box.content), "commit", "--quiet", "-m", "test: files")
    git("-C", str(box.content), "push", "--quiet")
    return handoff_files(box)


def project_json(data: dict[str, Any]) -> str:
    return json.dumps(data, indent=2) + "\n"


def last_commit(box: Sandbox) -> tuple[str, list[str]]:
    """The last commit's subject on dev-home's remote, and what it did to each file."""
    subject, _, *files = git(
        "--git-dir", str(box.remote), "log", "-1", "--format=%s", "--name-status", "-M", "main"
    )
    return subject, files


def assert_clean(box: Sandbox) -> None:
    status = git("-C", str(box.content), "status", "--porcelain")
    assert status == [], status


def create(box: Sandbox, projects: ModuleType, project: Any) -> int:
    with layouts_checked(box):
        code: int = projects.create(box.content, project, template(box), box.profile)
    return code


def move(box: Sandbox, projects: ModuleType, old: str, project: Any) -> int:
    with layouts_checked(box):
        code: int = projects.move(box.content, old, project, box.profile)
    return code


def test_creates_a_repos_handoff_with_its_id_and_pushes_both(
    box: Sandbox, projects: ModuleType, gh: FakeGh, capsys: pytest.CaptureFixture[str]
) -> None:
    assert create(box, projects, tool(projects)) == 0
    text = (box.content / TOOL / "HANDOFF.md").read_text(encoding="utf-8")
    state = f"**State as of {TODAY}.** Up to date with `3f9c2ab`."
    assert text.startswith(f"# Tool handoff\n\n---\n\n{state}\n\n## Next up"), text
    # Nothing of the template is left to fill in.
    assert "<" not in text and "YYYY" not in text, text
    written = (box.content / TOOL / "project.json").read_text(encoding="utf-8")
    assert written == project_json({"repo": {"host": "github.com", "id": "R_tool"}})
    subject, files = last_commit(box)
    assert subject == on_this_pc(box, "handoff: you/tool")
    assert files == [f"A\t{TOOL}/HANDOFF.md", f"A\t{TOOL}/project.json"]
    assert_clean(box)
    assert gh.asked == ["you/tool"]
    assert not any(line.startswith("PROBLEM") for line in lines(capsys))


def test_creates_a_folders_handoff_with_where_the_folder_is(
    box: Sandbox, projects: ModuleType, gh: FakeGh
) -> None:
    folder = box.profile / "Documents" / "Notes"
    place = "handoffs/pcs/office/notes-0123abcd"
    project = tool(
        projects,
        service="pcs",
        name="office/notes-0123abcd",
        handoff=f"{place}/HANDOFF.md",
        title="Notes",
        folder=str(folder),
        commit="",
    )
    assert create(box, projects, project) == 0
    text = (box.content / place / "HANDOFF.md").read_text(encoding="utf-8")
    # A folder outside git has no commit to be up to date with.
    assert f"\n**State as of {TODAY}.**\n\n## Next up" in text, text
    written = (box.content / place / "project.json").read_text(encoding="utf-8")
    assert written == project_json({"folder": "~/Documents/Notes"})
    assert gh.asked == [], "only a repo on GitHub is looked up"


def test_a_repo_on_a_host_with_no_lookup_gets_no_project_json(
    box: Sandbox, projects: ModuleType, gh: FakeGh, capsys: pytest.CaptureFixture[str]
) -> None:
    place = "handoffs/gitlab/team/app"
    project = tool(projects, service="gitlab", name="team/app", handoff=f"{place}/HANDOFF.md")
    assert create(box, projects, project) == 0
    assert [path.name for path in (box.content / place).iterdir()] == ["HANDOFF.md"]
    assert gh.asked == []
    assert not any("ID" in line for line in lines(capsys)), "nothing to say about an ID"


def test_never_replaces_a_handoff(
    box: Sandbox, projects: ModuleType, gh: FakeGh, capsys: pytest.CaptureFixture[str]
) -> None:
    before = commit_files(box, {f"{TOOL}/HANDOFF.md": ITEM})
    assert create(box, projects, tool(projects)) == 1
    assert lines(capsys) == [f"PROBLEM   This project already has a handoff: {TOOL}/HANDOFF.md."]
    assert handoff_files(box) == before


def test_never_creates_a_handoff_among_files_that_are_there(
    box: Sandbox, projects: ModuleType, gh: FakeGh, capsys: pytest.CaptureFixture[str]
) -> None:
    before = commit_files(box, {f"{TOOL}/project.json": project_json({"folder": "~/x"})})
    assert create(box, projects, tool(projects)) == 1
    assert lines(capsys) == [
        f"PROBLEM   There are files at {TOOL} already, so nothing was created."
    ]
    assert handoff_files(box) == before


def test_creates_nothing_when_the_repo_has_a_handoff_under_another_name(
    box: Sandbox, projects: ModuleType, gh: FakeGh, capsys: pytest.CaptureFixture[str]
) -> None:
    data = {"repo": {"host": "github.com", "id": "R_tool"}}
    other_host = {"repo": {"host": "git.example.com", "id": "R_tool"}}
    before = commit_files(
        box,
        {
            f"{OLD}/HANDOFF.md": ITEM,
            f"{OLD}/project.json": project_json(data),
            # The same ID on another server is another repo, and one with no handoff beside it, or
            # one nothing can read, says nothing.
            "handoffs/github/a/a/HANDOFF.md": ITEM,
            "handoffs/github/a/a/project.json": project_json(other_host),
            "handoffs/github/a/b/project.json": project_json(data),
            "handoffs/github/a/c/HANDOFF.md": ITEM,
            "handoffs/github/a/c/project.json": "not JSON",
            "handoffs/github/a/d/HANDOFF.md": ITEM,
            "handoffs/github/a/d/project.json": '["R_tool"]',
        },
    )
    assert create(box, projects, tool(projects)) == 1
    (line,) = lines(capsys)
    assert re.match(rf"PROBLEM   This repo already has a handoff, .*: {OLD}/HANDOFF\.md\. ", line)
    assert handoff_files(box) == before


@pytest.mark.parametrize(
    ("answer", "why"),
    [
        (
            (4, "", "To get started with GitHub CLI, please run: gh auth login"),
            "gh isn't signed in",
        ),
        ((1, "", "error connecting to api.github.com\n"), "error connecting to api.github.com"),
        ((0, "null\n", ""), "gh gave no answer"),
        ((0, "", ""), "gh gave no answer"),
    ],
)
def test_without_an_answer_from_github_the_handoff_is_created_without_the_id(
    box: Sandbox,
    projects: ModuleType,
    gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
    answer: tuple[int, str, str],
    why: str,
) -> None:
    gh.failure = answer
    assert create(box, projects, tool(projects)) == 0
    assert [path.name for path in (box.content / TOOL).iterdir()] == ["HANDOFF.md"]
    said = [line for line in lines(capsys) if "ID" in line]
    assert len(said) == 1 and said[0].startswith("OK  ") and why in said[0], said


def test_a_name_github_gives_no_repo_is_never_asked_about(projects: ModuleType, gh: FakeGh) -> None:
    for name in ("you/tool?x=1", "you/../x/y", "you", "you/a b"):
        assert projects.github_id(name).id == "", name
    assert gh.asked == []
    # An account a company manages has an underscore in its name.
    gh.ids["you_acme/my_tool.js"] = "R_managed"
    assert projects.github_id("you_acme/my_tool.js").id == "R_managed"


def test_a_create_that_cant_be_committed_leaves_nothing_behind(
    box: Sandbox, projects: ModuleType, gh: FakeGh, capsys: pytest.CaptureFixture[str]
) -> None:
    before = handoff_files(box)
    with hook(box.content / ".git", "pre-commit", "echo 'refused on purpose' >&2\nexit 1\n"):
        assert create(box, projects, tool(projects)) == 1
    said = lines(capsys)
    assert any("refused on purpose" in line for line in said), said
    assert said[-1].startswith("PROBLEM   No handoff was created: "), said
    assert handoff_files(box) == before
    assert not (box.content / "handoffs" / "github").exists(), "nor an empty folder"
    assert_clean(box)


def test_moves_a_handoff_with_every_file_beside_it(
    box: Sandbox, projects: ModuleType, gh: FakeGh, capsys: pytest.CaptureFixture[str]
) -> None:
    files = {
        "HANDOFF.md": ITEM,
        "fix-the-search.md": "# Fix the search\n",
        "project.json": project_json({"repo": {"host": "github.com", "id": "R_tool"}}),
    }
    commit_files(box, {f"{OLD}/{name}": text for name, text in files.items()})
    assert move(box, projects, f"{OLD}/HANDOFF.md", tool(projects)) == 0
    now = handoff_files(box)
    assert {path: text for path, text in now.items() if path.startswith("handoffs/github/")} == {
        f"{TOOL}/{name}": text for name, text in files.items()
    }
    assert not (box.content / OLD).exists(), "nor an empty folder"
    # Git sees each file as moved, so its history goes on.
    subject, changes = last_commit(box)
    assert subject == on_this_pc(box, "handoff: you/tool")
    assert sorted(changes) == sorted(f"R100\t{OLD}/{name}\t{TOOL}/{name}" for name in files)
    assert_clean(box)
    assert lines(capsys)[-1] == f"OK        Moved the handoff from {OLD} to {TOOL}."


def test_a_move_brings_project_json_up_to_date(
    box: Sandbox, projects: ModuleType, gh: FakeGh
) -> None:
    # A folder's handoff once its repo is published: the folder no longer says anything.
    old = "handoffs/pcs/office/tool-0123abcd"
    data = project_json({"folder": "~/tool"})
    commit_files(box, {f"{old}/HANDOFF.md": ITEM, f"{old}/project.json": data})
    # The folder itself can be named too, with this system's slashes.
    assert move(box, projects, old.replace("/", os.sep), tool(projects)) == 0
    written = (box.content / TOOL / "project.json").read_text(encoding="utf-8")
    assert written == project_json({"repo": {"host": "github.com", "id": "R_tool"}})


def test_a_move_keeps_the_id_the_handoff_had_when_github_cant_be_asked(
    box: Sandbox, projects: ModuleType, gh: FakeGh
) -> None:
    data = project_json({"repo": {"host": "github.com", "id": "R_tool"}})
    commit_files(box, {f"{OLD}/HANDOFF.md": ITEM, f"{OLD}/project.json": data})
    gh.failure = (1, "", "error connecting to api.github.com")
    assert move(box, projects, f"{OLD}/HANDOFF.md", tool(projects)) == 0
    assert (box.content / TOOL / "project.json").read_text(encoding="utf-8") == data


def test_a_move_to_a_host_with_no_lookup_drops_the_id(
    box: Sandbox, projects: ModuleType, gh: FakeGh
) -> None:
    data = project_json({"repo": {"host": "github.com", "id": "R_tool"}})
    commit_files(box, {f"{OLD}/HANDOFF.md": ITEM, f"{OLD}/project.json": data})
    place = "handoffs/gitlab/team/app"
    project = tool(projects, service="gitlab", name="team/app", handoff=f"{place}/HANDOFF.md")
    assert move(box, projects, f"{OLD}/HANDOFF.md", project) == 0
    assert [path.name for path in (box.content / place).iterdir()] == ["HANDOFF.md"]
    assert_clean(box)


def test_a_move_leaves_another_projects_folder_inside_it_alone(
    box: Sandbox, projects: ModuleType, gh: FakeGh
) -> None:
    # A GitLab subgroup can have a project's name, so one handoff's folder is inside another's.
    old = "handoffs/gitlab/team/app"
    inside = f"{old}/sub"
    commit_files(box, {f"{old}/HANDOFF.md": ITEM, f"{inside}/HANDOFF.md": "# sub handoff\n"})
    # Another session's work there is never committed either.
    write_text(box.content / inside / "draft.md", "Not finished.\n")
    write_text(box.content / inside / "HANDOFF.md", "# sub handoff\n\nChanged.\n")
    problem = move(box, projects, old, tool(projects))
    # Its uncommitted changes are inside the folder that was named, so the move waits for them.
    assert problem == 1
    git("-C", str(box.content), "checkout", "--quiet", "--", inside)
    (box.content / inside / "draft.md").unlink()
    assert move(box, projects, old, tool(projects)) == 0
    assert (box.content / inside / "HANDOFF.md").read_text(encoding="utf-8") == "# sub handoff\n"
    assert (box.content / TOOL / "HANDOFF.md").read_text(encoding="utf-8") == ITEM
    _, changes = last_commit(box)
    assert sorted(changes) == [
        f"A\t{TOOL}/project.json",
        f"R100\t{old}/HANDOFF.md\t{TOOL}/HANDOFF.md",
    ]
    assert_clean(box)


def test_a_move_never_commits_another_projects_work_inside_the_new_place(
    box: Sandbox, projects: ModuleType, gh: FakeGh
) -> None:
    place = "handoffs/gitlab/team/app"
    inside = f"{place}/sub/HANDOFF.md"
    commit_files(box, {f"{OLD}/HANDOFF.md": ITEM, inside: "# sub handoff\n"})
    write_text(box.content / inside, "# sub handoff\n\nNot finished.\n")
    project = tool(projects, service="gitlab", name="team/app", handoff=f"{place}/HANDOFF.md")
    assert move(box, projects, f"{OLD}/HANDOFF.md", project) == 0
    _, changes = last_commit(box)
    assert changes == [f"R100\t{OLD}/HANDOFF.md\t{place}/HANDOFF.md"]
    status = git("-C", str(box.content), "status", "--porcelain")
    assert status == [f" M {inside}"], status


@pytest.mark.parametrize("name", ["HANDOFF.md", "a-new-file.md"])
def test_never_moves_a_handoff_with_uncommitted_changes(
    box: Sandbox,
    projects: ModuleType,
    gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
    name: str,
) -> None:
    commit_files(box, {f"{OLD}/HANDOFF.md": ITEM})
    write_text(box.content / OLD / name, "Another session's work.\n")
    before = handoff_files(box)
    assert move(box, projects, f"{OLD}/HANDOFF.md", tool(projects)) == 1
    (line,) = lines(capsys)
    assert line.startswith("PROBLEM   Another session may be working on") and name in line, line
    assert handoff_files(box) == before


def test_never_moves_a_handoff_onto_another(
    box: Sandbox, projects: ModuleType, gh: FakeGh, capsys: pytest.CaptureFixture[str]
) -> None:
    before = commit_files(box, {f"{OLD}/HANDOFF.md": ITEM, f"{TOOL}/notes.md": "# Notes\n"})
    assert move(box, projects, f"{OLD}/HANDOFF.md", tool(projects)) == 1
    assert lines(capsys) == [f"PROBLEM   There are files at {TOOL} already, so nothing was moved."]
    assert handoff_files(box) == before


def test_never_moves_a_second_handoff_to_a_repo_that_has_one(
    box: Sandbox, projects: ModuleType, gh: FakeGh, capsys: pytest.CaptureFixture[str]
) -> None:
    third = "handoffs/github/you/third-name"
    data = project_json({"repo": {"host": "github.com", "id": "R_tool"}})
    before = commit_files(
        box,
        {
            f"{OLD}/HANDOFF.md": ITEM,
            f"{third}/HANDOFF.md": ITEM,
            f"{third}/project.json": data,
        },
    )
    assert move(box, projects, f"{OLD}/HANDOFF.md", tool(projects)) == 1
    (line,) = lines(capsys)
    assert f"already has another handoff: {third}/HANDOFF.md." in line, line
    assert handoff_files(box) == before


@pytest.mark.parametrize(
    "value",
    [
        "handoffs/github/you/none/HANDOFF.md",
        "handoffs/github/you",
        "handoffs",
        "knowledge/README.md",
        "../dev-home/knowledge",
        "",
    ],
)
def test_a_path_with_no_handoff_moves_nothing(
    box: Sandbox,
    projects: ModuleType,
    gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
    value: str,
) -> None:
    before = commit_files(box, {f"{OLD}/HANDOFF.md": ITEM})
    assert move(box, projects, value, tool(projects)) == 1
    (line,) = lines(capsys)
    assert line.startswith("PROBLEM   There's no handoff at"), line
    assert handoff_files(box) == before


def test_a_handoff_already_in_its_place_stays(
    box: Sandbox, projects: ModuleType, gh: FakeGh, capsys: pytest.CaptureFixture[str]
) -> None:
    before = commit_files(box, {f"{TOOL}/HANDOFF.md": ITEM})
    assert move(box, projects, f"{TOOL}/HANDOFF.md", tool(projects)) == 1
    (line,) = lines(capsys)
    assert line == f"PROBLEM   {TOOL} is already where this project's handoff goes."
    assert handoff_files(box) == before


@pytest.mark.parametrize("had_one", [True, False], ids=["had project.json", "had none"])
def test_a_move_that_cant_be_committed_puts_everything_back(
    box: Sandbox,
    projects: ModuleType,
    gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
    had_one: bool,
) -> None:
    files = {f"{OLD}/HANDOFF.md": ITEM, f"{OLD}/details.md": "# Details\n"}
    if had_one:
        # Written as nothing in the code writes it, so only its own bytes can be what's back.
        files[f"{OLD}/project.json"] = '{"repo":{"host":"github.com","id":"R_old"}}'
    before = commit_files(box, files)
    with hook(box.content / ".git", "pre-commit", "echo 'refused on purpose' >&2\nexit 1\n"):
        assert move(box, projects, f"{OLD}/HANDOFF.md", tool(projects)) == 1
    said = lines(capsys)
    assert said[-1].startswith(f"PROBLEM   The handoff is still at {OLD}: "), said
    assert handoff_files(box) == before
    assert not (box.content / TOOL).exists()
    assert_clean(box)


def test_a_move_that_fails_partway_puts_everything_back(
    box: Sandbox, projects: ModuleType, gh: FakeGh, capsys: pytest.CaptureFixture[str]
) -> None:
    # A file another program has open can be read, so git sees no change in it, but not moved. It
    # comes after the handoff, which has moved by then.
    before = commit_files(box, {f"{OLD}/HANDOFF.md": ITEM, f"{OLD}/open.md": "# Open\n"})
    with held(box.content / OLD / "open.md", readable=True):
        assert move(box, projects, f"{OLD}/HANDOFF.md", tool(projects)) == 1
    said = lines(capsys)
    assert said[-1].startswith(f"PROBLEM   The handoff is still at {OLD}: "), said
    assert "could not be moved" in said[-1], said
    assert handoff_files(box) == before
    assert not (box.content / TOOL).exists()
    assert_clean(box)


def test_a_folder_is_written_from_the_home_folder(box: Sandbox, projects: ModuleType) -> None:
    home = box.root / "home é"
    (home / "Notes").mkdir(parents=True)
    written = projects.written_folder
    assert written(str(home / "Notes"), home) == "~/Notes"
    assert written(str(home / "Documents" / "A b"), home) == "~/Documents/A b"
    assert written(str(home), home) == "~"
    # A folder that only starts the same way isn't in it.
    beside = box.root / "home é 2"
    assert written(str(beside), home) == beside.as_posix()
    # The folder comes with its links followed, so a home folder that's a link is followed too.
    link = box.root / "home link"
    make_junction(link, home)
    assert written(str(home / "Notes"), link) == "~/Notes"
    if os.name == "nt":
        assert written("\\\\server\\share\\Notes", home) == "//server/share/Notes"


def test_gh_is_never_let_to_prompt(projects: ModuleType, monkeypatch: pytest.MonkeyPatch) -> None:
    seen: dict[str, Any] = {}

    class Done:
        returncode, stdout, stderr = 0, "R_1\n", ""

    def fake_run(argv: list[str], **options: Any) -> Done:
        seen.update(options, argv=argv)
        return Done()

    monkeypatch.setattr(projects.subprocess, "run", fake_run)
    monkeypatch.setattr(projects, "find_program", lambda name: "C:/gh/gh.exe")
    assert projects.github_id("you/tool").id == "R_1"
    assert seen["argv"] == ["C:/gh/gh.exe", "api", "repos/you/tool", "--jq", ".node_id"]
    assert seen["env"]["GH_PROMPT_DISABLED"] == "1" and seen["timeout"], seen


def run_script(box: Sandbox, project: Path, *words: str, stamp: str | None = None) -> Run:
    """Runs the skill's command in the project's folder with other words after its stamp, and with
    no gh in PATH."""
    command = skill_command(box, "handoff", "place_handoff.py")
    start, given, _ = re.split(r"(--stamp \S+)", command, maxsplit=1)
    folders = os.environ["PATH"].split(os.pathsep)
    path = os.pathsep.join(f for f in folders if not shutil.which("gh", path=f))
    command = " ".join([start + (f"--stamp {stamp}" if stamp else given), *words])
    return run_command(box, command, cwd=project, env={"PATH": path})


def test_the_skills_command_creates_then_moves(box: Sandbox) -> None:
    project = new_repo(box, "Tool folder", origin="https://github.com/You/Tool.git")
    (commit,) = git("-C", str(project), "rev-parse", "--short", "HEAD")
    result = run_script(box, project, "create")
    assert result.code == 0, str(result)
    assert result.has_line(r"^COMMITTED\s"), str(result)
    assert result.has_line(r"^PUSHED\s"), str(result)
    assert result.has_line(r"^OK\s+The repo's ID wasn't saved \(gh, the GitHub CLI, isn't"), str(
        result
    )
    text = (box.content / TOOL / "HANDOFF.md").read_text(encoding="utf-8")
    # The title keeps the letter case of the address, which dev-home's folders don't.
    assert text.startswith("# Tool handoff\n") and f"`{commit}`" in text, text

    git("-C", str(project), "remote", "set-url", "origin", "https://github.com/you/renamed")
    result = run_script(box, project, "move", f"{TOOL}/HANDOFF.md")
    assert result.code == 0, str(result)
    new = "handoffs/github/you/renamed"
    assert result.has_line(rf"^OK\s+Moved the handoff from {TOOL} to {new}\."), str(result)
    assert (box.content / new / "HANDOFF.md").read_text(encoding="utf-8") == text
    assert_clean(box)


def test_a_folder_outside_git_gets_its_handoff_by_command(box: Sandbox) -> None:
    folder = box.root / "Plain notes"
    folder.mkdir()
    result = run_script(box, folder, "create")
    assert result.code == 0, str(result)
    (written,) = (box.content / "handoffs" / "pcs").rglob("project.json")
    data = json.loads(written.read_text(encoding="utf-8"))
    recorded = Path(data["folder"]).expanduser()
    assert recorded.samefile(folder), data
    text = written.with_name("HANDOFF.md").read_text(encoding="utf-8")
    assert text.startswith("# Plain notes handoff\n"), text


def test_an_old_stamp_changes_nothing(box: Sandbox) -> None:
    project = new_repo(box, "stamped", origin="https://github.com/you/stamped")
    before = handoff_files(box)
    result = run_script(box, project, "create", stamp="s000000000000")
    assert result.code == 0, str(result)
    assert len(result.lines) == 1 and result.has_line(r"^RELOAD\s"), str(result)
    assert handoff_files(box) == before


@pytest.mark.parametrize("words", [(), ("make",), ("move",), ("create", "x"), ("move", "a", "b")])
def test_words_it_doesnt_know_change_nothing(box: Sandbox, words: tuple[str, ...]) -> None:
    before = handoff_files(box)
    result = run_script(box, box.root, *words)
    assert result.code == 0, str(result)
    assert len(result.lines) == 1 and result.has_line(r"^PROBLEM\s+Give --skill"), str(result)
    assert handoff_files(box) == before
