"""tasks.py and its task run-checks: the checks AGENTS.md has agents run before a commit, picked
from what changed, and run."""

import subprocess
import sys
from pathlib import Path

import pytest

import run_checks
import tasks
from run_checks import DOCS_TESTS, FOUR_CHECKS, PROSE_TESTS

SKILL = "templates/skills/handoff/built/SKILL.md"
TEXT = (
    "---\n"
    "name: handoff\n"
    "description: Read or update the handoff.\n"
    "---\n"
    "\n"
    "# Handoff\n"
    "\n"
    "Run `{{TOOLKIT_DIR}}/sync.py --message <text>` to commit, then tell the user.\n"
    "\n"
    "```text\n"
    "a fenced command\n"
    "```\n"
)


def checks_for(texts: dict[str, tuple[str | None, str | None]]) -> tuple[str, ...]:
    """The checks run-checks picks when these files changed, given their texts before and after."""

    def lookup(path: str) -> tuple[str | None, str | None]:
        return texts.get(path, (None, None))

    return run_checks.choose(sorted(texts), lookup)[1]


def test_a_change_only_to_docs_runs_the_docs_tests() -> None:
    assert checks_for({"README.md": ("a", "b"), "docs/skills/handoff.md": ("a", "b")}) == (
        DOCS_TESTS
    )


def test_a_change_to_a_skills_prose_runs_the_tests_that_read_it() -> None:
    reworded = TEXT.replace("then tell the user", "then say so")
    assert checks_for({SKILL: (TEXT, reworded)}) == PROSE_TESTS
    assert checks_for({SKILL: (TEXT, reworded), "docs/skills/handoff.md": ("a", "b")}) == (
        PROSE_TESTS
    )


@pytest.mark.parametrize(
    "path",
    [
        "templates/skills/handoff/SKILL.md",
        "templates/skills/handoff/phrases.toml",
        "templates/skills/_shared/text/commit-rules.md",
        "templates/skills/_shared/text/phrases.toml",
    ],
)
def test_what_built_copies_are_made_from_counts_as_prose_unless_a_copy_changes_more(
    path: str,
) -> None:
    # What it changes shows in a built copy, and a test fails when one isn't current.
    reworded = TEXT.replace("then tell the user", "then say so")
    command = TEXT.replace("--message <text>", "--message <what>")
    assert checks_for({path: (TEXT, command)}) == PROSE_TESTS
    assert checks_for({path: (TEXT, reworded), SKILL: (TEXT, reworded)}) == PROSE_TESTS
    assert checks_for({path: (TEXT, command), SKILL: (TEXT, command)}) == FOUR_CHECKS


def test_line_endings_alone_leave_a_skills_change_prose() -> None:
    reworded = TEXT.replace("then tell the user", "then say so").replace("\n", "\r\n")
    assert checks_for({SKILL: (TEXT, reworded)}) == PROSE_TESTS


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("description: Read or update the handoff.", "description: Read the handoff."),
        ("--message <text>", "--message <what>"),
        ("{{TOOLKIT_DIR}}/sync.py", "{{CONTENT_DIR}}/sync.py"),
        ("a fenced command", "another fenced command"),
        ("then tell the user", "then run `git status`"),
        ("then tell the user", "then tell {{CONTENT_DIR}}"),
    ],
    ids=[
        "frontmatter",
        "backticks",
        "placeholder",
        "fenced-block",
        "new-backticks",
        "new-placeholder",
    ],
)
def test_a_skill_change_code_reads_runs_the_four_checks(old: str, new: str) -> None:
    assert old in TEXT
    assert checks_for({SKILL: (TEXT, TEXT.replace(old, new))}) == FOUR_CHECKS


def test_a_skill_added_or_deleted_runs_the_four_checks() -> None:
    assert checks_for({SKILL: (None, TEXT)}) == FOUR_CHECKS
    assert checks_for({SKILL: (TEXT, None)}) == FOUR_CHECKS


def test_finds_the_frontmatter_as_setup_does() -> None:
    # Setup finds the --- lines after a byte order mark and with spaces around them, so a change
    # to the description there is still a change to the frontmatter.
    loose = "\ufeff" + TEXT.replace("---\n", "--- \n")
    changed = loose.replace("description: Read or update", "description: Read")
    assert checks_for({SKILL: (loose, changed)}) == FOUR_CHECKS
    reworded = loose.replace("then tell the user", "then say so")
    assert checks_for({SKILL: (loose, reworded)}) == PROSE_TESTS


