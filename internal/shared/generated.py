"""Filling in templates: the placeholders, how each agent writes a skill command, each skill's
stamp, and the commands each skill pre-approves. No generated file carries a note saying not to
edit it (decision 0064, "Each agent's rules file")."""

import hashlib
import os
import re
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path

from .agents import Agent
from .links import is_link
from .settings import frontmatter_value

# Files whose placeholders setup fills in. Any other file is copied as it is.
TEXT_EXTENSIONS = {".md", ".txt", ".json", ".toml", ".yml", ".yaml", ".ps1", ".py", ".sh"}

PLACEHOLDER = re.compile(r"\{\{(?:IF (?:NOT )?[\w:-]+|[A-Z_]+)\}\}")
# The same, with its name, and the blank line after one that ends a paragraph.
FILLED_IN = re.compile(r"\{\{([A-Z_]+)\}\}(\n\n)?")
# Text that depends on this PC's answer to a yes-or-no preference of the skill's, by its name:
# {{IF offerCandidates}}, the text for a yes, {{ELSE}} and the text for a no, if any, and {{END}}.
# {{IF NOT offerCandidates}} starts with the text for a no, and {{IF offerUpdates:stopping}} asks
# whether an option of a single-select is the one picked. It can sit inside a line, or with each
# of its placeholders on a line of its own, which goes too.
CHOICE = re.compile(
    r"\{\{(IF (?:NOT )?[\w:-]+)\}\}(\n?)(.*?)(?:\{\{ELSE\}\}\2(.*?))?\{\{END\}\}\2", re.DOTALL
)
# A command in a skill's allowed-tools, for either of Claude Code's shell tools, and one that's
# approved with any arguments: plain words, then the only wildcard.
APPROVAL = re.compile(r"\b(?:Bash|PowerShell)\(([^()]*)\)")
ANY_ARGUMENTS = re.compile(r"([^\s*\"'`$]+(?: [^\s*\"'`$]+)*) \*")


@dataclass(frozen=True)
class Rendered:
    """A file's bytes, filled in, with the placeholders left that setup doesn't know."""

    data: bytes
    unknown: list[str]


def read_text(path: Path) -> str:
    """A text file's text, with LF line breaks."""
    return path.read_bytes().decode("utf-8-sig", errors="replace").replace("\r\n", "\n")


def fill(text: str, values: Mapping[str, str]) -> str:
    """text with each placeholder in values filled in, in one pass, since setup fills in every
    template on every run. A placeholder that's a paragraph of its own, and that has nothing to
    say on this PC, takes the blank line after it along. First each choice (see CHOICE) becomes
    its first text where values has something for its IF, and its text after {{ELSE}}, if any,
    where that's empty (see choices)."""

    def chosen(match: re.Match[str]) -> str:
        answer = values.get(match.group(1))
        if answer is None:
            return match.group(0)
        return (match.group(3) if answer else match.group(4)) or ""

    def value(match: re.Match[str]) -> str:
        filled = values.get(match.group(1))
        if filled is None:
            return match.group(0)
        return filled + (match.group(2) or "") if filled else ""

    if "{{IF " in text:
        text = CHOICE.sub(chosen, text)
    return FILLED_IN.sub(value, text)


def choices(answers: Mapping[str, bool]) -> dict[str, str]:
    """What fill needs for the choices in a skill's text, from this PC's answers for the skill, by
    what each IF names (see text_answers in setup.py)."""
    found: dict[str, str] = {}
    for name, answer in answers.items():
        found[f"IF {name}"] = "yes" if answer else ""
        found[f"IF NOT {name}"] = "" if answer else "yes"
    return found


def command_forms(agents: Iterable[Agent]) -> str:
    """The paragraph that fills in COMMAND_FORMS, in each skill that names a skill command: how
    to write one in each of these agents that doesn't take the / the skills are written with. ""
    when they all do, so no one pays for words they can't use (decision 0112)."""
    others = [agent for agent in agents if agent.command != "/"]
    if not others:
        return ""
    forms = [
        f"In {agent.name}, skill commands start with `{agent.command}`: `/handoff next` is "
        f"`{agent.command}handoff next`."
        for agent in others
    ]
    return (
        f"{' '.join(forms)} Tell the user that form, even where the words to say, or a line you "
        "pass on, have `/`. In files, keep `/`."
    )


