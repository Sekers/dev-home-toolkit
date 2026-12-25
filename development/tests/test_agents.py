"""Adding an agent (decision 0073, "Agents added later"): its entry in the table of agents and its
module are all setup needs to set it up. These tests add a made-up agent to a sandbox's copy, which
reads ~/.agents/skills as Codex does, as several of the agents that may come do.

The tests run in order and share the sandbox, so each one starts from where the one before it left
the made-up agent."""

import ast
import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from helpers import REPO_ROOT, Run, Sandbox, link_target, run_python, sandbox_for, write_text

pytestmark = pytest.mark.xdist_group("agents")

ENTRY = """
MADE_UP = Agent(
    "made-up",
    "Made-up",
    "folder",
    "Made-up",
    "madeUp.folders",
    ".made-up",
    "MADE_UP_HOME",
    ".agents/skills",
    shared=True,
    command="@",
)
AGENTS = (CLAUDE_CODE, CODEX, MADE_UP)
"""
MODULE = '''"""A made-up agent, whose settings file is JSON, with a list of folders, and
which reads the commands it runs without asking from a file."""

from pathlib import Path

from .. import json_settings
from ..settings_files import SettingsChange

RULES_FILE = "MADE-UP.md"
SETTINGS_FILE = "settings.json"
LOAD_ADVICE = ""
FOLDERS = ("folders",)


def yes_does(run, folders):
    return "A yes sets up Made-up, which shares ~/.agents/skills with Codex."


def agent_files(run, commands):
    return {Path("allowed.txt"): "".join(f"{' '.join(words)}\\n" for words in commands).encode()}


def rules_problem(folder):
    return ""


def allows(path, content_root):
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    return content_root in (json_settings.listed(text, FOLDERS) or [])


def check_settings(run, folder, content_root):
    path = folder / SETTINGS_FILE
    subject = f"Made-up settings in {folder.name}"
    if allows(path, content_root):
        return ("OK", subject)
    plan = json_settings.plan(path, [(FOLDERS, [content_root])])
    return SettingsChange(subject, path, "dev-home in folders", plan, "", "", "added dev-home")


def changes_to_remove(run, folder, content_root):
    path = folder / SETTINGS_FILE
    if not allows(path, content_root):
        return None
    plan = json_settings.plan_removal(path, [(FOLDERS, [content_root])])
    subject, need = f"Made-up settings in {folder.name}", "dev-home out of folders"
    return SettingsChange(subject, path, need, plan, "", "", "removed dev-home")
'''