def test_a_skill_without_frontmatter_runs_the_four_checks() -> None:
    bare = TEXT.split("---\n", 2)[2]
    reworded = bare.replace("then tell the user", "then say so")
    assert checks_for({SKILL: (bare, reworded)}) == FOUR_CHECKS
    assert checks_for({SKILL: (TEXT, reworded)}) == FOUR_CHECKS


@pytest.mark.parametrize(
    "path",
    [
        "internal/shared/setup.py",
        "templates/skills/handoff/template.md",
        "templates/operating-rules/operating-rules.md",
        "development/tests/test_docs.py",
        "AGENTS.md",
    ],
)
def test_any_other_change_runs_the_four_checks(path: str) -> None:
    reworded = TEXT.replace("then tell the user", "then say so")
    assert checks_for({path: ("a", "b"), SKILL: (TEXT, reworded)}) == FOUR_CHECKS


def test_nothing_changed_runs_the_four_checks() -> None:
    assert checks_for({}) == FOUR_CHECKS


def test_the_reason_names_the_file_that_needs_the_four_checks() -> None:
    why, _ = run_checks.choose(["docs/a.md", "internal/shared/git.py"], lambda path: (None, None))
    assert why == "internal/shared/git.py changed, so this takes the four checks:"


def git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *args],
        cwd=repo,
        check=True,
        capture_output=True,
    )


def test_reads_staged_unstaged_untracked_and_deleted_files_against_the_last_commit(
    tmp_path: Path,
) -> None:
    repo = tmp_path / "repo"
    skill = repo / SKILL
    skill.parent.mkdir(parents=True)
    skill.write_text(TEXT, encoding="utf-8", newline="\n")
    for name in ("staged.md", "unstaged.md", "deleted.md"):
        (repo / "docs" / name).parent.mkdir(exist_ok=True)
        (repo / "docs" / name).write_text("before\n", encoding="utf-8", newline="\n")
    (repo / ".gitignore").write_text("ignored.md\n", encoding="utf-8", newline="\n")
    git(repo, "init", "--quiet")
    git(repo, "add", "--all")
    git(repo, "-c", "commit.gpgsign=false", "commit", "--quiet", "--message", "first")

    (repo / "docs" / "staged.md").write_text("after\n", encoding="utf-8", newline="\n")
    git(repo, "add", "docs/staged.md")
    (repo / "docs" / "unstaged.md").write_text("after\n", encoding="utf-8", newline="\n")
    (repo / "docs" / "deleted.md").unlink()
    (repo / "docs" / "new.md").write_text("new\n", encoding="utf-8", newline="\n")
    (repo / "ignored.md").write_text("ignored\n", encoding="utf-8", newline="\n")
    reworded = TEXT.replace("then tell the user", "then say so")
    skill.write_text(reworded, encoding="utf-8", newline="\n")

    paths = run_checks.changed_paths(repo)
    assert paths == [
        "docs/deleted.md",
        "docs/new.md",
        "docs/staged.md",
        "docs/unstaged.md",
        SKILL,
    ]
    texts = run_checks.texts_in(repo)
    assert texts(SKILL) == (TEXT, reworded)
    assert texts("docs/deleted.md") == ("before\n", None)
    assert texts("docs/new.md") == (None, "new\n")
    assert run_checks.choose(paths, texts)[1] == PROSE_TESTS


@pytest.fixture
def checks(tmp_path: Path) -> Path:
    """A folder of made-up checks, each a module: one that passes, one that fails, and one that
    never ends."""
    (tmp_path / "good.py").write_text("print('first')\nprint('== 3 passed ==')\n", "utf-8")
    (tmp_path / "bad.py").write_text(
        "import sys\nprint('what went wrong')\nprint('and where', file=sys.stderr)\nsys.exit(2)\n",
        "utf-8",
    )
    (tmp_path / "endless.py").write_text(
        "import threading\nprint('so far', flush=True)\nthreading.Event().wait()\n", "utf-8"
    )
    return tmp_path


