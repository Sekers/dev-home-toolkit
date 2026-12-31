"""The Python scripts and the skills that run them, read without running anything: the skills'
shared scripts in templates/skills/_shared/scripts/, the scripts in a skill's own folder, the
entry points in the root, and the code they load from internal/shared/."""

import ast
import json
import re
import runpy
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

import build_skills
from helpers import (
    REPO_ROOT,
    SHARED_SKILL_SCRIPTS,
    find_changes_or_network_use,
    find_process_wide_changes,
    non_standard_imports,
)
from read_only_launcher import PROGRAMS, allowed_command, split_command_line

SCRIPTS = REPO_ROOT / "templates" / SHARED_SKILL_SCRIPTS
SKILLS = REPO_ROOT / "templates" / "skills"
SHARED = REPO_ROOT / "internal" / "shared"
ENTRY_POINTS = [REPO_ROOT / "setup.py", REPO_ROOT / "sync.py", REPO_ROOT / "update.py"]


def scripts() -> list[Path]:
    return sorted(SCRIPTS.glob("*.py"))


def shared_modules() -> list[Path]:
    """The scripts' code in internal/shared/, its subfolders such as agents/ included."""
    return sorted(SHARED.rglob("*.py"))


def skill_scripts() -> list[Path]:
    """The scripts in a skill's own folder, which only that skill runs."""
    return sorted(SKILLS.glob("*/*.py"))


def python_files() -> list[Path]:
    """Every Python file that people or skills run."""
    return scripts() + skill_scripts() + shared_modules() + ENTRY_POINTS


def repo_path(path: Path) -> str:
    return path.relative_to(REPO_ROOT).as_posix()


def skills() -> list[Path]:
    """Each skill, as setup sees one: a folder with a SKILL.md."""
    return sorted(folder for folder in SKILLS.iterdir() if (folder / "SKILL.md").is_file())


def skill_text(skill: Path) -> str:
    """The text agents get for a skill, before setup fills in this PC's part: its built copy."""
    return (skill / "built" / "SKILL.md").read_text(encoding="utf-8")


def markdown(skill: Path) -> dict[str, str]:
    """The text of each Markdown file agents get for a skill, by name (see skill_text)."""
    texts = {file.name: file.read_text(encoding="utf-8") for file in sorted(skill.glob("*.md"))}
    return {**texts, "SKILL.md": skill_text(skill)}


def skills_that_sync() -> list[Path]:
    """Each skill that works in dev-home, so starts with prepare.py's sync."""
    return [s for s in skills() if "prepare.py" in skill_text(s)]


@pytest.mark.parametrize("skill", skills(), ids=lambda p: p.name)
def test_each_built_copy_is_what_build_skills_makes(skill: Path) -> None:
    current = build_skills.built_text(REPO_ROOT, skill) == skill_text(skill)
    assert current, (
        f"{repo_path(skill)}/built/SKILL.md isn't what build-skills makes. If the skill's "
        "SKILL.md, a passage, or a phrase changed, run: uv run --directory development tasks.py "
        "build-skills. If the copy was edited by hand, move the change into one of those first, "
        "then run it with --force."
    )
    built = [path.name for path in (skill / "built").iterdir()]
    assert built == ["SKILL.md"], "only the built copy goes in built/"


def passages_in(skill: Path) -> set[str]:
    """The passages a skill's SKILL.md takes, by name."""
    text = (skill / "SKILL.md").read_text(encoding="utf-8")
    return {name for _, name in build_skills.PASSAGE.findall(text)}


def test_every_passage_and_phrase_is_used() -> None:
    folder = REPO_ROOT / build_skills.SHARED_TEXT
    passages = {path.stem: path.read_text(encoding="utf-8") for path in folder.glob("*.md")}
    assert set().union(*(passages_in(skill) for skill in skills())) == set(passages)
    defaults = build_skills.phrases_in(folder / build_skills.PHRASES)
    marked = {name for text in passages.values() for name in build_skills.PHRASE.findall(text)}
    assert set(defaults) <= marked
    for skill in skills():
        own = build_skills.phrases_in(skill / build_skills.PHRASES)
        text = "".join(passages[name] for name in passages_in(skill))
        assert set(own) <= set(build_skills.PHRASE.findall(text)), f"{skill.name}: unused"
        same = {name for name, words in own.items() if defaults.get(name) == words}
        assert same == set(), f"{skill.name}: the same as the default"


def test_each_skill_has_the_passages_its_kind_needs() -> None:
    # So that a new skill can't leave out a rule the others keep: how to run commands in dev-home
    # and what the lines of its start-up command mean, for one that syncs, and when it may commit,
    # for one that takes any of those rules.
    syncs = {
        "running-commands",
        "dev-home-sessions",
        "missing-python",
        "reload-line",
        "repeating-lines",
        "unsigned-commits",
    }
    commits = {"commit-rules-opening", "commit-rules", "sync-lines", "after-commit-lines"}
    folder = REPO_ROOT / build_skills.SHARED_TEXT
    assert {path.stem for path in folder.glob("*.md")} == syncs | commits
    for skill in skills():
        taken = passages_in(skill)
        assert taken & syncs == (syncs if skill in skills_that_sync() else set()), skill.name
        assert taken & commits in (set(), commits), skill.name


