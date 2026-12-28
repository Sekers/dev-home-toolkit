"""Filling in templates: the placeholders, how each agent writes a skill command, each skill's
stamp, and the commands each skill pre-approves. No generated file carries a note saying not to
edit it (decision 0064, "Each agent's rules file")."""

import hashlib
import os
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from pathlib import Path

from .agents import Agent
from .links import is_link
from .settings import frontmatter_value

# Files whose placeholders setup fills in. Any other file is copied as it is.
TEXT_EXTENSIONS = {".md", ".txt", ".json", ".toml", ".yml", ".yaml", ".ps1", ".py", ".sh"}

PLACEHOLDER = re.compile(r"\{\{(?:IF (?:NOT )?[\w:-]+|[A-Z_]+|[a-z]+:[\w-]+)\}\}")
# One in capitals, with its name, and the blank line after one that ends a paragraph.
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


# What the development task build-skills writes in a skill's template folder, and the words it fills
# in there besides the passages (decision 0012).
BUILT_COPY = "built/SKILL.md"
PHRASES = "phrases.toml"


@dataclass(frozen=True)
class Rendered:
    """A file's bytes, filled in, with the placeholders left that setup doesn't know."""

    data: bytes
    unknown: list[str]


class CannotReadError(Exception):
    """A file or folder setup needs can't be read: which one, and the error that says why."""

    def __init__(self, path: Path, error: OSError) -> None:
        super().__init__(f"{path}: {error}")
        self.path = path
        self.error = error


@dataclass(frozen=True)
class FolderFiles:
    """The files in a template folder, each by its path from there, with forward slashes: the text
    of each file whose type is in TEXT_EXTENSIONS, and where every other file is. Setup never
    holds more than one of those at a time, since one can be large, such as an image."""

    folder: Path
    texts: dict[str, str]
    others: dict[str, Path]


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
    return Rendered(text.encode("utf-8"), unknown_placeholders(path, text))


def unknown_placeholders(path: Path, text: str) -> list[str]:
    """Each placeholder left in the text of the template at path once it's filled in, as setup
    reports it."""
    return [f"{path} ({match.group(0)})" for match in PLACEHOLDER.finditer(text)]


def read_folder(folder: Path) -> FolderFiles:
    """The files in a template folder, listed once, with each text read once. Setup reads all
    of a folder's text before it writes any of its generated copy: a skill's stamp is then always
    that of the text it writes, even when a template is saved meanwhile (decision 0013). Raises
    CannotReadError for one it can't read."""
    files = FolderFiles(folder, {}, {})
    for name, path in installed_files(folder).items():
        if path.suffix.lower() in TEXT_EXTENSIONS:
            try:
                files.texts[name] = read_text(path)
            except OSError as error:
                raise CannotReadError(path, error) from error
        else:
            files.others[name] = path
    return files


def installed_files(folder: Path) -> dict[str, Path]:
    """Which files a generated copy is made from, by the path each gets there. A skill's built copy
    takes the place of its SKILL.md, whose passages only the development task build-skills fills
    in, and what the task builds from stays out (decision 0012)."""
    found = {path.relative_to(folder).as_posix(): path for path in generated_items(folder)[0]}
    built = found.get(BUILT_COPY)
    if built is None:
        return found
    left_out = (BUILT_COPY.split("/")[0], PHRASES)
    kept = {name: path for name, path in found.items() if name.split("/")[0] not in left_out}
    return {**kept, "SKILL.md": built}


def fill_folder(files: FolderFiles, values: Mapping[str, str]) -> FolderFiles:
    """A template folder's files with each text filled in."""
    return replace(files, texts={name: fill(text, values) for name, text in files.texts.items()})


def fill_skill(files: FolderFiles, values: Mapping[str, str]) -> FolderFiles:
    """The same for a skill's folder, with the skill's stamp filled in too."""
    filled = fill_folder(files, values)
    return fill_folder(filled, {"SKILL_STAMP": skill_stamp(filled.texts)})


def skill_stamp(texts: Mapping[str, str]) -> str:
    """A skill's stamp: s, then the start of a SHA-256 of the text agents read from the skill,
    from its texts (see FolderFiles) with everything but the stamp filled in: its SKILL.md, then
    each other Markdown file, by its path, such as the handoff skill's steps for update, audit,
    and issue. So it changes whenever any of that text does, and a session that read the earlier
    text is told to load the skill again, while a change to a script or a settings file leaves it
    alone. A skill with no other Markdown file has the stamp of its SKILL.md alone. The skill's
    commands carry it, and the skill scripts compare it with the stamp in the SKILL.md on disk (see
    facts.py). The stamp is hashed as its placeholder, so it can't change its own value. The s
    keeps a stamp from starting with a digit, which would stop Codex's command rules from matching
    the command on Windows (decision 0013)."""
    digest = hashlib.sha256(texts["SKILL.md"].encode("utf-8"))
    for name in sorted(texts):
        if name != "SKILL.md" and name.lower().endswith(".md"):
            digest.update(f"\0{name}\0{texts[name]}".encode())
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


def generated_items(folder: Path, *, with_cache: bool = False) -> tuple[list[Path], list[Path]]:
    """Every file under folder that setup may write or remove, and every folder, from one look
    through it. It never looks inside a link, which may point anywhere, such as at a Python
    install. Without with_cache it also leaves out Python's bytecode cache folders (__pycache__),
    which Python writes beside the scripts when they run, so they aren't removed and rebuilt on
    every run. Raises CannotReadError for a folder it can't list."""
    files: list[Path] = []
    folders: list[Path] = []
    try:
        with os.scandir(folder) as entries:
            found = sorted(entries, key=lambda entry: entry.name)
    except OSError as error:
        raise CannotReadError(folder, error) from error
    for entry in found:
        path = Path(entry.path)
        if is_link(path):
            continue
        if not entry.is_dir():
            files.append(path)
        elif entry.name != "__pycache__" or with_cache:
            inner_files, inner_folders = generated_items(path, with_cache=with_cache)
            files += inner_files
            folders += [path, *inner_folders]
    return files, folders
