"""The layout lists against what the code writes (see layouts.py). Every run of the scripts in the
tests checks that what it adds to a file is on that file's list; these check the other way, that
everything on a list is something the code still writes, and that the check itself works."""

import json
import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

import layouts
from helpers import (
    REPO_ROOT,
    SHARED_SKILL_SCRIPTS,
    LayoutCheck,
    Sandbox,
    handoff_facts_options,
    layout_snapshot,
    layouts_checked,
    new_repo,
    run_command,
    run_python,
    sandbox_for,
    shared_module,
)


@pytest.fixture(scope="module")
def box(request: pytest.FixtureRequest) -> Iterator[Sandbox]:
    yield from sandbox_for(request, "layouts")


def seen(box: Sandbox, found: dict[tuple[str, object], set[str]]) -> None:
    """Adds the key paths now in the sandbox's files to found, by each file's name and the layout
    version it names, and the files in its dev-home's rules/, as rules' list writes them, under
    ("rules", 1)."""
    declared = layouts.declared_settings(box.toolkit)
    for path, data in layout_snapshot(box).items():
        relative = path.relative_to(box.root).parts
        if relative[1] == layouts.HANDOFFS_FOLDER:
            # A project.json, whose keys have a test of their own.
            continue
        if relative[1] == layouts.RULES_FOLDER:
            found.setdefault((layouts.RULES_FOLDER, 1), set()).add(layouts.rules_key(relative[2:]))
            continue
        part = layouts.part_named(path.name)
        value = layouts.read_data(data)
        assert value is not None, path
        paths = layouts.key_paths(value, part, declared)
        found.setdefault((part.file, value.get("schemaVersion")), set()).update(paths)


