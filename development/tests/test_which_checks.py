"""which_checks.py: the checks AGENTS.md has agents run before a commit, picked from what
changed."""

import subprocess
from pathlib import Path

import pytest

import which_checks
from which_checks import DOCS_TESTS, FOUR_CHECKS, PROSE_TESTS

SKILL = "templates/skills/handoff/SKILL.md"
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


def commands_for(texts: dict[str, tuple[str | None, str | None]]) -> tuple[str, ...]:
    """The commands which_checks picks when these files changed, given their texts before and
    after."""

    def lookup(path: str) -> tuple[str | None, str | None]:
        return texts.get(path, (None, None))

    return which_checks.choose(sorted(texts), lookup)[1]


def test_a_change_only_to_docs_runs_the_docs_tests() -> None:
    assert commands_for({"README.md": ("a", "b"), "docs/skills/handoff.md": ("a", "b")}) == (
        DOCS_TESTS
    )


def test_a_change_to_a_skills_prose_runs_the_tests_that_read_it() -> None:
    reworded = TEXT.replace("then tell the user", "then say so")
    assert commands_for({SKILL: (TEXT, reworded)}) == PROSE_TESTS
    assert commands_for({SKILL: (TEXT, reworded), "docs/skills/handoff.md": ("a", "b")}) == (
        PROSE_TESTS
    )


def test_line_endings_alone_leave_a_skills_change_prose() -> None:
    reworded = TEXT.replace("then tell the user", "then say so").replace("\n", "\r\n")
    assert commands_for({SKILL: (TEXT, reworded)}) == PROSE_TESTS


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
    assert commands_for({SKILL: (TEXT, TEXT.replace(old, new))}) == FOUR_CHECKS


def test_a_skill_added_or_deleted_runs_the_four_checks() -> None:
    assert commands_for({SKILL: (None, TEXT)}) == FOUR_CHECKS
    assert commands_for({SKILL: (TEXT, None)}) == FOUR_CHECKS


def test_finds_the_frontmatter_as_setup_does() -> None:
    # Setup finds the --- lines after a byte order mark and with spaces around them, so a change
    # to the description there is still a change to the frontmatter.
    loose = "\ufeff" + TEXT.replace("---\n", "--- \n")
    changed = loose.replace("description: Read or update", "description: Read")
    assert commands_for({SKILL: (loose, changed)}) == FOUR_CHECKS
    reworded = loose.replace("then tell the user", "then say so")
    assert commands_for({SKILL: (loose, reworded)}) == PROSE_TESTS


def test_a_skill_without_frontmatter_runs_the_four_checks() -> None:
    bare = TEXT.split("---\n", 2)[2]
    reworded = bare.replace("then tell the user", "then say so")
    assert commands_for({SKILL: (bare, reworded)}) == FOUR_CHECKS
    assert commands_for({SKILL: (TEXT, reworded)}) == FOUR_CHECKS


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
    assert commands_for({path: ("a", "b"), SKILL: (TEXT, reworded)}) == FOUR_CHECKS


def test_nothing_changed_runs_the_four_checks() -> None:
    assert commands_for({}) == FOUR_CHECKS


def test_the_reason_names_the_file_that_needs_the_four_checks() -> None:
    why, _ = which_checks.choose(["docs/a.md", "internal/shared/git.py"], lambda path: (None, None))
    assert why == "internal/shared/git.py changed, so run the four checks:"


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

    paths = which_checks.changed_paths(repo)
    assert paths == [
        "docs/deleted.md",
        "docs/new.md",
        "docs/staged.md",
        "docs/unstaged.md",
        SKILL,
    ]
    texts = which_checks.texts_in(repo)
    assert texts(SKILL) == (TEXT, reworded)
    assert texts("docs/deleted.md") == ("before\n", None)
    assert texts("docs/new.md") == (None, "new\n")
    assert which_checks.choose(paths, texts)[1] == PROSE_TESTS
