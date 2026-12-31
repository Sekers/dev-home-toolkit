"""Checks every handoff in dev-home for a project that was renamed, is gone, or hasn't been worked
on for a while, and saves the repo IDs that are missing (decision 0119, "Which project a handoff
belongs to"). The dev-home skill reaches this through its check_handoffs.py, which says what it
prints."""

import json
import re
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from .computer import computer_name
from .handoffs import read_items
from .output import first_line
from .programs import find_program
from .projects import (
    GH_SIGNED_OUT,
    GITHUB_NAME,
    HANDOFF_FILE,
    HANDOFFS,
    HOSTS,
    NEW_IDS,
    PROJECT_FILE,
    Change,
    make,
    pointers_to,
    project_text,
    read_project,
    run_gh,
    saved_id,
    uncommitted,
)
from .rules import pc_folder

GITHUB = "github"
# A handoff not updated in this many days is listed, the longest ago first, and at most this many.
# Both are choices, made with the developer: a list to look over, not a sign of anything wrong.
OLD_DAYS = 60
MOST_OLD = 10
# How many repos one request asks about. Each takes about 120 characters of the command, and Windows
# takes at most 32,767 in one.
REPOS_AT_ONCE = 100
# How many project.json files one commit names, for the same reason.
FILES_AT_ONCE = 200
# An ID as GitHub writes one, so it goes into the query as it is.
GITHUB_ID = re.compile(r"[A-Za-z0-9_=+/-]+")
# A folder cut to fit the path budget ends with a hash, and the owner and repo it's for can't be
# told from it. On GitHub, only names of more than 61 characters together are cut (decision 0088).
CUT = re.compile(r".*-[0-9a-f]{8}")
CUT_LENGTH = 55
UPDATED = re.compile(r"State as of (\d{4}-\d{2}-\d{2})")


@dataclass(frozen=True)
class Handoff:
    """One handoff: its folder in dev-home, what its project.json holds, and its text."""

    folder: str
    data: dict[str, Any]
    text: str

    @property
    def path(self) -> str:
        return f"{self.folder}/{HANDOFF_FILE}"

    @property
    def service(self) -> str:
        return self.folder.split("/")[1]

    @property
    def address(self) -> str:
        """The owner/repo in its path, for one on GitHub."""
        return "/".join(self.folder.split("/")[2:])

    @property
    def updated(self) -> date | None:
        found = UPDATED.search(self.text)
        try:
            return date.fromisoformat(found.group(1)) if found else None
        except ValueError:
            return None

    @property
    def kept(self) -> bool:
        """Whether the user said to keep it though its repo is gone."""
        repo = self.data.get("repo")
        return isinstance(repo, dict) and repo.get("keepWhenGone") is True


@dataclass(frozen=True)
class Repo:
    """What GitHub says of a repo: its ID, its owner/repo now, and the date of its last push."""

    id: str
    name: str
    pushed: str


@dataclass
class Answers:
    """What GitHub said about each handoff's repo, by the handoff's folder."""

    account: str = ""
    found: dict[str, Repo] = field(default_factory=dict)
    # Those it has no repo for, as opposed to any other failure.
    missing: set[str] = field(default_factory=set)
    # How many handoffs, from the first, the requests that got an answer covered, and why the next
    # request got none.
    covered: int = 0
    failed: str = ""


def say(state: str, message: str) -> None:
    """A line in the format the sync's status lines have."""
    print(f"{state:<9} {message}", flush=True)


def read_handoffs(root: Path) -> list[Handoff]:
    """Every handoff in dev-home, in the order of their paths."""
    found = []
    for path in sorted((root / HANDOFFS).rglob(HANDOFF_FILE)):
        folder = path.parent.relative_to(root).as_posix()
        if folder.count("/") < 2:
            # Not where any project's goes, such as handoffs/HANDOFF.md.
            continue
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        found.append(Handoff(folder, read_project(path.parent), text))
    return found


def held(handoff: Handoff) -> str:
    """How much a handoff still holds, such as "3 to-dos, 1 bug, 2 other items"."""
    sections = Counter(item.section for item in read_items(handoff.text))
    to_dos, bugs = sections.pop("To do", 0), sections.pop("Bugs", 0)
    counts = [(to_dos, "to-do"), (bugs, "bug"), (sections.total(), "other item")]
    words = [f"{count} {name}{'' if count == 1 else 's'}" for count, name in counts if count]
    return ", ".join(words) or "no items"