def render(path: Path, values: Mapping[str, str]) -> Rendered:
    """A file's bytes, with the placeholders filled in for the file types in TEXT_EXTENSIONS,
    whose line breaks become LF."""
    if path.suffix.lower() not in TEXT_EXTENSIONS:
        return Rendered(path.read_bytes(), [])
    text = fill(read_text(path), values)
    unknown = [f"{path} ({match.group(0)})" for match in PLACEHOLDER.finditer(text)]
    return Rendered(text.encode("utf-8"), unknown)


def skill_stamp(path: Path, text: str, values: Mapping[str, str]) -> str:
    """A skill's stamp: s, then the start of a SHA-256 of the text agents read from the skill,
    with this PC's paths filled in: its SKILL.md, which is at path and holds text, then each other
    Markdown file in its folder, by its path from there, such as the handoff skill's steps for
    update, audit, and issue. So it changes whenever any of that text does, and a session that
    read the earlier text is told to load the skill again, while a change to a script or a
    settings file leaves it alone. A skill with no other Markdown file has the stamp of its
    SKILL.md alone. The skill's commands carry it, and the skill scripts compare it with the
    stamp in the SKILL.md on disk (see facts.py). The stamp is hashed as its placeholder, so it
    can't change its own value. The s keeps a stamp from starting with a digit, which would stop
    Codex's command rules from matching the command on Windows (decision 0013)."""
    folder = path.parent
    digest = hashlib.sha256(fill(text, values).encode("utf-8"))
    others = sorted(
        (other for other in folder.rglob("*.md") if other != path),
        key=lambda other: other.relative_to(folder).as_posix(),
    )
    for other in others:
        name = other.relative_to(folder).as_posix()
        digest.update(f"\0{name}\0{fill(read_text(other), values)}".encode())
    return "s" + digest.hexdigest()[:12]


def approved_commands(text: str, values: Mapping[str, str]) -> set[tuple[str, ...]]:
    """The commands a skill pre-approves with any arguments, from the allowed-tools in its
    SKILL.md's text, each as its words before the wildcard, such as ("gh", "issue", "list"). Each
    agent whose skills can't carry pre-approvals gets them in its own form, from its module's
    agent_files (decision 0094, "Pre-approved commands"). The words are split before the
    placeholders are filled in, so a path with a space stays one word. Any other approval is left
    out, such as one with a wildcard elsewhere, or with none, since a match on its first words
    could allow more than the skill does; a test checks that each command dev-home-toolkit's
    skills pre-approve is found."""
    found = (
        ANY_ARGUMENTS.fullmatch(approval)
        for approval in APPROVAL.findall(frontmatter_value(text, "allowed-tools") or "")
    )
    return {tuple(fill(word, values) for word in m.group(1).split(" ")) for m in found if m}


def generated_items(
    folder: Path, *, directories: bool = False, with_cache: bool = False
) -> Iterator[Path]:
    """Every file under folder that setup may write or remove, or with directories every folder.
    It never looks inside a link, which may point anywhere, such as at a Python install. Without
    with_cache it also leaves out Python's bytecode cache folders (__pycache__), which Python
    writes beside the scripts when they run, so they aren't removed and rebuilt on every run."""
    with os.scandir(folder) as entries:
        found = sorted(entries, key=lambda entry: entry.name)
    for entry in found:
        if is_link(Path(entry.path)):
            continue
        if not entry.is_dir():
            if not directories:
                yield Path(entry.path)
            continue
        if entry.name == "__pycache__" and not with_cache:
            continue
        if directories:
            yield Path(entry.path)
        yield from generated_items(Path(entry.path), directories=directories, with_cache=with_cache)
