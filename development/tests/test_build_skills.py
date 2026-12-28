"""build-skills: filling the shared passages into each skill, and never replacing a built copy whose
text is nowhere else. Each test builds a small repo of its own; test_skill_scripts.py checks this
repo's skills."""

import subprocess
from pathlib import Path

import pytest

import build_skills
import tasks
from build_skills import BuildError

TEMPLATE = """---
name: one
---

First.
{{passage:rules}}

1. Run it.
   {{passage:lines}}
   - Its own line, with {{PYTHON}} and {{IF offer:late-on}}more{{END}}.
"""
BUILT = """---
name: one
---

First.
Keep the notebook
safe with `{{PYTHON}}`.

1. Run it.
   - A line.

     Say "Save it?" once.
   - Its own line, with {{PYTHON}} and {{IF offer:late-on}}more{{END}}.
"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def git(root: Path, *args: str) -> None:
    named = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
    unsigned = ["-c", "commit.gpgsign=false"]
    subprocess.run(["git", *named, *unsigned, *args], cwd=root, check=True, capture_output=True)


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """A repo with one skill and two passages, all committed, and nothing built yet."""
    text = tmp_path / build_skills.SHARED_TEXT
    write(text / "rules.md", "Keep {{phrase:what}}\nsafe with `{{PYTHON}}`.\n")
    write(text / "lines.md", '- A line.\n\n  Say "{{phrase:question}}" once.\n')
    write(text / "phrases.toml", 'question = "Save it?"\nwhat = "it"\n')
    write(tmp_path / build_skills.SKILLS / "one" / "SKILL.md", TEMPLATE)
    write(tmp_path / build_skills.SKILLS / "one" / "phrases.toml", 'what = "the notebook"\n')
    git(tmp_path, "init", "--quiet")
    git(tmp_path, "add", "--all")
    git(tmp_path, "commit", "--quiet", "--message", "first")
    return tmp_path


def copy_of(root: Path) -> Path:
    return root / build_skills.SKILLS / "one" / build_skills.BUILT


def test_fills_in_each_passage_at_its_lines_indent_with_the_skills_own_words(root: Path) -> None:
    # A skill's own words come before a default, and what setup fills in stays as written.
    assert build_skills.build(root)
    assert copy_of(root).read_text(encoding="utf-8") == BUILT


@pytest.mark.parametrize(
    ("line", "said"),
    [
        ("{{passage:gone}}", "there's no passage gone"),
        ("Before {{passage:rules}}", "{{passage:rules}} can't be filled in"),
        ("{{passage:Rules}}", "{{passage:Rules}} can't be filled in"),
        ("{{phrase:gone}}", "the phrase gone has no words"),
        ("{{note:rules}}", "{{note:rules}} can't be filled in"),
        ("{{passage:outer}}", "{{passage:rules}} can't be filled in"),
    ],
)
def test_a_placeholder_it_cant_fill_in_stops_it_before_it_writes(
    root: Path, line: str, said: str
) -> None:
    write(root / build_skills.SHARED_TEXT / "outer.md", "{{passage:rules}}\n")
    write(root / build_skills.SKILLS / "two" / "SKILL.md", f"---\nname: two\n---\n{line}\n")
    with pytest.raises(BuildError) as stopped:
        build_skills.build(root)
    assert said in str(stopped.value)
    assert not copy_of(root).exists(), "the other skill's copy waits too"


def test_a_phrase_has_to_be_words_on_one_line(root: Path) -> None:
    # A line break would put the rest at the wrong indent.
    for value in ('"""two\nlines"""', '""', "3"):
        write(root / build_skills.SKILLS / "one" / "phrases.toml", f"what = {value}\n")
        with pytest.raises(BuildError, match="what has to be words on one line"):
            build_skills.build(root)


def test_writes_only_what_changed(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    name = "templates/skills/one/built/SKILL.md"
    assert build_skills.build(root)
    assert capsys.readouterr().out == f"wrote    {name}\n"
    assert build_skills.build(root)
    assert capsys.readouterr().out == "Every built copy is current.\n"


def test_replaces_a_copy_that_it_wrote_or_that_is_committed(root: Path) -> None:
    # Neither would lose anything. The record is per checkout, so in another one only the last
    # commit says so.
    template = root / build_skills.SKILLS / "one" / "SKILL.md"
    assert build_skills.build(root)
    write(template, TEMPLATE.replace("First.", "Second."))
    assert build_skills.build(root)
    git(root, "add", "--all")
    git(root, "commit", "--quiet", "--message", "second")
    build_skills.record_path(root).unlink()
    write(template, TEMPLATE.replace("First.", "Third."))
    assert build_skills.build(root)
    assert "Third." in copy_of(root).read_text(encoding="utf-8")


@pytest.mark.parametrize("record", ["kept", "gone", "broken"])
def test_keeps_a_copy_edited_by_hand_until_force(
    root: Path, record: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert build_skills.build(root)
    edited = BUILT.replace("First.", "Edited by hand.")
    write(copy_of(root), edited)
    if record == "gone":
        build_skills.record_path(root).unlink()
    elif record == "broken":
        write(build_skills.record_path(root), "{not json")
    capsys.readouterr()
    assert not build_skills.build(root)
    out = capsys.readouterr().out
    assert out.startswith("KEPT     templates/skills/one/built/SKILL.md: ") and "--force" in out
    assert copy_of(root).read_text(encoding="utf-8") == edited
    assert not build_skills.build(root), "and it's still kept the next time"
    assert build_skills.build(root, force=True)
    assert copy_of(root).read_text(encoding="utf-8") == BUILT


def test_leaves_nothing_of_its_own_in_the_working_tree(root: Path) -> None:
    assert build_skills.build(root)
    listed = ["git", "status", "--porcelain", "--untracked-files=all"]
    done = subprocess.run(listed, cwd=root, capture_output=True, encoding="utf-8", check=True)
    assert done.stdout == "?? templates/skills/one/built/SKILL.md\n"


def test_the_task_says_what_stopped_it(
    root: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(build_skills, "REPO_ROOT", root)
    assert tasks.main(["build-skills"]) == 0
    write(copy_of(root), "Edited by hand.\n")
    assert tasks.main(["build-skills"]) == 1
    assert tasks.main(["build-skills", "--force"]) == 0
    write(root / build_skills.SKILLS / "one" / "phrases.toml", "what = \n")
    capsys.readouterr()
    assert tasks.main(["build-skills"]) == 1
    assert capsys.readouterr().out.startswith("build-skills stopped: ")