def lookup(alias: str, handoff: Handoff) -> str:
    """The part of a query that asks for a handoff's repo, by its saved ID, or else by its address,
    or empty text when neither can say."""
    wanted = "id nameWithOwner pushedAt"
    known = saved_id(handoff.data, HOSTS[GITHUB])
    if known and GITHUB_ID.fullmatch(known):
        return f'{alias}: node(id: "{known}") {{ ... on Repository {{ {wanted} }} }}'
    address = handoff.address
    cut = CUT.fullmatch(address) and len(address) > CUT_LENGTH
    if cut or not GITHUB_NAME.fullmatch(address):
        return ""
    owner, name = address.split("/")
    return f'{alias}: repository(owner: "{owner}", name: "{name}") {{ {wanted} }}'


def ask_github(handoffs: list[Handoff]) -> Answers:
    """Asks GitHub about the repo of each of these handoffs, up to REPOS_AT_ONCE in a request."""
    answers = Answers()
    gh = find_program("gh")
    if gh is None:
        answers.failed = "gh, the GitHub CLI, isn't installed, or isn't in PATH"
        return answers
    for start in range(0, len(handoffs), REPOS_AT_ONCE):
        batch = handoffs[start : start + REPOS_AT_ONCE]
        asked = {f"r{number}": each for number, each in enumerate(batch) if lookup("r", each)}
        parts = " ".join(lookup(alias, handoff) for alias, handoff in asked.items())
        query = f"query {{ viewer {{ login }} {parts} }}"
        code, out, err = run_gh(gh, "api", "graphql", "-H", NEW_IDS, "-f", f"query={query}")
        try:
            answer = json.loads(out)
        except ValueError:
            answer = None
        data = answer.get("data") if isinstance(answer, dict) else None
        if not isinstance(answer, dict) or not isinstance(data, dict):
            answers.failed = (
                "gh isn't signed in to GitHub"
                if code == GH_SIGNED_OUT
                else first_line(err.splitlines())
                if err.strip()
                else "gh gave no answer"
            )
            return answers
        answers.account = str((data.get("viewer") or {}).get("login") or "").lower()
        gone = {
            error["path"][0]
            for error in answer.get("errors") or []
            if error.get("type") == "NOT_FOUND" and error.get("path")
        }
        for alias, handoff in asked.items():
            node = data.get(alias)
            if isinstance(node, dict) and node.get("id") and node.get("nameWithOwner"):
                pushed = str(node.get("pushedAt") or "")[:10]
                answers.found[handoff.folder] = Repo(node["id"], node["nameWithOwner"], pushed)
            elif alias in gone:
                answers.missing.add(handoff.folder)
        answers.covered = start + len(batch)
    return answers


def save_ids(root: Path, handoffs: list[Handoff], answers: Answers) -> None:
    """Saves the ID of each repo that has none beside its handoff, or has it in GitHub's old
    format, in one commit for up to FILES_AT_ONCE. A project.json with uncommitted changes is left
    for the next check."""
    host = HOSTS[GITHUB]
    files: dict[Path, str] = {}
    for handoff in handoffs:
        repo = answers.found.get(handoff.folder)
        saved = saved_id(handoff.data, host)
        # A repo found by its saved ID is that repo, so another ID is its own in the new format. One
        # found by its address, for a handoff kept though its repo is gone, is a new one that took
        # the name.
        if repo is None or saved == repo.id or (handoff.kept and not saved):
            continue
        rest = {key: value for key, value in handoff.data.items() if key != "repo"}
        entry = {"host": host, "id": repo.id, **({"keepWhenGone": True} if handoff.kept else {})}
        text = project_text({"repo": entry, **rest})
        files[root / handoff.folder / PROJECT_FILE] = text
    paths = list(files)
    for start in range(0, len(paths), FILES_AT_ONCE):
        batch = paths[start : start + FILES_AT_ONCE]
        # One git call for them all, and one for each only when another session has changed any.
        if uncommitted(root, batch):
            batch = [path for path in batch if not uncommitted(root, [path])]
        if not batch:
            continue

        def write(change: Change, batch: list[Path] = batch) -> None:
            for path in batch:
                change.write(path, files[path])

        count = f"{len(batch)} repo{'' if len(batch) == 1 else 's'}"
        why = make(root, f"handoff: save the GitHub IDs of {count}", write, [])
        if why:
            say("PROBLEM", f"The IDs of {count} were not saved: {why}.")
            return
        say("OK", f"Saved the GitHub IDs of {count}.")


