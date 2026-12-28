"""The development task build-skills: fills the shared passages into each skill, and writes the
result as the skill's built copy, templates/skills/<skill>/built/SKILL.md, which is committed and
which setup installs (docs/development/decisions/0012-shared-skill-text.md).

In a skill's SKILL.md, {{passage:<name>}} on a line of its own stands for the passage in
templates/skills/_shared/text/<name>.md, each of whose lines gets that line's indent. In a passage,
{{phrase:<name>}} stands for words that differ from skill to skill: the skill's own, from the
phrases.toml beside its SKILL.md, or else the default, from the one beside the passages.
Placeholders in capitals, such as {{PYTHON}}, stay: setup fills them in on each PC.

A built copy is made, never edited. So the task replaces one only when nothing would be lost: when
its text is the last commit's, or what the task last wrote there. Otherwise it leaves the file,
says what to do, and ends with exit code 1. --force replaces it anyway, such as after a merge
conflict."""

import argparse
import hashlib
import json
import re
import subprocess
import tomllib
from collections.abc import Mapping, Sequence
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = Path("templates", "skills")
SHARED_TEXT = SKILLS / "_shared" / "text"
PHRASES = "phrases.toml"
BUILT = Path("built", "SKILL.md")
# Anything written {{kind:name}}, a passage alone on its line, and a phrase.
PLACEHOLDER = re.compile(r"\{\{[a-z][^{}]*\}\}")
PASSAGE = re.compile(r"^([ \t]*)\{\{passage:([a-z0-9-]+)\}\}$", re.MULTILINE)
PHRASE = re.compile(r"\{\{phrase:([a-z0-9-]+)\}\}")


class BuildError(Exception):
    """A skill can't be built: what's wrong, and where."""


def skills(root: Path) -> list[Path]:
    """The folder of each skill, as setup finds them: one with a SKILL.md."""
    return sorted(f for f in (root / SKILLS).iterdir() if (f / "SKILL.md").is_file())


def read(path: Path) -> str:
    """A text file's text, with LF line breaks."""
    return path.read_text(encoding="utf-8")


def phrases_in(path: Path) -> dict[str, str]:
    """The phrases a phrases.toml gives, by name, or none when there's no such file."""
    if not path.is_file():
        return {}
    found = tomllib.loads(read(path))
    for name, words in found.items():
        if not isinstance(words, str) or not words or "\n" in words:
            raise BuildError(f"{path}: {name} has to be words on one line.")
    return found


def built_text(root: Path, skill: Path) -> str:
    """The text of a skill's built copy: its SKILL.md with every passage and phrase filled in."""
    template = skill / "SKILL.md"
    words = phrases_in(root / SHARED_TEXT / PHRASES) | phrases_in(skill / PHRASES)

    def passage(match: re.Match[str]) -> str:
        indent, name = match.groups()
        path = root / SHARED_TEXT / f"{name}.md"
        if not path.is_file():
            raise BuildError(f"{template}: there's no passage {name}, which would be {path}.")
        lines = read(path).rstrip("\n").split("\n")
        return "\n".join(indent + line if line else line for line in lines)

    def phrase(match: re.Match[str]) -> str:
        if match.group(1) not in words:
            raise BuildError(
                f"{template}: the phrase {match.group(1)} has no words. Give them in "
                f"{skill / PHRASES}, or a default in {root / SHARED_TEXT / PHRASES}."
            )
        return words[match.group(1)]

    text = PHRASE.sub(phrase, PASSAGE.sub(passage, read(template)))
    left = PLACEHOLDER.search(text)
    if left:
        raise BuildError(
            f"{template}: {left.group(0)} can't be filled in. A passage goes on a line of its own, "
            "as {{passage:<name>}}, and not in another passage; a phrase is {{phrase:<name>}}."
        )
    return text


def git(root: Path, *args: str) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, check=False)


def record_path(root: Path) -> Path:
    """Where the task keeps what it last wrote, in git's own folder for this checkout, so the
    record never shows up in the working tree."""
    found = git(root, "rev-parse", "--git-path", "build-skills.json")
    if found.returncode != 0:
        raise BuildError(f"git can't read {root}: {found.stderr.decode(errors='replace').strip()}")
    return root / found.stdout.decode().strip()


def read_record(path: Path) -> dict[str, str]:
    """The fingerprint of what the task last wrote in each built copy, by the copy's path. Empty
    when there's none, or none it can read: it then replaces only what the last commit has."""
    try:
        found = json.loads(read(path))
    except (OSError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def fingerprint(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def would_lose(root: Path, name: str, there: bytes, record: Mapping[str, str]) -> bool:
    """Whether a built copy holds text that's in neither the last commit nor the task's record, so
    that replacing it would lose the text."""
    if record.get(name) == fingerprint(there):
        return False
    committed = git(root, "show", f"HEAD:{name}")
    return committed.returncode != 0 or committed.stdout != there


def build(root: Path, *, force: bool = False) -> bool:
    """Writes every built copy that isn't current, once every skill's text is worked out, so a
    mistake in one changes none. Prints what it did. Returns whether every copy is current now."""
    texts = {skill: built_text(root, skill).encode("utf-8") for skill in skills(root)}
    record_file = record_path(root)
    record = read_record(record_file)
    kept: list[str] = []
    written: list[str] = []
    for skill, data in texts.items():
        target = skill / BUILT
        name = target.relative_to(root).as_posix()
        there = target.read_bytes() if target.is_file() else None
        if there != data:
            if there is not None and not force and would_lose(root, name, there, record):
                kept.append(name)
                continue
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(data)
            written.append(name)
        record[name] = fingerprint(data)
    record_file.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8", newline="\n")
    for name in written:
        print(f"wrote    {name}")
    for name in kept:
        print(
            f"KEPT     {name}: it has text that's neither committed nor what this task wrote. Move "
            "any change into the skill's SKILL.md, its phrases.toml, or a passage, then run this "
            "again with --force, which replaces the copy."
        )
    if not written and not kept:
        print("Every built copy is current.")
    return not kept


def main(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="tasks.py build-skills",
        description="Fills the shared passages into each skill, and writes its built copy.",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--force", action="store_true", help="replace a built copy even if it was edited by hand"
    )
    options = parser.parse_args(argv)
    try:
        return 0 if build(REPO_ROOT, force=options.force) else 1
    except (BuildError, tomllib.TOMLDecodeError, OSError) as error:
        print(f"build-skills stopped: {error}")
        return 1