def frontmatter(skill: Path) -> dict[str, str]:
    """A skill's frontmatter, field by field, each value as written."""
    text = skill_text(skill)
    block = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    assert block, f"{skill.name} has no frontmatter"
    fields = [line.split(":", 1) for line in block.group(1).splitlines()]
    return {name.strip(): value.strip() for name, value in fields}


def preferences(skill: Path) -> dict[str, dict[str, Any]]:
    """What a skill declares for each of its preferences, by name."""
    path = skill / "dev-home-skill.json"
    data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    found: dict[str, dict[str, Any]] = data.get("preferences", {})
    return found


def parse(path: Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def lines_of(nodes: list[ast.AST], source: Path) -> list[str]:
    text = source.read_text(encoding="utf-8").splitlines()
    numbers = [getattr(node, "lineno", 0) for node in nodes]
    return [f"{source.name}:{n}: {text[n - 1].strip()}" for n in numbers]


@pytest.mark.parametrize("script", scripts(), ids=lambda p: p.name)
def test_each_script_lists_exactly_the_skills_that_run_it(script: Path) -> None:
    # So whoever changes the script knows what depends on it. A skill runs it when any of the
    # skill's files holds its path.
    match = re.search(r"^Called by: (.+)$", script.read_text(encoding="utf-8"), re.MULTILINE)
    listed = sorted(re.split(r",\s*", match.group(1).strip())) if match else []
    needle = "{{SHARED_SKILL_SCRIPTS_DIR}}/" + script.name
    callers = sorted(
        skill.name
        for skill in skills()
        if any(needle in f.read_text(encoding="utf-8") for f in skill.rglob("*") if f.is_file())
    )
    assert listed == callers, f'"Called by: {", ".join(listed)}", but run by: {callers}'


@pytest.mark.parametrize("skill", skills(), ids=lambda p: p.name)
def test_each_shared_script_command_is_stamped(skill: Path) -> None:
    # Each carries the skill's own name and stamp, which the scripts check against the skill on
    # disk. A skill that runs no shared script, such as think-it-through, has none to stamp.
    text = skill_text(skill)
    prefix = "{{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/"
    commands = set(re.findall(rf"`({re.escape(prefix)}[^`]*)`", text))
    assert commands or skill not in skills_that_sync(), f"{skill.name} runs no shared script"
    for command in commands:
        script = command[len(prefix) :].split(" ")[0]
        assert (SCRIPTS / script).is_file(), f"{skill.name} runs {script}, which doesn't exist"
        assert f" --skill {skill.name} --stamp {{{{SKILL_STAMP}}}}" in command, command


# Samples for the searches below: each line in a "found" list must be found, and nothing in a
# "not found" list.
CHANGES = [
    "import socket\nsocket.create_connection(('example.com', 80))",
    "from socket import socket",
    "from urllib.request import urlopen",
    "import tempfile",
    "os.remove('x')",
    "os.system('git fetch')",
    "shutil.rmtree('x')",
    "Path('x').write_text('y')",
    "Path('x').replace('y')",
    "open('x', 'w')",
    "subprocess.run(['git', 'fetch'])",
    "run_git('fetch', 'origin')",
    "run_git('remote', 'add', 'x', 'y')",
    "run_git('rev-list', '--output=x', 'HEAD')",
    "run_git('--no-optional-locks', 'log', '--output=x')",
    "os.environ['X'] = '1'",
    "os.environ.update(X='1')",
    "ctypes.windll.kernel32.DeleteFileW('x')",
    "ctypes.WinDLL('kernel32').DeleteFileW('x')",
    "ctypes.WinDLL('kernel32').GetComputerNameW(b, s)",
    "exec('x')",
    "importlib.import_module('socket')",
    "import importlib\nimportlib.import_module('socket')",
    "import io\nio.FileIO('x', 'w')",
    "import json\njson.dump({}, f)",
    "import os as o\no.remove('x')",
    "write = os",
    "getattr(shutil, 'rmtree')('x')",
    "from os import remove",
    "from shutil import *",
    "from . import facts",
    "subprocess.Popen(['git', 'status'])",
    "def run_gh(gh, text):\n    return subprocess.run([gh, 'issue', 'close', text])",
    "def run_gh(gh, text):\n    return subprocess.run(text)",
    "def run_gh(gh, path):\n    return subprocess.run([gh, 'api', 'graphql', '--input', path])",
    "sys.modules['os'].remove('x')",
    "sys.modules.get('os')",
    "kernel32 = ctypes.WinDLL('kernel32')\nkernel32.DeleteFileW('x')",
    "Path('x').copy('y')",
    "Path('x').move_into('y')",
    "Path('x').open('w')",
    "text.title()",
    "getattr(Path('x'), 'write_text')('y')",
    "write = open\nwrite('x', 'w')",
    "__builtins__.open('x', 'w')",
    "env = os.environ\nenv['X'] = '1'",
    "os.environ.copy()",
    "for p in map(Path.unlink, files):\n    pass",
    "write = Path('x').write_text\nwrite('y')",
    "move = Path('x').replace\nmove('y')",
]
READS = [
    "import os, re, subprocess",
    "from urllib.parse import quote",
    "from pathlib import Path",
    "os.environ.get('X')",
    "x = os.environ['X'] if 'X' in os.environ else ''",
    "env = os.environ | {'X': '1'}",
    "os.path.abspath('x')",
    "shutil.which('git')",
    "Path('x').read_text()",
    "'a\\r\\n'.replace('\\r\\n', '\\n')",
    "import json\njson.loads('{}')",
    "import io\nisinstance(sys.stdout, io.TextIOWrapper)",
    "import importlib.util\nimportlib.util.spec_from_file_location('x', 'x.py')",
    "run_git('rev-parse', 'HEAD')",
    "run_git('remote', 'get-url', 'origin')",
    "run_git('cat-file', '--batch-check')",
    "import socket\nsocket.gethostname().split('.')[0].upper()",
    "def run_git(*args):\n    return subprocess.run(['git', *args])",
    "def run_gh(gh, q):\n"
    "    return subprocess.run([gh, 'api', 'graphql', '-H', NEW_IDS, '-f', f'query={q}'])",
    "sys.modules[spec.name] = module",
    "print(done.returncode, done.stdout)",
    "sorted(names, key=str.lower)",
    "@dataclass\nclass Place:\n    url: str\n\nprint(Place('x').url)",
]
PROCESS_WIDE = [
    "os.environ['X'] = '1'",
    "os.chdir('x')",
    "sys.path.insert(0, 'x')",
    "sys.stdout.reconfigure(encoding='utf-8')",
    "sys.modules['x'] = None",
    "sys.stdout = None",
]
PROCESS_READS = [
    "x = os.environ.get('X')",
    "print(sys.path)",
    "if __name__ == '__main__':\n    sys.stdout.reconfigure(encoding='utf-8')",
]


def found_lines(search: Callable[[ast.Module], list[ast.AST]], samples: list[str]) -> list[str]:
    return [s for s in samples if search(ast.parse(s))]


def test_the_search_for_changes_and_network_use_finds_each_kind_and_no_reads() -> None:
    assert found_lines(find_changes_or_network_use, CHANGES) == CHANGES
    assert found_lines(find_changes_or_network_use, READS) == []


def test_the_search_for_process_wide_changes_finds_each_kind_and_no_reads() -> None:
    assert found_lines(find_process_wide_changes, PROCESS_WIDE) == PROCESS_WIDE
    assert found_lines(find_process_wide_changes, PROCESS_READS) == []


# The scripts each script that only reports loads into its own process, and whose names it may
# read.
ISSUE_STATUS = SKILLS / "handoff" / "issue_status.py"
MATCH_HANDOFF = SKILLS / "handoff" / "match_handoff.py"
LOADS = {
    "issue_status.py": [SCRIPTS / "facts.py"],
    "match_handoff.py": [SCRIPTS / "facts.py", ISSUE_STATUS],
}


@pytest.mark.parametrize(
    "script", [SCRIPTS / "facts.py", ISSUE_STATUS, MATCH_HANDOFF], ids=repo_path
)
def test_the_scripts_that_only_report_change_nothing_as_far_as_their_code_shows(
    script: Path,
) -> None:
    # Which is what lets a skill run them without asking first. Each may start only the programs
    # the launcher allows it: issue_status.py reaches the network only through gh api graphql,
    # with queries the tests that fake gh check.
    loads = [parse(loaded) for loaded in LOADS.get(script.name, [])]
    found = find_changes_or_network_use(parse(script), PROGRAMS[script.name], loads)
    assert lines_of(found, script) == [], (
        "Each line uses something the check doesn't allow. If it can't change anything or reach "
        "the network, add the name to REPORTING_NAMES, REPORTING_METHODS, or "
        "REPORTING_ATTRIBUTES in helpers.py, and say in the commit that it's a safety change."
    )


# The start of the one command gh may be given: a GraphQL query, whose IDs come in the new format.
GRAPHQL = ["gh", "api", "graphql", "-H", "X-Github-Next-Global-ID: 1", "-f"]


def test_a_script_may_start_only_its_own_programs() -> None:
    # facts.py may run git, but not gh, even through a function called run_gh.
    code = (
        "def run_gh(gh, q):\n"
        "    return subprocess.run([gh, 'api', 'graphql', '-H', NEW_IDS, '-f', f'query={q}'])"
    )
    assert find_changes_or_network_use(ast.parse(code), PROGRAMS["facts.py"])


@pytest.mark.parametrize(
    ("command", "programs", "allowed"),
    [
        (["C:/Git/cmd/git.exe", "rev-parse", "HEAD"], {"git"}, True),
        (["/usr/bin/git", "remote", "get-url", "origin"], {"git"}, True),
        (["git", "remote", "add", "x", "y"], {"git"}, False),
        (["git", "status"], {"git"}, False),
        (["git", "--no-optional-locks", "status", "--porcelain=v2"], {"git"}, True),
        (["git", "--no-optional-locks", "log", "--all"], {"git"}, True),
        (["git", "--no-optional-locks", "commit", "-m", "x"], {"git"}, False),
        (["git", "--no-optional-locks", "log", "--output=x"], {"git"}, False),
        (["git", "rev-list", "--output", "x", "HEAD"], {"git"}, False),
        ([*GRAPHQL, "query=query { viewer { login } }"], {"git", "gh"}, True),
        ([*GRAPHQL, "query=mutation { closeIssue }"], {"git", "gh"}, False),
        (["gh", "api", "graphql", "-f", "query=query { x }"], {"git", "gh"}, False),
        (["gh", "api", "graphql", "-H", "X: 1", "-f", "query=query { x }"], {"git", "gh"}, False),
        (["gh", "issue", "close", "1"], {"git", "gh"}, False),
        (["gh", "api", "graphql", "--input", "query.json"], {"git", "gh"}, False),
        ([*GRAPHQL[:-1], "-F", "query=@query.graphql"], {"git", "gh"}, False),
        ([*GRAPHQL, "query=query { x }", "-X", "PUT"], {"git", "gh"}, False),
        ([*GRAPHQL, "query=query { x }"], {"git"}, False),
        (["cmd.exe", "/c", "git rev-parse HEAD"], {"git"}, False),
    ],
    ids=[
        "git read",
        "git remote read",
        "git remote add",
        "git status",
        "git status with no optional locks",
        "git log with no optional locks",
        "git commit with no optional locks",
        "git log writing a file",
        "git rev-list writing a file",
        "gh query",
        "gh mutation",
        "gh query without the header",
        "gh query with another header",
        "gh issue close",
        "gh query from a file",
        "gh query from a file with -F",
        "gh with more options",
        "gh not allowed",
        "a shell",
    ],
)
def test_the_launcher_allows_only_git_reads_and_gh_queries_that_read(
    command: list[str], programs: set[str], allowed: bool
) -> None:
    assert allowed_command(command, programs) is allowed
    if sys.platform == "win32":
        # Where subprocess gives the audit event the command line it builds.
        assert allowed_command(subprocess.list2cmdline(command), programs) is allowed


def test_the_launcher_checks_the_program_subprocess_starts_not_just_the_first_word() -> None:
    # subprocess.run(["git", "rev-parse"], executable="other") starts other.
    command = ["git", "rev-parse", "HEAD"]
    assert allowed_command(command, {"git"}, "C:/Git/cmd/git.exe")
    assert not allowed_command(command, {"git"}, "C:/Windows/System32/cmd.exe")


@pytest.mark.parametrize(
    "words",
    [
        ["C:/Program Files/Git/cmd/git.exe", "rev-parse", "HEAD"],
        ["gh", "-f", 'query=query { r(owner: "you", name: "a b") }', "", 'a\\"b', "c:\\x\\"],
    ],
    ids=["spaces", "quotes, an empty word, and backslashes"],
)
def test_the_launcher_splits_a_windows_command_line_back_into_its_words(words: list[str]) -> None:
    assert split_command_line(subprocess.list2cmdline(words)) == words


def test_facts_changes_nothing_the_whole_process_shares() -> None:
    # prepare.py runs it inside its own process.
    facts = SCRIPTS / "facts.py"
    assert lines_of(find_process_wide_changes(parse(facts)), facts) == []


@pytest.mark.parametrize("module", shared_modules(), ids=repo_path)
def test_internal_shared_changes_nothing_the_whole_process_shares(module: Path) -> None:
    # prepare.py runs the sync inside its own process, and the sync runs update there too.
    assert lines_of(find_process_wide_changes(parse(module)), module) == []


@pytest.mark.parametrize("entry", ENTRY_POINTS, ids=repo_path)
def test_each_entry_point_runs_the_module_of_its_own_name(entry: Path) -> None:
    text = entry.read_text(encoding="utf-8")
    assert f'load("{entry.stem}").main(sys.argv[1:])' in text
    assert (SHARED / entry.name).is_file()


@pytest.mark.parametrize("skill", skills(), ids=lambda p: p.name)
def test_each_skill_pre_approves_each_script_it_runs_by_name_for_both_tools(skill: Path) -> None:
    # By the script's path, alone and with any arguments, so a change to a script's options
    # changes no pre-approval (decision 0094). And nothing else: no command's whole text, and no
    # script the skill doesn't run, so a skill that runs none pre-approves none. The commands may
    # be in any of the skill's files, as the handoff skill's update steps are.
    text = skill_text(skill)
    allowed = re.search(r'^allowed-tools:\s*"(.*)"\s*$', text, re.MULTILINE)
    approvals = re.findall(r"(Bash|PowerShell)\(([^)]*)\)", allowed.group(1) if allowed else "")
    steps = "\n".join(markdown(skill).values())
    commands = re.findall(r"`(\{\{PYTHON\}\}\s+-I\s[^`]*)`", steps)
    scripts = {" ".join(command.split()[:3]) for command in commands}
    expected = {
        (tool, script + ending)
        for script in scripts
        for tool in ("Bash", "PowerShell")
        for ending in ("", " *")
    }
    python = {(tool, rule) for tool, rule in approvals if rule.startswith("{{PYTHON}} ")}
    assert sorted(python) == sorted(expected)


@pytest.mark.parametrize("skill", skills(), ids=lambda p: p.name)
def test_a_skill_that_names_a_skill_command_says_how_each_agent_writes_one(skill: Path) -> None:
    # Once, as a paragraph of its own, which setup leaves out where every agent set up takes the
    # / the skills are written with. No other form is written anywhere but in the description,
    # which names every form (decision 0112).
    names = "|".join(re.escape(s.name) for s in skills())
    texts = markdown(skill)
    texts["SKILL.md"] = re.sub(r"\A---\n.*?\n---\n", "", texts["SKILL.md"], flags=re.DOTALL)
    everything = "\n".join(texts.values())
    named = re.search(rf"(?<![\w./}}~-])/(?:{names})\b", everything)
    paragraphs = texts["SKILL.md"].count("\n\n{{COMMAND_FORMS}}\n\n")
    assert paragraphs == (1 if named else 0), named
    assert everything.count("{{COMMAND_FORMS}}") == paragraphs
    assert not re.search(rf"[$@](?:{names})\b", everything)
    description = frontmatter(skill)["description"]
    assert not named or f"/{skill.name} or ${skill.name}" in description


CHOICE = re.compile(r"\{\{IF (?:NOT )?([\w:-]+)\}\}|\{\{(ELSE|END)\}\}")


@pytest.mark.parametrize("skill", skills(), ids=lambda p: p.name)
def test_each_choice_in_a_skill_is_whole_and_names_a_preference_of_its_own(
    skill: Path,
) -> None:
    # Setup reports one it can't fill in only on an end user's PC (decision 0117). It names a
    # yes-or-no preference, or one option of a single-select, as offerUpdates:stopping.
    declared = {
        name
        for name, entry in preferences(skill).items()
        if entry.get("type", "yes-no") == "yes-no"
    }
    one_of = {
        name: {f"{name}:{option}" for option in entry["options"]}
        for name, entry in preferences(skill).items()
        if entry.get("type") == "single-select"
    }
    declared = declared.union(*one_of.values())
    every: set[str] = set()
    for file in sorted(skill.rglob("*.md")):
        parts = [
            "IF" if name else part
            for name, part in CHOICE.findall(file.read_text(encoding="utf-8"))
        ]
        assert re.fullmatch(r"(IF (ELSE )?END )*", "".join(f"{part} " for part in parts)), file
        named = {name for name, _ in CHOICE.findall(file.read_text(encoding="utf-8")) if name}
        assert named <= declared, (file, named)
        every |= named
    # One whose text depends on an option has text for each, so none leaves a gap.
    for options in one_of.values():
        assert not every & options or options <= every, options - every


def test_finds_the_skills_that_sync() -> None:
    # So the tests that check only those can't pass by finding none.
    assert {"dev-home", "handoff", "knowledge"} <= {s.name for s in skills_that_sync()}


# The standard fields, and each agent's own field a skill here uses, which no other agent reads
# differently (skills.md, and decision 0095). Add one only after checking that.
FRONTMATTER_FIELDS = {
    "name",
    "description",
    "allowed-tools",
    "disable-model-invocation",
    "argument-hint",
}


@pytest.mark.parametrize("skill", skills(), ids=lambda p: p.name)
def test_each_skill_uses_only_frontmatter_fields_checked_for_every_agent(skill: Path) -> None:
    assert set(frontmatter(skill)) <= FRONTMATTER_FIELDS, frontmatter(skill)


@pytest.mark.parametrize("skill", skills(), ids=lambda p: p.name)
def test_a_skill_only_typed_in_claude_code_is_only_typed_in_codex_too(skill: Path) -> None:
    # Claude Code reads disable-model-invocation, and Codex its agents/openai.yaml, so a skill
    # that's only ever typed needs both (decision 0095).
    typed_only = frontmatter(skill).get("disable-model-invocation") == "true"
    codex_file = skill / "agents" / "openai.yaml"
    codex_typed_only = codex_file.is_file() and re.search(
        r"^policy:\n  allow_implicit_invocation: false$",
        codex_file.read_text(encoding="utf-8"),
        re.MULTILINE,
    )
    assert typed_only == bool(codex_typed_only), skill.name


def test_think_it_through_is_only_typed_and_hints_at_fresh() -> None:
    # A fresh run starts several agents, so no agent starts the skill on its own (decision 0095).
    fields = frontmatter(SKILLS / "think-it-through")
    assert fields["disable-model-invocation"] == "true"
    assert fields["argument-hint"] == '"[fresh] [what to think through]"'


def test_the_pre_commit_change_check_runs_when_asked_or_set_to_and_reports_in_fixed_words() -> None:
    # Every commit gets a check unless the end user turns off the skill's preference, whose
    # always-on line names the report (decision 0107).
    name, report = "pre-commit-change-check", "Pre-commit change check"
    text = skill_text(SKILLS / name)
    description = frontmatter(SKILLS / name)["description"]
    assert "Use when the user, or a rule of theirs, asks for this check" in description
    rules = REPO_ROOT / "templates" / "operating-rules" / "operating-rules.md"
    marker = f"<!-- skill: {name}, preference: runBeforeCommit -->"
    line = rules.read_text(encoding="utf-8").split(marker)[1]
    assert f'without its "{report}" report' in " ".join(line.split()), line
    assert preferences(SKILLS / name)["runBeforeCommit"]["default"] is True
    assert f"**{report}: full**" in text and '"fixes only"' in text and '"skipped"' in text
    # The report says what the statements were compared with and what the code was run on, so
    # "full" can't mean the code was only reread.
    assert "- The change: went through <which files> piece by piece" in text
    assert "- Code run: <" in text and '"only read, because <why>"' in text
    assert "- The wording, last: compared each statement in <which files" in text
    # Fixing is a step of its own, which runs fixed code again, and the wording comes after it,
    # since a fix can make wording wrong. It's gone over once, so no earlier step asks for it.
    prose = " ".join(text.split())
    fixes, wording = prose.index("4. **The fixes.**"), prose.index("5. **The wording, last.**")
    assert fixes < prose.index("run fixed code again") < wording
    assert "every statement" not in prose[:wording] and "each statement" not in prose[:wording]
    assert "if that changes code, repeat this step" in prose[wording:]
    # That look can lead to a fix that needs running too, so the script goes only after it.
    assert prose.index("delete the throwaway script") > wording
    # Agents write a new commit message with the report, so the report says a message was checked
    # only when there already was one.
    assert "and its commit message if it already has one" in prose
    assert "and the commit message if there already was one>" in text
    page = (REPO_ROOT / "docs" / "skills" / f"{name}.md").read_text(encoding="utf-8")
    for word in ("full", "fixes only", "skipped"):
        assert f"**{report}: {word}**" in page, word
    assert '"Code run" line' in page and '"The wording, last" line' in page


@pytest.mark.parametrize("skill", skills_that_sync(), ids=lambda p: p.name)
def test_each_skill_that_syncs_pre_approves_its_sync_commands_for_both_tools(skill: Path) -> None:
    # A commit message differs every time, so these end in a wildcard.
    text = skill_text(skill)
    allowed = re.search(r'^allowed-tools:\s*"(.*)"\s*$', text, re.MULTILINE)
    approvals = allowed.group(1) if allowed else ""
    prefix = "{{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py"
    assert re.search(rf"`{re.escape(prefix)} --message ", text), f"{skill.name} never commits"
    for tool in ("Bash", "PowerShell"):
        assert f"{tool}({prefix})" in approvals, f"{tool} plain sync"
        assert f"{tool}({prefix} *)" in approvals, f"{tool} sync that commits"


# Codex takes a command apart into words before it matches a rule, and runs the command inside
# its sandbox when it can't. On Windows, its PowerShell splitter refuses an unquoted word that
# holds @, or that starts with a digit but isn't a whole number. On macOS and Linux, its bash and
# zsh splitter refuses $ and backticks, even in double quotes (shell-command/src/command_safety/
# powershell_tree_sitter.rs and shell-command/src/bash.rs, at rust-v0.170.0; decision 0094).
# This takes the stricter of the two: an unquoted word of letters, digits, and / . _ : = - that
# starts with neither = nor, unless it's a whole number, a digit, and isn't a PowerShell
# parameter with a value after a colon; text in single quotes; or text in double quotes with no
# $, backtick, or backslash.
CODEX_WORD = r"""(?:'[^']*'|"[^"$`\\]*"|0|[1-9][0-9]*|(?!-[^-\s]\S*:)[A-Za-z/._:-][\w/.:=-]*)"""
CODEX_COMMAND = re.compile(rf"{CODEX_WORD}(?:\s+{CODEX_WORD})*", re.ASCII)
# Characters PowerShell reads as quotes or dashes, which make Codex refuse the whole command.
LOOKALIKES = "\u2018\u2019\u201c\u201d\u2013\u2014\u2015"
# What setup fills in, in the forms it writes: forward-slash paths of the characters its folder
# check allows, and a stamp, s and 12 hex digits (test_setup.py checks both).
FILLED_TOOLKIT = "C:/Users/you/dev-home-toolkit"
FILLED = {
    "{{PYTHON}}": f"{FILLED_TOOLKIT}/internal/.python/python.exe",
    "{{TOOLKIT_DIR}}": FILLED_TOOLKIT,
    "{{SHARED_SKILL_SCRIPTS_DIR}}": f"{FILLED_TOOLKIT}/internal/.generated/skills/_shared/scripts",
    "{{SKILL_DIR}}": f"{FILLED_TOOLKIT}/internal/.generated/skills/handoff",
    "{{CONTENT_DIR}}": "C:/Users/you/dev-home",
    "{{SKILL_STAMP}}": "s0a1b2c3d4e5f",
}


def codex_can_split(command: str) -> bool:
    """Whether Codex can take command apart into plain words, so that a rule can match it, with
    setup's placeholders filled in and each <placeholder> an agent fills in taken as a word."""
    for placeholder, value in FILLED.items():
        command = command.replace(placeholder, value)
    command = re.sub(r"<[^<>]*>", "x", command)
    return not any(c in command for c in LOOKALIKES) and bool(CODEX_COMMAND.fullmatch(command))


@pytest.mark.parametrize(
    ("command", "splits"),
    [
        ("{{PYTHON}} -I {{TOOLKIT_DIR}}/x.py --stamp {{SKILL_STAMP}} skills", True),
        ("x.exe --stamp 0a1b2c3d4e5f", False),
        ("gh label list --limit 100", True),
        ("x.exe 0123", False),
        ('x.exe --message "sync: <what changed>" "<path>"', True),
        ('x.exe --message "a $b"', False),
        ('x.exe --message "a `x` b"', False),
        ('x.exe --message "a\\b"', False),
        ("x.exe --configure '<name>=<value>' 'a $b'", True),
        ("C:/a@b/x.exe", False),
        ("x.exe -Path:C:/x", False),
        ("x.exe =x", False),
        ("x.exe a,b", False),
        ("x.exe ~/x", False),
        ("x.exe a\u2013b", False),
        ('x.exe a"b"', False),
    ],
)
def test_the_check_for_what_codex_can_split_refuses_what_codex_refuses(
    command: str, splits: bool
) -> None:
    assert codex_can_split(command) is splits


def given_commands() -> list[str]:
    """Each command the skills, the operating rules, and the files setup writes in dev-home give
    agents to run, with the file it's in: every one in backticks that starts with {{PYTHON}} -I,
    or with gh."""
    templates = REPO_ROOT / "templates"
    files = [
        *sorted((templates / "operating-rules").glob("*.md")),
        *sorted((templates / "dev-home").rglob("*.md")),
    ]
    texts = {repo_path(file): file.read_text(encoding="utf-8") for file in files}
    for skill in skills():
        texts |= {f"{skill.name}/{name}": text for name, text in markdown(skill).items()}
    pattern = r"`((?:\{\{PYTHON\}\}\s+-I|gh)\s[^`]*)`"
    return [
        f"{where}: {command}"
        for where, text in texts.items()
        for command in re.findall(pattern, text)
    ]


def test_codex_can_split_each_command_agents_are_given() -> None:
    # So that its command rules can match each one, in every shell (decision 0094).
    commands = given_commands()
    assert len(commands) > 10, commands
    refused = [entry for entry in commands if not codex_can_split(entry.split(": ", 1)[1])]
    assert refused == []


@pytest.mark.parametrize("skill", skills_that_sync(), ids=lambda p: p.name)
def test_each_skill_that_syncs_passes_repeating_lines_on_with_one_shared_bullet(
    skill: Path,
) -> None:
    # Word for word the same in every skill, and once per session, since an UPDATE, NEW, LARGE,
    # or LONG line can repeat on every sync (decisions 0036, 0065, and 0088).
    words = " ".join(skill_text(skill).split())
    shared = (
        "- `UPDATE`, `NEW`, `LARGE`, and `LONG`: tell the user each such line once per session,"
        " as its own line, and continue."
    )
    assert shared in words
    for word in ("UPDATE", "NEW", "LARGE", "LONG"):
        assert f"- `{word}`:" not in words


def test_dev_home_sync_names_what_is_still_waiting_even_if_told_earlier() -> None:
    # An end user who runs /dev-home sync asked where things stand, so it names what's still
    # waiting even when told earlier.
    words = " ".join(skill_text(SKILLS / "dev-home").split())
    assert (
        "name what any `UPDATE` (dev-home-toolkit), `NEW` (this PC's setup), or `LARGE` (your"
        " rules' size) line says is still waiting, even if told earlier this session, without"
        " asking again." in words
    )


def test_handoff_environment_edits_follow_evidence_not_session_location() -> None:
    # The current computer names the default subsection, but doesn't own it: reliable evidence
    # about another environment must be usable without permitting guesses across environments.
    text = skill_text(SKILLS / "handoff")
    words = " ".join(text.split())
    assert "Only edit the subsection for the environment you're in." not in words
    assert (
        "A session may edit any environment's subsection only when it has reliable evidence"
        in words
    )
    assert "Never infer one environment's state from another." in words
    assert "not an ownership boundary" in words
    assert "current environment's subsection" in words


def test_an_update_writes_an_environments_steps_where_a_read_there_looks() -> None:
    # A read gives only the steps under this environment's heading in HANDOFF.md that start with
    # the words an update writes, so the skill's two files must agree on both. Decision 0105 says
    # what each limit on what an update writes, changes, and keeps is for.
    folder = SKILLS / "handoff"
    read = " ".join(skill_text(folder).split())
    update = " ".join((folder / "update-issue.md").read_text(encoding="utf-8").split())
    assert "its own bullet in that environment's subsection, starting `Before work here:`" in read
    assert (
        "Next, give each item starting `Before work here:` in the current environment's"
        " subsection under Environments, and no other environment's." in read
    )
    assert "because of this session's work, or of a newer commit: its own" in update
    assert (
        "its own `Before work here:` bullet at the end of that environment's subsection in"
        " `HANDOFF.md`, never in the environment's file, for each environment that needs it or may"
        " need it and has a subsection" in update
    )
    assert "write the step as a check first: what to look at there" in update
    assert "step done in its environment, or found not needed there" in update
    assert "When this environment has no subsection, add its heading" in update
    assert "Each `Before work here:` bullet stays under the heading too, whole" in update
    assert "only to add these bullets and to fix or remove older ones it makes wrong" in update
    assert "leave the facts the step will change, such as where a program is, as they are" in update
    assert "Keep a finished step's bullet only when every session there needs the step" in update


def test_an_update_and_an_audit_number_their_questions_by_one_rule() -> None:
    # Three steps ask a series of questions: an update's ending, and an audit's while its second
    # agent runs and after its report. Decision 0106 has each follow the one section that says how
    # to count, order, and number them, so none says it a second way.
    folder = SKILLS / "handoff"
    text = (folder / "update-issue.md").read_text(encoding="utf-8")
    title = "Asking the questions waiting"
    before, section = text.split(f"### {title}\n")
    section = section.split("\n### Ending an update\n")[0]
    after = (folder / "audit.md").read_text(encoding="utf-8")
    rule, update, audit = (" ".join(part.split()) for part in (section, before, after))
    assert f'Then ask the questions waiting, as "{title}" below says:' in update
    assert (
        f'ask those questions as "{title}" says, adding that the audit may bring more, and'
        " commit each answer's change" in audit
    )
    assert f'Then ask, as "{title}" says: first each held question' in audit
    assert "ask one per message, as its last line, each after the last is answered" in rule
    assert "`**Question <n> of <total>**`" in rule
    assert "`**Question 2 of 4, follow-up**`" in rule
    assert "count on with the new total, never from 1 again" in rule
    for steps in (update, audit):
        assert "one per message" not in steps and "how many are coming" not in steps
    # Text for the project is checked before it's shown, in a bullet that covers every move.
    assert (
        "- To move an item into the project's files, draft the text without asking first" in update
    )
    assert "Before showing it, check each claim against what it's based on" in update
    assert "Edits that belong in one commit count as one question" in update
    assert "ask to commit and push as one follow-up" in update


def test_the_dev_home_skill_changes_settings_only_through_setup() -> None:
    # The person's yes in chat to the exact preview is the approval, as for a commit.
    text = skill_text(SKILLS / "dev-home")
    configure = "{{PYTHON}} -I {{TOOLKIT_DIR}}/setup.py --configure"
    commands = re.findall(rf"`({re.escape(configure)}[^`]*)`", text)
    assert f"{configure} '<name>=<value>' --what-if" in commands, commands
    assert f"{configure} '<name>=<value>'" in commands, commands
    assert "local-settings.json" in text and "never edit a settings file yourself" in text


def test_the_handoff_skill_checks_issue_links_with_its_script_alone() -> None:
    # One gh request for every link, in place of a gh issue view for each. The update steps that
    # run it are in update-issue.md.
    folder = SKILLS / "handoff"
    steps = (folder / "update-issue.md").read_text(encoding="utf-8")
    assert "`{{PYTHON}} -I {{SKILL_DIR}}/issue_status.py`" in steps
    assert all("gh issue view" not in text for text in markdown(folder).values())


def test_the_handoff_skill_adds_only_topics_facts_has_and_points_to_its_steps_file() -> None:
    # Changing the handoff step 1 adds the local-work topic to Read step 2's command for update
    # and audit (decision 0103), and step 3 says when to read the steps file, which a read reuses
    # until a RELOAD (decision 0104).
    folder = SKILLS / "handoff"
    words = " ".join(skill_text(folder).split())
    added = re.search(
        r"For `update` and `audit`, add `([a-z -]+)` to the end of step 2's command\.", words
    )
    assert added, "Changing the handoff step 1 no longer says which topics to add"
    tree = parse(SCRIPTS / "facts.py")
    topics = next(
        ast.literal_eval(node.value)
        for node in tree.body
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "TOPICS"
    )
    assert added.group(1).split() == ["local-work"]
    assert set(added.group(1).split()) <= set(topics)
    assert "also read all of `{{SKILL_DIR}}/update-issue.md` in the same turn" in words
    assert "and for `audit`, all of `{{SKILL_DIR}}/audit.md` too" in words
    assert "no `RELOAD` line has come since that read" in words
    assert (folder / "update-issue.md").is_file() and (folder / "audit.md").is_file()


def test_the_handoff_skills_words_match_what_a_save_and_the_long_items_topic_read() -> None:
    # The skill says how an item names who it's from, which the save check reads (decision 0114),
    # and at what length its details move, which the audit's list reads too (decision 0042).
    handoffs = runpy.run_path(str(SHARED / "handoffs.py"))
    folder = SKILLS / "handoff"
    words = " ".join(skill_text(folder).split())
    steps = " ".join((folder / "update-issue.md").read_text(encoding="utf-8").split())
    audit = " ".join((folder / "audit.md").read_text(encoding="utf-8").split())
    for source in ("(the user)", "(agent, agreed)", "(agent)"):
        assert f"- `{source}`: " in words
        assert handoffs["SOURCE"].search(source), source
    assert "- `FIX`: nothing was committed." in words
    assert f"passes about {handoffs['MOST_WORDS']} words, move its details" in steps
    moves = f"move each item and each environment's subsection past {handoffs['MOST_WORDS']} words"
    assert moves in audit
    assert "facts.py --skill handoff --stamp {{SKILL_STAMP}} long-items`" in audit
    # The list ends an update, never as a question, and the line on a new session comes twice.
    assert "The ideas aren't a question: don't count them or wait for an answer" in steps
    assert steps.count("**Ready for a new session:**") == 3


def test_the_handoff_skills_leftover_files_bullet_is_the_one_facts_reads() -> None:
    # The skill gives the bullet an update writes, and facts.py finds the folder by it (decision
    # 0115). Nothing is deleted without a yes to a plan that names it.
    folder = SKILLS / "handoff"
    read = " ".join(skill_text(folder).split())
    steps = (folder / "update-issue.md").read_text(encoding="utf-8")
    pattern = next(
        ast.literal_eval(node.value.args[0])
        for node in parse(SCRIPTS / "facts.py").body
        if isinstance(node, ast.Assign)
        and getattr(node.targets[0], "id", "") == "LEFTOVER_FOLDER"
        and isinstance(node.value, ast.Call)
    )
    section = steps.split("\n## Leftover files\n")[1].split("\n## ")[0]
    found = re.search(pattern, section)
    assert found and found.group(1) == "temp/", "the bullet the steps give"
    words = " ".join(section.split())
    for key in ("`leftovers`", "`leftover`", "`leftover-gone`"):
        assert key in words
    assert "On a yes, delete only what the plan says to" in words
    assert "With no answer, change nothing." in words
    assert "Look for code first." in words
    assert 'which keeps its own list (see "Leftover files")' in read


@pytest.mark.parametrize("script", python_files(), ids=repo_path)
def test_each_script_uses_only_the_standard_library(script: Path) -> None:
    # People install only Python, and the development tools are importable when the tests run
    # them.
    assert non_standard_imports(parse(script)) == []


@pytest.mark.parametrize("script", python_files(), ids=repo_path)
def test_each_script_is_ascii(script: Path) -> None:
    text = script.read_bytes()
    assert text.isascii(), [n for n, line in enumerate(text.splitlines(), 1) if not line.isascii()]