def missing_folder(handoff: Handoff, home: Path) -> bool | None:
    """Whether the folder a handoff on this PC is for is gone, or None when that can't be told: it
    isn't recorded, it's on a network, which can take most of a minute to say it's offline, or its
    drive isn't there, such as one that's unplugged."""
    recorded = handoff.data.get("folder")
    if not isinstance(recorded, str) or not recorded or recorded.startswith("//"):
        return None
    folder = home / recorded[1:].lstrip("/") if recorded.startswith("~") else Path(recorded)
    if not folder.is_absolute() or not Path(folder.anchor).exists():
        return None
    return not folder.is_dir()


def check(root: Path, place_for: Callable[[str], str], today: date, home: Path) -> None:
    """Prints what the check finds, and saves the missing IDs. place_for gives where the handoff of
    an owner/repo on GitHub goes, as facts.py files it, or empty text."""
    handoffs = read_handoffs(root)
    on_github = [handoff for handoff in handoffs if handoff.service == GITHUB]
    this_pc = f"{HANDOFFS}/pcs/{pc_folder(computer_name())}/"
    here = [handoff for handoff in handoffs if handoff.folder.startswith(this_pc)]
    unchecked: list[str] = []

    answers = ask_github(on_github) if on_github else Answers()
    if answers.failed:
        count = len(on_github) - answers.covered
        unchecked.append(f"{count} on GitHub, which couldn't be asked ({answers.failed})")
    save_ids(root, on_github, answers)

    settled: set[str] = set()
    by_id: dict[str, list[Handoff]] = {}
    unseen = []
    for handoff in on_github[: answers.covered]:
        repo = answers.found.get(handoff.folder)
        if repo is not None:
            by_id.setdefault(repo.id, []).append(handoff)
        elif handoff.folder in answers.missing and handoff.kept:
            settled.add(handoff.folder)
        elif handoff.folder in answers.missing and handoff.folder.split("/")[2] == answers.account:
            settled.add(handoff.folder)
            say("GONE", f"{handoff.path}: {held(handoff)}")
        else:
            unseen.append(handoff.address)
    for same in by_id.values():
        repo = answers.found[same[0].folder]
        if len(same) > 1:
            paths = " and ".join(handoff.path for handoff in same)
            say("TWICE", f"{repo.name}: {paths}")
            continue
        place = place_for(repo.name)
        if place and place != same[0].folder:
            say("RENAMED", f"{same[0].path}: {repo.name}")
    if unseen:
        names = ", ".join(unseen)
        unchecked.append(f"repos that couldn't be found with this GitHub account: {names}")

    states = [(handoff, missing_folder(handoff, home)) for handoff in here]
    for handoff, gone in states:
        if gone:
            settled.add(handoff.folder)
            # A delete would take it from these too.
            pointers = pointers_to(root, root / handoff.folder)
            pcs = ", ".join(pointer.relative_to(root).parts[2] for pointer in pointers)
            sharing = f"; also used on {pcs}" if pcs else ""
            say(
                "FOLDER",
                f"{handoff.path}: {handoff.data['folder']} isn't there; {held(handoff)}{sharing}",
            )
    unknown = sum(gone is None for _, gone in states)
    others = [h.service for h in handoffs if h not in on_github and h not in here]
    elsewhere = others.count("pcs")
    for count, what in (
        (len(others) - elsewhere, "on hosts other than GitHub"),
        (elsewhere, "for folders on other PCs"),
        (unknown, "for folders on this PC whose place isn't recorded or can't be looked at"),
    ):
        if count:
            unchecked.append(f"{count} {what}")

    old = sorted(
        (handoff.updated, handoff.path, answers.found.get(handoff.folder))
        for handoff in handoffs
        if handoff.folder not in settled
        and handoff.updated is not None
        and handoff.updated <= today - timedelta(days=OLD_DAYS)
    )
    for updated, path, repo in old[:MOST_OLD]:
        pushed = f", last push {repo.pushed}" if repo is not None and repo.pushed else ""
        say("OLD", f"{path}: updated {updated}{pushed}")
    if len(old) > MOST_OLD:
        say("OLD", f"and {len(old) - MOST_OLD} more")
    if unchecked:
        say("UNCHECKED", "; ".join(unchecked))
    checked = answers.covered - len(unseen)
    say("OK", f"Checked {checked} on GitHub and {len(here) - unknown} on this PC.")