def test_a_check_that_passes_shows_the_last_line_it_printed(
    checks: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (checks / "silent.py").write_text("", "utf-8")
    assert run_checks.run(["silent", "good --all"], checks)
    lines = capsys.readouterr().out.splitlines()
    assert lines == ["passed   good --all: 3 passed", "passed   silent", "Every check passed."]


def test_says_that_the_whole_test_run_takes_a_while_before_it_waits_for_it(
    checks: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Nothing else is printed for minutes. The quick checks are reported first.
    (checks / "pytest.py").write_text("print('3 passed')\n", "utf-8")
    assert run_checks.run(["pytest", "good"], checks)
    assert capsys.readouterr().out.splitlines() == [
        "passed   good: 3 passed",
        "running  pytest, which can take several minutes",
        "passed   pytest: 3 passed",
        "Every check passed.",
    ]


def test_a_check_that_fails_shows_all_it_printed_and_the_others_still_run(
    checks: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert not run_checks.run(["good", "bad", "no_such_module"], checks)
    lines = capsys.readouterr().out.splitlines()
    assert lines[0] == "FAILED   no_such_module" and "No module named no_such_module" in lines[1]
    assert lines[2] == "FAILED   bad" and sorted(lines[3:5]) == ["and where", "what went wrong"]
    assert lines[5:] == ["passed   good: 3 passed", "2 of 3 failed: no_such_module; bad"]


def test_a_check_that_never_ends_fails_at_the_deadline(
    checks: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert not run_checks.run(["endless"], checks, deadline=0.5)
    out = capsys.readouterr().out
    assert out.startswith("FAILED   endless, still running after 0.5 seconds\n"), out


@pytest.mark.parametrize(("passes", "code"), [(True, 0), (False, 1)])
def test_the_task_runs_what_it_picked_and_its_exit_code_says_whether_it_passed(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], passes: bool, code: int
) -> None:
    ran: list[tuple[str, ...]] = []

    def fake_run(checks: tuple[str, ...], folder: Path) -> bool:
        assert folder == Path(tasks.__file__).parent
        ran.append(checks)
        return passes

    monkeypatch.setattr(run_checks, "changed_paths", lambda root: ["docs/a.md"])
    monkeypatch.setattr(run_checks, "run", fake_run)
    assert tasks.main(["run-checks"]) == code
    assert ran == [DOCS_TESTS]
    assert capsys.readouterr().out.startswith("Only README.md or pages under docs/ changed")


def test_what_if_shows_each_check_as_a_command_and_runs_none(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def refuse(*args: object) -> bool:
        raise AssertionError("--what-if ran a check")

    monkeypatch.setattr(run_checks, "changed_paths", lambda root: ["docs/a.md"])
    monkeypatch.setattr(run_checks, "run", refuse)
    assert tasks.main(["run-checks", "--what-if"]) == 0
    shown = capsys.readouterr().out.splitlines()[1:]
    assert shown == ["uv run --directory development pytest tests/test_docs.py"]


def test_changes_git_cant_list_take_the_four_checks(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def fail(root: Path) -> list[str]:
        raise RuntimeError("git diff failed: not a git repository")

    monkeypatch.setattr(run_checks, "changed_paths", fail)
    assert tasks.main(["run-checks", "--what-if"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[0] == "git diff failed: not a git repository, so this takes the four checks:"
    assert len(out) == 1 + len(FOUR_CHECKS)


def test_each_task_has_a_module_and_help_lists_them_all() -> None:
    # Run as a developer runs it, in a process of its own.
    listed = subprocess.run(
        [sys.executable, tasks.__file__, "--help"], capture_output=True, encoding="utf-8"
    )
    assert listed.returncode == 0, listed.stderr
    for name in tasks.TASKS:
        assert name in listed.stdout
        assert (Path(tasks.__file__).parent / f"{name.replace('-', '_')}.py").is_file()


@pytest.mark.parametrize(
    "argv", [[], ["no-such-task"], ["run-checks", "--what"], ["run-checks", "x"]]
)
def test_refuses_a_task_or_an_option_it_doesnt_know(
    argv: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as stopped:
        tasks.main(argv)
    assert stopped.value.code == 2 and "usage: tasks.py" in capsys.readouterr().err
