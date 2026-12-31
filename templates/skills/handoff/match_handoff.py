"""Says whether another handoff is the current project's, or whether its own still is, and what to
ask the user about it.

prepare.py runs it, right after it prints the facts, when they show one of two cases (decision 0119,
"Which project a handoff belongs to"):

- The project has no handoff in its place, and facts.py's missing-handoff topic found matches. For
  a repo on GitHub, it asks GitHub, in one gh request, for the permanent ID of the repo and of each
  match's, and compares them. A match is looked up by the ID in its project.json, or by its
  handoff's address when that holds none.
- The project is on GitHub, and its handoff's State line names a commit this clone lacks. It
  compares the repo's ID with the one in the handoff's project.json, since a new repo can take an
  old name.

It prints a line for what it found, which also says what to ask, and what to run on each answer:

    SAME      the match is this repo's, under an old name or address: offer to move it here
    ADDRESS   the match is this repo's, and this clone has the repo's old address
    CLUE      the match may be this project's, with what helps the user tell, as key: value lines,
              and after the last match, an ASK line
    NONE      no match is this project's: offer to create a handoff
    BEHIND    the handoff is this repo's, so the clone is behind
    OTHER     the handoff is another repo's, which had this name before
    UNKNOWN   GitHub couldn't be asked, and why

A match whose repo has another ID, such as a fork's, is left out. The key: value lines of a CLUE:

    on-pc: HOME-PC
    folder-there: ~/Documents/Notes
    folder-here: ~/Documents/Notes
    still-there: yes
    updated: 2030-01-05
    to-do: Sort the travel notes
    files-here: 0 of the 6 it names

on-pc, folder-there, and folder-here come only for a handoff under handoffs/pcs/, and still-there
only when the folder it's for is on this PC and still there, so it probably isn't the one that
moved. There are up to three to-do lines. files-here counts the files the handoff names in backticks
that are in this project's folder.

It prints a PROBLEM line when it stops, and always returns 0: everything it has to say is in its
lines. It changes nothing: it starts only git, with commands that only read, and gh, with a GraphQL
query that only reads. prepare.py runs it inside its own process, by calling main with no arguments,
and may be older than this file, so keep that call working. The tests also run this file as a script
of its own, to watch that it changes nothing.

It loads issue_status.py, beside it, for load_facts, find_gh, ask, and Answer, and through that
facts.py, for own_handoff_place, find_matches, has_handoff, read_json, state_paragraph,
handoff_items, from_home, is_file, pc_folder, computer_name, CONTENT_DIR, and FactsError, so both
keep those names.
"""

import importlib.util
import io
import re
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

GITHUB = "github.com"
# An owner and a repo in the characters GitHub allows, and an ID as GitHub writes one, so they go
# into the query as they are.
GITHUB_NAME = re.compile(r"[a-z0-9_-]+/[a-z0-9._-]+")
GITHUB_ID = re.compile(r"[A-Za-z0-9_=+/-]+")
# A handoff's folder for a repo on GitHub, whose last two folders are the repo's address.
ON_GITHUB = re.compile(r"handoffs/github/([^/]+/[^/]+)")
# An HTTPS address with a user name or a password in it. A token can stand in either's place. An SSH
# one's user name, such as git, is no secret.
SIGN_IN = re.compile(r"https?://[^/@]+@", re.IGNORECASE)
UPDATED = re.compile(r"State as of (\d{4}-\d{2}-\d{2})")
# What a handoff writes in backticks, and what of it reads as a file in the project: a name with an
# extension, that isn't a full path, an address, or an option.
IN_BACKTICKS = re.compile(r"`([^`\n]{3,120})`")
FILE_NAME = re.compile(
    r"(?![A-Za-z]:|[~/\\-]|https?:)[\w .@&+()\\/-]*[\w)]\.[A-Za-z][A-Za-z0-9]{0,7}"
)
# Files so many projects have that finding one says nothing.
COMMON_FILES = {"readme.md", "agents.md", "claude.md", "handoff.md", "changelog.md", "license.md"}
# How many of a match's to-dos to show, and how many words of each.
TO_DOS = 3
TO_DO_WORDS = 10