def test_each_list_holds_exactly_what_the_code_writes(
    box: Sandbox, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Each form a key can take, written by the code: a setting and a preference as a plain value
    # and as their default, a skill's answer, a reminder for a Claude Code folder and for Codex,
    # whose homes share one answer, so its answer goes first, an answer to a recommended setting
    # and a reminder for one, and dev-home.json's own setting.
    found: dict[tuple[str, object], set[str]] = {}
    seen(box, found)
    second = box.profile / ".claude-second"
    second.mkdir()
    settings = box.toolkit / "local-settings.json"
    assignments = [
        "updates.checkEveryHours=6",
        "updates.installAutomatically=default",
        "skills.handoff.preferences.offerIssues=bug,feature",
        "skills.handoff.preferences.offerIssues=default",
        "skills.handoff.preferences.offerUpdates=stopping",
        "skills.knowledge.addToAgents=true",
        f"claudeCode.folders?={second.as_posix()}@3",
        "claudeCode.recommendedSettings.feedback-survey-off-=~/.claude",
        "claudeCode.recommendedSettings.attribution-off?=~/.claude@3",
        "multiMachine=false",
    ]
    for assignment in assignments:
        result = run_python(box, "setup.py", "--configure", assignment)
        assert result.code == 0, f"{assignment}: {result}"
        seen(box, found)
    data = json.loads(settings.read_text(encoding="utf-8"))
    data.pop("codex")
    settings.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    codex = (box.profile / ".codex").as_posix()
    result = run_python(box, "setup.py", "--configure", f"codex.homes?={codex}@3")
    assert result.code == 0, str(result)
    seen(box, found)
    # The files setup moves into rules/ from an agent's rules file: set aside in unanswered/ by a
    # run that can't ask, then into each level's mine/, as a person picks at a console. The file
    # set aside is asked about too, at the first console run.
    claude_rules = box.profile / ".claude" / "rules" / "dev-home-rules.md"

    def add_a_line(number: int) -> None:
        with claude_rules.open("a", encoding="utf-8", newline="\n") as file:
            file.write(f"- A line added by hand, {number}.\n")

    add_a_line(0)
    result = run_python(box, "setup.py", "--quiet")
    assert result.code == 0, str(result)
    seen(box, found)
    monkeypatch.setattr(shared_module(box, "console"), "is_console", lambda: True)
    for number in range(1, 5):
        add_a_line(number)

        def answer(prompt: str, number: int = number) -> str:
            if prompt == "Number, or Enter to decide later: ":
                return str(number)
            if prompt.startswith("Number to change"):
                return ""
            raise EOFError

        monkeypatch.setattr("builtins.input", answer)
        with layouts_checked(box):
            returned = shared_module(box, "setup").main([])
        assert returned == 0
        seen(box, found)

    # Each file kept the layout the code writes now. A key path the code writes but the list
    # lacks fails the run that wrote it, in helpers.py, so only a key path it no longer writes can
    # be left.
    versions = {file: [v for f, v in found if f == file] for file, _ in found}
    assert all(len(seen_versions) == 1 for seen_versions in versions.values()), versions
    parts = {part.file for part in layouts.PARTS} | {layouts.RULES_FOLDER}
    assert {file for file, _ in found} == parts, found
    for (file, version), written in found.items():
        if file == layouts.RULES_FOLDER:
            list_path, listed = layouts.RULES_LIST, layouts.read_list(layouts.RULES_LIST)
        else:
            part = layouts.part_named(file)
            list_path = layouts.list_path(part, version)
            found_list = layouts.listed(part, version)
            assert found_list is not None, list_path
            listed = found_list
        unwritten = sorted(listed - written)
        assert not unwritten, (
            f"{list_path} has key paths no run in this test wrote: {', '.join(unwritten)}. If the "
            "code no longer writes them, take them off the list; otherwise make this test write "
            "them."
        )


def test_handoffs_list_holds_exactly_the_paths_facts_names_and_the_templates_sections(
    box: Sandbox,
) -> None:
    command = " ".join([*handoff_facts_options(box), "handoff"])
    found: set[str] = set()

    def named(folder: Path) -> None:
        result = run_command(box, command, cwd=folder)
        assert result.code == 0, str(result)
        facts = result.facts
        found.add(layouts.handoffs_key(facts["service"], facts["name"], facts["handoff"]))

    # A project on each service facts.py knows, GitLab's with and without a subgroup, one on
    # another computer, one with no origin, and a folder outside git. A path the list lacks fails
    # the run that named it, in helpers.py, so only a path facts.py no longer names can be left.
    origins = [
        "https://github.com/you/tool",
        "https://gitlab.com/team/app",
        "https://gitlab.com/team/sub/app",
        "https://bitbucket.org/space/repo",
        "https://dev.azure.com/org/project/_git/repo",
        "https://git.example.com/team/app",
        None,
    ]
    for number, origin in enumerate(origins):
        named(new_repo(box, f"handoff project {number}", origin=origin))
    plain = box.root / "handoff plain"
    plain.mkdir()
    named(plain)
    listed = layouts.read_list(layouts.HANDOFFS_LIST)
    keys = {line for line in listed if line.startswith(layouts.PROJECT)}
    paths = {line for line in listed - keys if not line.startswith(layouts.SECTION)}
    unnamed = sorted(paths - found)
    assert not unnamed, (
        f"{layouts.HANDOFFS_LIST} has paths facts.py named for no project here: "
        f"{', '.join(unnamed)}. If facts.py no longer names them, take them off the list; "
        "otherwise add a project here that it names them for."
    )
    template = box.toolkit / "templates" / "skills" / "handoff" / "template.md"
    sections = layouts.handoff_sections(template.read_text(encoding="utf-8"))
    assert listed - keys - paths == sections, f"{layouts.HANDOFFS_LIST} and {template} differ"


def test_handoffs_list_holds_exactly_the_keys_the_code_writes_in_project_json(
    box: Sandbox,
) -> None:
    projects = shared_module(box, "projects")
    on_github = projects.Project(
        "github", "you/tool", "handoffs/github/you/tool/HANDOFF.md", "tool"
    )
    on_this_pc = projects.Project(
        "pcs", "pc/x-0123abcd", "handoffs/pcs/pc/x-0123abcd/HANDOFF.md", "x", str(box.root / "x")
    )
    written = set()
    for project in (on_github, on_this_pc):
        data = projects.project_data(project, projects.RepoId("R_1"), {}, box.profile)
        written |= layouts.project_keys(data)
    shared = projects.shared_data(on_this_pc, "handoffs/pcs/other/x-0123abcd", box.profile)
    written |= layouts.project_keys(shared)
    written |= layouts.project_keys(projects.kept_data({}, "github.com"))
    listed = layouts.read_list(layouts.HANDOFFS_LIST)
    assert {line for line in listed if line.startswith(layouts.PROJECT)} == written


def test_a_project_json_key_the_list_lacks_fails_naming_it(tmp_path: Path) -> None:
    folder = tmp_path / "dev-home" / "handoffs" / "github" / "you" / "tool"
    folder.mkdir(parents=True)
    write(tmp_path / "dev-home" / "dev-home.json", {"schemaVersion": 1})
    write(folder / "project.json", {"repo": {"host": "github.com", "id": "R_1"}, "old": 1})
    check = LayoutCheck(Sandbox(tmp_path))
    # Only what the run adds counts, not a key that was there before.
    write(folder / "project.json", {"repo": {"host": "github.com", "id": "R_2"}, "old": 1})
    check.finish("a run")
    write(folder / "project.json", {"repo": {"host": "github.com", "name": "you/tool"}, "old": 1})
    message = failure(check)
    assert "list doesn't have: project.json: repo.name. " in message, message


def test_the_cut_check_counts_with_the_budget_and_room_facts_uses(box: Sandbox) -> None:
    # layouts.py can't import facts.py, a skill's script, so it keeps copies of its own.
    assert layouts.PATH_BUDGET == shared_module(box, "paths").PATH_BUDGET
    facts = box.toolkit / "templates" / SHARED_SKILL_SCRIPTS / "facts.py"
    room = re.search(r"^HANDOFF_ROOM = (\d+)$", facts.read_text(encoding="utf-8"), re.MULTILINE)
    assert room is not None and int(room.group(1)) == layouts.HANDOFF_ROOM, room


def handoff_facts(service: str, name: str, handoff: str) -> dict[str, str]:
    return {"service": service, "name": name, "handoff": handoff}


def test_a_handoff_path_is_checked_as_the_path_any_cut_was_made_from() -> None:
    whole = handoff_facts("github", "you/tool", "handoffs/github/you/tool/HANDOFF.md")
    assert layouts.handoffs_problems(whole) == []
    # Cut to fit the path budget: the last folder, or folders joined above it.
    long = "r" * 80
    cut = handoff_facts(
        "github", f"you/{long}", f"handoffs/github/you/{long[:49]}-0123abcd/HANDOFF.md"
    )
    assert layouts.handoffs_problems(cut) == []
    joined = handoff_facts(
        "azure-devops",
        f"org/{'p' * 30}/{long}",
        f"handoffs/azure-devops/org/{'p' * 30}-0123abcd/HANDOFF.md",
    )
    assert layouts.handoffs_problems(joined) == []
    # A run that names no handoff has nothing to check.
    assert layouts.handoffs_problems({"environment": "PC"}) == []


def test_a_handoff_path_the_list_lacks_fails_naming_it() -> None:
    moved = handoff_facts("github", "you/tool", "handoffs/github/tool/HANDOFF.md")
    (problem,) = layouts.handoffs_problems(moved)
    assert "handoffs' list doesn't have: handoffs/github/tool/HANDOFF.md. " in problem, problem
    unknown = handoff_facts("example", "you/tool", "handoffs/example/you/tool/HANDOFF.md")
    (problem,) = layouts.handoffs_problems(unknown)
    assert "doesn't have: handoffs/example/you/tool/HANDOFF.md. " in problem, problem
    # A folder that only looks cut: the whole path fits, so facts.py never cuts it.
    hashed = handoff_facts("github", "you/tool", "handoffs/github/you/0123abcd/HANDOFF.md")
    (problem,) = layouts.handoffs_problems(hashed)
    assert "doesn't have: handoffs/github/you/0123abcd/HANDOFF.md. " in problem, problem


BEFORE = {"schemaVersion": 1, "devHome": {"folder": "C:/dev-home"}}
LISTED = {**BEFORE, "claudeCode": {"folders": {"~/.claude": {"setUp": True}}}}
UNLISTED = {**BEFORE, "claudeCode": {"folders": {"~/.claude": {"setUp": True, "rules": True}}}}


@pytest.fixture
def settings(tmp_path: Path) -> Path:
    """A local-settings.json holding BEFORE, in a folder laid out as a sandbox's copy is."""
    shared = tmp_path / "toolkit" / "internal" / "shared"
    shared.mkdir(parents=True)
    definitions = REPO_ROOT / "internal" / "shared" / "setting-definitions.json"
    (shared / "setting-definitions.json").write_bytes(definitions.read_bytes())
    path = tmp_path / "toolkit" / "local-settings.json"
    write(path, BEFORE)
    return path


def write(path: Path, data: dict[str, Any]) -> None:
    path.write_text(json.dumps(data), encoding="utf-8")


def failure(check: LayoutCheck) -> str:
    with pytest.raises(AssertionError) as failed:
        check.finish("a run")
    return str(failed.value)


def test_a_run_that_adds_only_listed_key_paths_passes(tmp_path: Path, settings: Path) -> None:
    check = LayoutCheck(Sandbox(tmp_path))
    write(settings, LISTED)
    check.finish("a run")


def test_a_run_that_adds_a_key_path_the_list_lacks_fails(tmp_path: Path, settings: Path) -> None:
    write(settings, LISTED)
    check = LayoutCheck(Sandbox(tmp_path))
    write(settings, UNLISTED)
    message = failure(check)
    # It names only the key path the run added, and the list to add it to.
    assert "list doesn't have: claudeCode.folders.<folder>.rules. " in message, message
    assert "local-settings-json-1.txt" in message, message


def test_what_the_test_writes_during_a_run_isnt_the_runs(tmp_path: Path, settings: Path) -> None:
    check = LayoutCheck(Sandbox(tmp_path))
    with check.test_writes():
        write(settings, UNLISTED)
    check.finish("a run")


def test_what_a_run_wrote_before_the_test_wrote_is_still_the_runs(
    tmp_path: Path, settings: Path
) -> None:
    check = LayoutCheck(Sandbox(tmp_path))
    write(settings, UNLISTED)
    with check.test_writes():
        write(settings, {**UNLISTED, "updates": {"checkEveryHours": 6}})
    assert "claudeCode.folders.<folder>.rules" in failure(check)


@pytest.mark.parametrize(
    ("version", "said"),
    [(7, "schemaVersion 7, which has no layout list"), ("1", 'schemaVersion "1", which isn\'t')],
)
def test_a_run_that_writes_a_layout_version_with_no_list_fails(
    tmp_path: Path, settings: Path, version: object, said: str
) -> None:
    # Even with no new key path.
    check = LayoutCheck(Sandbox(tmp_path))
    write(settings, {**BEFORE, "schemaVersion": version})
    assert said in failure(check)


def test_key_paths_name_made_up_names_and_declared_settings_by_placeholder() -> None:
    part = layouts.part_named("local-settings.json")
    data = {
        "schemaVersion": 1,
        "devHome": {"folder": "C:/dev-home"},
        "updates": {"installAutomatically": {"$state": "default"}},
        "claudeCode": {"folders": {"~/.claude-x": {"setUp": {"$state": "remind", "on": "x"}}}},
        "skills": {"tidy": {"preferences": {"short": False}, "addToAgents": True}},
    }
    paths = layouts.key_paths(data, part, {"devHome.folder", "updates.installAutomatically"})
    assert paths == {
        "schemaVersion",
        "<setting>",
        "<setting>.$state",
        "claudeCode.folders.<folder>.setUp.$state",
        "claudeCode.folders.<folder>.setUp.on",
        "skills.<skill>.preferences.<preference>",
        "skills.<skill>.addToAgents",
    }