def replace_once(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert text.count(old) == 1, (path, old)
    write_text(path, text.replace(old, new))


@pytest.fixture(scope="module")
def box(request: pytest.FixtureRequest) -> Iterator[Sandbox]:
    for box in sandbox_for(request, "agents"):
        agents = box.toolkit / "internal" / "shared" / "agents"
        table = agents / "__init__.py"
        replace_once(table, "\nAGENTS = (CLAUDE_CODE, CODEX)\n", ENTRY)
        replace_once(table, "import claude_code, codex\n", "import claude_code, codex, made_up\n")
        replace_once(table, "CODEX.id: codex}", "CODEX.id: codex, MADE_UP.id: made_up}")
        write_text(agents / "made_up.py", MODULE)
        (box.profile / ".made-up").mkdir()
        yield box


def answer(box: Sandbox, codex: bool, made_up: bool | None) -> Run:
    """Runs setup as a sync does, with these answers saved for the two agents that share a skills
    folder, or none for the made-up one."""
    path = box.toolkit / "local-settings.json"
    settings: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    settings["codex"] = {"homes": {"~/.codex": {"setUp": codex}}}
    settings.pop("madeUp", None)
    if made_up is not None:
        settings["madeUp"] = {"folders": {"~/.made-up": {"setUp": made_up}}}
    write_text(path, json.dumps(settings, indent=2) + "\n")
    return run_python(box, "setup.py", "--quiet")


def shared_link(box: Sandbox) -> Path | None:
    return link_target(box.profile / ".agents" / "skills" / "handoff")


def folders_allowed(box: Sandbox) -> list[str]:
    path = box.profile / ".made-up" / "settings.json"
    found: list[str] = json.loads(path.read_text(encoding="utf-8")).get("folders", [])
    return found


def command_forms(box: Sandbox) -> str:
    """What the handoff skill says first under Commands, before its first word on the command."""
    text = (box.generated / "skills" / "handoff" / "SKILL.md").read_text(encoding="utf-8")
    return text.split("\n## Commands\n\n")[1].split("The first word after `/handoff`")[0]


def commands_allowed(box: Sandbox) -> list[str]:
    text = (box.profile / ".made-up" / "allowed.txt").read_text(encoding="utf-8")
    return text.splitlines()


def test_setup_asks_about_an_added_agent_before_touching_its_folders(box: Sandbox) -> None:
    result = answer(box, codex=True, made_up=None)
    assert result.code == 0, str(result)
    assert result.has_line(
        r"^NEW\s+Setup has no answer yet about setting up Made-up, so it leaves the Made-up "
        r"folder .*\.made-up as it is\. "
    ), str(result)
    assert list((box.profile / ".made-up").iterdir()) == []
    # Nor do the skills say how an agent that isn't set up writes a skill command (decision 0112).
    assert command_forms(box) == (
        "In Codex, skill commands start with `$`: `/handoff next` is `$handoff next`. Tell the "
        "user that form, even where the words to say, or a line you pass on, have `/`. In files, "
        "keep `/`.\n\n"
    )


def test_a_yes_sets_an_added_agent_up_as_it_does_the_others(box: Sandbox) -> None:
    result = answer(box, codex=True, made_up=True)
    assert result.code == 0, str(result)
    rules = (box.profile / ".made-up" / "MADE-UP.md").read_text(encoding="utf-8")
    assert "Private repo: dev-home (rules loaded)" in rules and "Personal rule one." in rules
    assert folders_allowed(box) == [str(box.content)], str(result)
    assert shared_link(box) is not None, str(result)
    # It gets the commands the skills pre-approve too, in its own form, as Codex does in its rules
    # (decision 0094).
    commands = commands_allowed(box)
    rules = (box.profile / ".codex" / "rules" / "dev-home-toolkit.rules").read_text(
        encoding="utf-8"
    )
    assert "gh issue list" in commands and any("/sync.py" in line for line in commands), commands
    assert len(commands) == rules.count("prefix_rule("), rules
    wrote = r"^WROTE\s+Made-up's allowed\.txt in \.made-up: .*allowed\.txt\.$"
    assert result.has_line(wrote), str(result)
    assert command_forms(box).startswith(
        "In Codex, skill commands start with `$`: `/handoff next` is `$handoff next`. In Made-up, "
        "skill commands start with `@`: `/handoff next` is `@handoff next`. Tell the user that "
    )
    # The end user gets a place for that agent's own rules, and its row among the settings.
    assert (box.content / "rules" / "made-up" / "mine" / "my-rules.md").is_file(), str(result)
    listing = run_python(box, "setup.py", "--configure")
    assert listing.has_line(r"^\s+9\s+Made-up folders to set up\s+~/\.made-up: yes$"), str(listing)


def test_a_no_to_one_agent_keeps_the_skills_another_still_reads(box: Sandbox) -> None:
    result = answer(box, codex=False, made_up=True)
    assert result.code == 0, str(result)
    assert not (box.profile / ".codex" / "AGENTS.md").exists(), str(result)
    assert shared_link(box) is not None, str(result)
    # Nor does one with no answer yet lose them (decision 0054).
    result = answer(box, codex=False, made_up=None)
    assert result.code == 0, str(result)
    assert shared_link(box) is not None, str(result)


def test_a_no_to_every_agent_that_reads_a_skills_folder_removes_its_links(box: Sandbox) -> None:
    result = answer(box, codex=False, made_up=False)
    assert result.code == 0, str(result)
    assert result.has_line(
        r"^REMOVED\s+Link for Codex and Made-up, which you said no to: .*handoff$"
    ), str(result)
    assert shared_link(box) is None, str(result)
    assert not (box.profile / ".made-up" / "MADE-UP.md").exists(), str(result)
    assert not (box.profile / ".made-up" / "allowed.txt").exists(), str(result)
    assert folders_allowed(box) == [], str(result)
    # Every agent left takes the / the skills are written with, so they say nothing on it.
    assert command_forms(box) == ""
    # Claude Code, which reads its own skills folder, keeps everything.
    assert link_target(box.profile / ".claude" / "skills" / "handoff") is not None, str(result)


@pytest.mark.parametrize("module", ["setup.py", "configure.py"])
def test_setup_goes_through_the_table_and_names_no_agent(module: str) -> None:
    # What only one agent needs goes in its module, and setup calls it through code_for, so an
    # agent added later needs no change here (decision 0100).
    tree = ast.parse((REPO_ROOT / "internal" / "shared" / module).read_text(encoding="utf-8"))
    imported = {
        name.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("agents")
        for name in node.names
    }
    assert imported <= {"AGENTS", "Agent", "code_for", "recommended_code_for"}, imported