RUN = 'run place_handoff.py, as "Find this project\'s handoff" gives it, with'
WHY = {
    "history": "dev-home's history says the handoff here moved there",
    "published": "it's this folder's, from before the repo had an address",
    "commit": "its State line names a commit this repo has, as a fork's can too",
    "same name": "it's for a folder of the same name",
}


def write(state: str, message: str) -> None:
    """A line in the format the sync's status lines have."""
    print(f"{state:<9} {message}")


def load_issue_status() -> ModuleType:
    """Loads issue_status.py by its path: python -I leaves this script's folder off the import
    path."""
    path = Path(__file__).parent / "issue_status.py"
    spec = importlib.util.spec_from_file_location("dev_home_issue_status", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"{path} could not be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def saved_id(facts: ModuleType, folder: str) -> str:
    """The ID on GitHub in the project.json of a handoff's folder, or empty text."""
    data = facts.read_json(Path(facts.CONTENT_DIR) / folder / "project.json")
    repo = data.get("repo") if isinstance(data, dict) else None
    if not isinstance(repo, dict) or repo.get("host") != GITHUB:
        return ""
    found = repo.get("id")
    return found if isinstance(found, str) and GITHUB_ID.fullmatch(found) else ""


def by_name(alias: str, name: str) -> str:
    owner, repo = name.split("/")
    return f'{alias}: repository(owner: "{owner}", name: "{repo}") {{ id nameWithOwner }}'


def by_id(alias: str, repo_id: str) -> str:
    return f'{alias}: node(id: "{repo_id}") {{ ... on Repository {{ id nameWithOwner }} }}'


def value(answer: Any, alias: str, key: str) -> str:
    """One text GitHub returned under an alias, or empty text."""
    node = answer.data.get(alias)
    found = node.get(key) if isinstance(node, dict) else None
    return found if isinstance(found, str) else ""


def ask_github(issues: ModuleType, facts: ModuleType, parts: list[str]) -> Any:
    """GitHub's answer to a query with those parts, which says in failed why there's none."""
    gh = issues.find_gh(facts)
    if gh is None:
        return issues.Answer({}, {}, "gh, the GitHub CLI, isn't installed, or isn't in PATH")
    return issues.ask(gh, "query { " + " ".join(parts) + " }")


def new_address(place: Any, now: str) -> str:
    """What to do to give this clone the repo's name on GitHub now, in the form its origin has,
    HTTPS or SSH. An origin with a password in it is never printed."""
    if SIGN_IN.match(place.origin):
        return (
            "tell the user to change it themselves, since their origin has a sign-in in it: "
            f"`git remote get-url origin` shows it, and {now} goes in place of {place.name}"
        )
    changed = re.sub(re.escape(place.name), now, place.origin, flags=re.IGNORECASE)
    address = changed if changed != place.origin else f"https://github.com/{now}.git"
    return f"run `git remote set-url origin {address}`"


def to_dos(facts: ModuleType, text: str) -> list[str]:
    """The first words of the handoff's first to-dos."""
    found = [lines for section, _, lines in facts.handoff_items(text) if section == "To do"]
    shown = []
    for lines in found[:TO_DOS]:
        words = " ".join(lines).split()
        shown.append(" ".join(words[:TO_DO_WORDS]) + ("..." if len(words) > TO_DO_WORDS else ""))
    return shown


def files_here(facts: ModuleType, text: str, project: str) -> tuple[int, int]:
    """How many of the files a handoff names are in the project's folder, and how many it names."""
    names = set()
    for match in IN_BACKTICKS.finditer(text):
        name = match.group(1).replace("\\", "/")
        if FILE_NAME.fullmatch(name) and name.split("/")[-1].lower() not in COMMON_FILES:
            names.add(name)
    return sum(facts.is_file(Path(project) / name) for name in names), len(names)


def on_this_pc(facts: ModuleType, folder: str) -> bool:
    """Whether a handoff's folder in dev-home is among this PC's."""
    here: str = facts.pc_folder(facts.computer_name())
    return folder.startswith(f"handoffs/pcs/{here}/")


def still_there(facts: ModuleType, folder: str, recorded: str) -> bool:
    """Whether the folder a handoff is for is on this PC and still there. A network folder is never
    looked at, since one that's offline can take most of a minute to answer."""
    if not recorded or recorded.startswith("//") or not on_this_pc(facts, folder):
        return False
    return Path(recorded).expanduser().is_dir()


def write_clue(facts: ModuleType, place: Any, match: Any) -> None:
    """The lines that help the user tell whether a match is this project's."""
    folder = match.folder
    write("CLUE", f"{folder}/HANDOFF.md may be this project's: {WHY[match.how]}.")
    text = (Path(facts.CONTENT_DIR) / folder / "HANDOFF.md").read_text(
        encoding="utf-8-sig", errors="replace"
    )
    if folder.startswith("handoffs/pcs/"):
        data = facts.read_json(Path(facts.CONTENT_DIR) / folder / "project.json")
        recorded = data.get("folder") if isinstance(data, dict) else None
        there = recorded if isinstance(recorded, str) else ""
        print(f"on-pc: {folder.split('/')[2].upper()}")
        print(f"folder-there: {there or 'not recorded'}")
        print(f"folder-here: {facts.from_home(place.main_folder)}")
        if still_there(facts, folder, there):
            print("still-there: yes")
    updated = UPDATED.search(facts.state_paragraph(text))
    print(f"updated: {updated.group(1) if updated else 'not known'}")
    for item in to_dos(facts, text):
        print(f"to-do: {item}")
    here, named = files_here(facts, text, place.project_root)
    if named:
        print(f"files-here: {here} of the {named} it names")


def write_question(facts: ModuleType, place: Any, matches: list[Any]) -> None:
    """What to ask about the CLUE lines, and what to run on each answer. Only a folder whose
    handoff goes by its PC can share one, with another PC."""
    path = f"{matches[0].folder}/HANDOFF.md" if len(matches) == 1 else "<its path>"
    which = "this" if len(matches) == 1 else "one of these"
    show = "Show the user what the lines above say, none of which proves it, then ask:"
    elsewhere = any(
        match.folder.startswith("handoffs/pcs/") and not on_this_pc(facts, match.folder)
        for match in matches
    )
    if place.service == "pcs" and elsewhere:
        write(
            "ASK",
            f'{show} "Is {which} the same folder, on both PCs (this PC will use that handoff), did '
            "it move here (I'll move the handoff here), or is it a different folder (I'll create a "
            f"new handoff)? I'll commit and push.\" For the same folder, {RUN}: `share "
            f'"{path}"`. For one that moved here: `move "{path}"`. For a different folder: '
            "`create`.",
        )
        return
    write(
        "ASK",
        f"{show} \"Is {which} this project's handoff, from an earlier name, address, or place? On "
        f'a yes, I\'ll move it here, commit, and push." On a yes, {RUN}: `move "{path}"`. On a no, '
        "offer to create one, as for no match.",
    )


def missing(issues: ModuleType, facts: ModuleType, place: Any) -> None:
    """The first case: the project has no handoff in its place."""
    matches = facts.find_matches(place)
    if place.service == "github" and matches and GITHUB_NAME.fullmatch(place.name):
        ids = {match.folder: saved_id(facts, match.folder) for match in matches}
        parts = [by_name("this", place.name)]
        for number, match in enumerate(matches):
            address = ON_GITHUB.fullmatch(match.folder)
            if ids[match.folder]:
                parts.append(by_id(f"m{number}", ids[match.folder]))
            elif address and GITHUB_NAME.fullmatch(address.group(1)):
                parts.append(by_name(f"m{number}", address.group(1)))
        answer = ask_github(issues, facts, parts)
        repo_id = value(answer, "this", "id")
        if not repo_id:
            why = answer.failed or answer.errors.get("this") or "it gave no answer"
            write("UNKNOWN", f"GitHub couldn't be asked about this repo ({why}).")
        else:
            left = []
            for number, match in enumerate(matches):
                # GitHub's own answer first, since a saved ID can be in its old format.
                other = value(answer, f"m{number}", "id") or ids[match.folder]
                if other == repo_id:
                    same_repo(place, match.folder, value(answer, "this", "nameWithOwner"))
                    return
                if not other:
                    left.append(match)
            matches = left
    if not matches:
        write("NONE", "No other handoff is this project's. Offer to create one, as for no match.")
        return
    for match in matches:
        write_clue(facts, place, match)
    write_question(facts, place, matches)


def same_repo(place: Any, folder: str, now: str) -> None:
    """What to do about a match that's this repo's, given the repo's name on GitHub now."""
    handoff = f"{folder}/HANDOFF.md"
    if now.lower() != place.name:
        write(
            "ADDRESS",
            f"This repo is {now} on GitHub now, and this clone still has its old address. Its "
            f'handoff is {handoff}. Ask: "Give this clone the new address?" On a yes, '
            f"{new_address(place, now)}, then start the command again. On a no, use that handoff "
            "this time, in place of the facts' `handoff` and `link`, and never move it back.",
        )
        return
    write(
        "SAME",
        f"{handoff} is this repo's, from when it had another name or address. Ask: "
        f'"Move it here, commit, and push?" On a yes, {RUN}: `move "{handoff}"`. On a no, use it '
        "where it is this time, in place of the facts' `handoff` and `link`, and don't offer to "
        "create one.",
    )


def lacks_commit(issues: ModuleType, facts: ModuleType, place: Any) -> None:
    """The second case: the clone lacks the commit its handoff was last checked against."""
    behind = "Say that this checkout lacks commits the handoff's last check had."
    folder = f"handoffs/{place.relative}"
    known = saved_id(facts, folder)
    if place.service != "github" or not known or not GITHUB_NAME.fullmatch(place.name):
        write("UNKNOWN", f"The handoff has no ID to compare. {behind}")
        return
    answer = ask_github(issues, facts, [by_name("this", place.name), by_id("saved", known)])
    repo_id = value(answer, "this", "id")
    if not repo_id:
        why = answer.failed or answer.errors.get("this") or "it gave no answer"
        write("UNKNOWN", f"GitHub couldn't be asked about this repo ({why}). {behind}")
        return
    # GitHub's own answer first, since the saved ID can be in its old format.
    if repo_id == (value(answer, "saved", "id") or known):
        write("BEHIND", f"The handoff is this repo's. {behind}")
        return
    now = value(answer, "saved", "nameWithOwner")
    asked = (
        "Ask: \"Is this handoff about the project in this folder? If so, I'll save this repo's ID "
        f'beside it, commit, and push." On a yes, {RUN}: `renew`. On a no, '
    )
    neither = "On a no to that too, change nothing, and use no handoff here."
    if now:
        write(
            "OTHER",
            f"The handoff is for another repo that had this name before, {now} on GitHub now. "
            f'{asked}ask: "Move it to {now}, create a new one here, commit, and push?" On a yes, '
            f'{RUN}: `move-to "{now}"`, then with: `create`. {neither}',
        )
        return
    write(
        "OTHER",
        "The handoff is for another repo that had this name before, which is gone from GitHub or "
        "which this account can't see, as when a repo is deleted and made again. "
        f'{asked}say what it still holds, and ask: "Delete it, create a new one here, commit, and '
        f"push? dev-home's git history keeps it.\" On a yes, {RUN}: `delete "
        f'"{folder}/HANDOFF.md"`, then with: `create`. {neither}',
    )


def main() -> int:
    """Prints what it found. Always returns 0."""
    try:
        issues = load_issue_status()
        facts = issues.load_facts()
        try:
            place = facts.own_handoff_place()
        except facts.FactsError as error:
            write("PROBLEM", f"Nothing was compared, because the handoff can't be found: {error}")
            return 0
        if facts.has_handoff(f"handoffs/{place.relative}"):
            lacks_commit(issues, facts, place)
        else:
            missing(issues, facts, place)
    except Exception as error:
        # Every failure becomes a line, so the agent always gets one to act on.
        write("PROBLEM", f"match_handoff.py stopped: {type(error).__name__}: {error}")
    return 0


if __name__ == "__main__":
    # Agents read UTF-8, but Python writes the console's code page when its output is redirected.
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")
    sys.exit(main())
