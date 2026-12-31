"""Creates, moves, shares, and deletes handoffs, and keeps the project.json beside each, which tells
its project apart once its address or folder changes (decision 0119, "Which project a handoff
belongs to"). The skills reach this through place_handoff.py, which says how it's used."""

import json
import os
import re
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

from .git import run_git
from .output import first_line, status_line
from .paths import comparable, forward, is_inside, same_path
from .programs import find_program
from .sync import setup_commit

HANDOFFS = "handoffs"
HANDOFF_FILE = "HANDOFF.md"
PROJECT_FILE = "project.json"
SHARED = "sharedHandoff"

# The server whose repo IDs can be looked up so far, by the service facts.py names. An ID is unique
# only on its own server, so project.json holds both.
HOSTS = {"github": "github.com"}
# An owner and a repo in the characters GitHub allows, lowercase as facts.py gives them, so they go
# into gh's address as they are. An owner has an underscore when a company manages the account.
GITHUB_NAME = re.compile(r"[a-z0-9_-]+/[a-z0-9._-]+")
# What gh exits with when it isn't signed in.
GH_SIGNED_OUT = 4
# Has GitHub give every ID in its new format. Without it, an object created before that format came
# gets its old ID, which GitHub is retiring, so one repo could have two (decision 0119).
NEW_IDS = "X-Github-Next-Global-ID: 1"
# As in the handoff skill's issue_status.py. gh answered such a question in 0.4 to 0.6 seconds
# (measured 2026-12-30), so this is far past a slow answer.
GH_TIMEOUT_SECONDS = 60


@dataclass(frozen=True)
class Project:
    """The project a session is in, as facts.py works it out."""

    service: str
    name: str
    # Its own handoff's path in dev-home, whether or not this PC uses another PC's for it.
    handoff: str
    # Its own name in its own letter case.
    title: str
    # Its folder's full path, only when its handoff goes under handoffs/pcs/.
    folder: str = ""
    # The commit its checkout is on, as a short hash, or empty when there's none.
    commit: str = ""


@dataclass(frozen=True)
class RepoId:
    """A repo's permanent ID on its server, or why there's none."""

    id: str
    why: str = ""


def run_gh(gh: str, *args: str) -> tuple[int, str, str]:
    """Runs gh, which is told never to ask anything, and returns its exit code, output, and
    errors. Only gh's own environment changes, since this may run inside another program's."""
    try:
        done = subprocess.run(
            [gh, *args],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            env=os.environ | {"GH_PROMPT_DISABLED": "1"},
            timeout=GH_TIMEOUT_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return 1, "", f"gh didn't answer within {GH_TIMEOUT_SECONDS} seconds"
    except OSError as error:
        return 1, "", f"gh could not start: {error}"
    return done.returncode, done.stdout, done.stderr


def github_id(name: str) -> RepoId:
    """A GitHub repo's permanent ID, by its owner/repo. GitHub follows an old name to the repo's
    new one, until another repo takes the old name."""
    if not GITHUB_NAME.fullmatch(name):
        return RepoId("", f"{name} isn't a name GitHub gives a repo")
    gh = find_program("gh")
    if gh is None:
        return RepoId("", "gh, the GitHub CLI, isn't installed, or isn't in PATH")
    code, out, err = run_gh(gh, "api", "-H", NEW_IDS, f"repos/{name}", "--jq", ".node_id")
    if code == GH_SIGNED_OUT:
        return RepoId("", "gh isn't signed in to GitHub")
    found = out.strip()
    if code != 0 or not re.fullmatch(r"\S+", found) or found == "null":
        return RepoId("", first_line(err.splitlines()) if err.strip() else "gh gave no answer")
    return RepoId(found)


def read_project(folder: Path) -> dict[str, Any]:
    """What the project.json in a handoff's folder holds: nothing when there's none, or when it
    isn't a JSON object."""
    try:
        data = json.loads((folder / PROJECT_FILE).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def saved_id(data: dict[str, Any], host: str) -> str:
    """The repo's ID on that server that a project.json holds, or empty text."""
    repo = data.get("repo")
    if not isinstance(repo, dict) or repo.get("host") != host:
        return ""
    found = repo.get("id")
    return found if isinstance(found, str) else ""


def project_text(data: dict[str, Any]) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def written_folder(folder: str, home: Path) -> str:
    """How project.json writes a folder: from ~ when it's in the home folder, so the end user's name
    stays out and the same place there reads the same on every PC, and in full otherwise."""
    # The folder has its links followed already, so the home folder has to as well.
    real_home = os.path.realpath(home)
    if same_path(folder, real_home):
        return "~"
    if is_inside(folder, real_home):
        return "~/" + os.path.relpath(comparable(folder), comparable(real_home)).replace("\\", "/")
    return forward(folder)


def project_files(root: Path) -> list[Path]:
    """Every project.json in handoffs/, in name order."""
    return sorted((root / HANDOFFS).rglob(PROJECT_FILE))


def other_handoff(root: Path, host: str, repo_id: str, leave_out: list[Path]) -> str:
    """The path of a handoff, outside the folders to leave out, whose project.json has that ID, or
    empty text."""
    for path in project_files(root):
        folder = path.parent
        if any(same_path(folder, other) for other in leave_out):
            continue
        if saved_id(read_project(folder), host) == repo_id and (folder / HANDOFF_FILE).is_file():
            return (folder / HANDOFF_FILE).relative_to(root).as_posix()
    return ""


def shared_target(root: Path, folder: Path) -> Path | None:
    """The folder of the handoff that a project.json says this PC uses in place of its own, whether
    or not it's still there, or None when it names none."""
    named = read_project(folder).get(SHARED)
    if not isinstance(named, str) or not named.strip("/"):
        return None
    return Path(os.path.abspath(root / named))


def pointers_to(root: Path, folder: Path) -> list[Path]:
    """Each project.json that says its PC uses the handoff in that folder."""
    found = []
    for path in project_files(root):
        target = shared_target(root, path.parent)
        if target is not None and same_path(target, folder):
            found.append(path)
    return found


def project_data(
    project: Project, found: RepoId, before: dict[str, Any], home: Path
) -> dict[str, Any]:
    """What a project's project.json holds. When its server couldn't be asked for the ID, the one
    the handoff already had there stays."""
    data: dict[str, Any] = {}
    host = HOSTS.get(project.service)
    if host is not None:
        repo_id = found.id or saved_id(before, host)
        if repo_id:
            data["repo"] = {"host": host, "id": repo_id}
    if project.folder:
        data["folder"] = written_folder(project.folder, home)
    return data


def shared_data(project: Project, target: str, home: Path) -> dict[str, Any]:
    """What the project.json of a PC that uses another PC's handoff holds, given that handoff's
    folder in dev-home."""
    return {"folder": written_folder(project.folder, home), SHARED: f"{target}/"}


def problem(text: str) -> int:
    status_line("PROBLEM", text)
    return 1


def ask_for_id(root: Path, project: Project, leave_out: list[Path]) -> tuple[RepoId, str]:
    """The project's repo ID, asked of its server when that can be done, and the path of another
    handoff that has the same one, or empty text."""
    host = HOSTS.get(project.service)
    if host is None:
        return RepoId(""), ""
    found = github_id(project.name)
    return found, other_handoff(root, host, found.id, leave_out) if found.id else ""


def report_no_id(project: Project, found: RepoId) -> None:
    if project.service in HOSTS and not found.id:
        status_line(
            "OK", f"The repo's ID wasn't saved ({found.why}). The handoff works without it."
        )


def files_in(folder: Path) -> list[Path]:
    """The files directly in a folder, in name order. A handoff's files are all directly in its
    folder, and a folder in it is another project's, such as one of a GitLab subgroup with the same
    name."""
    return sorted(path for path in folder.iterdir() if path.is_file()) if folder.is_dir() else []


def only_a_pointer(root: Path, folder: Path) -> bool:
    """Whether all a folder has is a project.json that says this PC uses another PC's handoff."""
    names = [path.name for path in files_in(folder)]
    return names == [PROJECT_FILE] and shared_target(root, folder) is not None


def remove_empty(folder: Path, root: Path) -> None:
    """Removes a folder, then each one above it up to handoffs/, for as long as they're empty."""
    while folder != root / HANDOFFS and root / HANDOFFS in folder.parents:
        try:
            folder.rmdir()
        except OSError:
            # Not empty, not there, or another program has it open.
            return
        folder = folder.parent


class Change:
    """Changes to files in dev-home that go into one commit, or are all put back."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.paths: dict[str, None] = {}
        self.steps_back: list[Callable[[], object]] = []

    def note(self, path: Path) -> None:
        self.paths[path.relative_to(self.root).as_posix()] = None

    def write(self, path: Path, text: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.is_file():
            before = path.read_bytes()
            self.steps_back.append(lambda: path.write_bytes(before))
        else:
            self.steps_back.append(lambda: path.unlink(missing_ok=True))
        path.write_text(text, encoding="utf-8", newline="\n")
        self.note(path)

    def delete(self, path: Path) -> None:
        before = path.read_bytes()
        path.unlink()
        self.steps_back.append(lambda: path.write_bytes(before))
        self.note(path)

    def rename(self, old: Path, new: Path) -> None:
        new.parent.mkdir(parents=True, exist_ok=True)
        old.rename(new)
        self.steps_back.append(lambda: new.rename(old))
        self.note(old)
        self.note(new)

    def commit(self, message: str, whole_folders: list[Path]) -> bool:
        """Commits every change and pushes. A folder whose every change is one of these is named
        to git whole, since Windows takes only so long a command. Returns whether it's
        committed."""
        whole = [folder.relative_to(self.root).as_posix() for folder in whole_folders]
        # The sync looks for the handoffs among the paths by name.
        paths = [
            path
            for path in self.paths
            if path.endswith(f"/{HANDOFF_FILE}") or path.rpartition("/")[0] not in whole
        ]
        return setup_commit(self.root, [*paths, *whole], message).committed

    def put_back(self) -> None:
        while self.steps_back:
            self.steps_back.pop()()


def make(
    root: Path,
    message: str,
    change_files: Callable[[Change], object],
    folders: list[Path],
    whole_folders: list[Path] | None = None,
) -> str:
    """Makes a change in dev-home as one commit, and pushes it. Returns empty text, or why nothing
    changed. Afterwards it removes each of the folders given that's left empty."""
    change = Change(root)
    why = ""
    try:
        change_files(change)
    except OSError as error:
        why = f"a file could not be changed: {error}"
    else:
        if not change.commit(message, whole_folders or []):
            why = "it could not be committed (see the lines above)"
    if why:
        change.put_back()
    for folder in folders:
        remove_empty(folder, root)
    return why


def uncommitted(root: Path, paths: list[Path]) -> str:
    """Why the files in those folders, or those files, can't be changed now: another session's
    uncommitted changes, or git failing. Empty text when they can."""
    names = [path.relative_to(root).as_posix() for path in paths]
    changed = run_git(
        root,
        "--literal-pathspecs",
        "status",
        "--porcelain",
        "--untracked-files=all",
        "--",
        *names,
    )
    if changed.code != 0:
        return f"git couldn't say whether it has uncommitted changes: {first_line(changed.err)}"
    if not changed.out:
        return ""
    files = ", ".join(line[3:] for line in changed.out)
    return f"another session may be working on it. These files have uncommitted changes: {files}"


def new_handoff(template: str, project: Project, today: date) -> str:
    """The template with its title, and with its State line's date and commit, or only the date for
    a project with no commit."""
    text = template.replace("<Project>", project.title).replace("YYYY-MM-DD", today.isoformat())
    if project.commit:
        return text.replace("<commit>", project.commit)
    return text.replace(" Up to date with `<commit>`.", "")


def in_the_way(root: Path, folder: Path) -> str:
    """What stops a handoff going into a folder: files there, or another PC's handoff that this PC
    uses. A project.json that names a handoff that's gone doesn't. Empty text when nothing does."""
    if not files_in(folder):
        return ""
    name = folder.relative_to(root).as_posix()
    target = shared_target(root, folder) if only_a_pointer(root, folder) else None
    if target is None:
        return f"There are files at {name} already"
    if (target / HANDOFF_FILE).is_file():
        used = (target / HANDOFF_FILE).relative_to(root).as_posix()
        return f"This PC uses another PC's handoff for this folder, {used}"
    return ""


def create(root: Path, project: Project, template: str, home: Path) -> int:
    """Creates the project's handoff from the template, with its project.json, and commits and
    pushes both. Returns 0, or 1 when it created nothing."""
    handoff = root / project.handoff
    folder = handoff.parent
    if handoff.exists():
        return problem(f"This project already has a handoff: {project.handoff}.")
    stopped = in_the_way(root, folder)
    if stopped:
        return problem(f"{stopped}, so nothing was created.")
    found, other = ask_for_id(root, project, [folder])
    if other:
        return problem(
            f"This repo already has a handoff, from when it had another name or address: {other}. "
            "Nothing was created. Offer to move that one instead."
        )
    data = project_data(project, found, {}, home)

    def files(change: Change) -> None:
        change.write(handoff, new_handoff(template, project, date.today()))
        if data:
            change.write(folder / PROJECT_FILE, project_text(data))

    why = make(root, f"handoff: {project.name}", files, [folder])
    if why:
        return problem(f"No handoff was created: {why}.")
    report_no_id(project, found)
    return 0


def named_folder(root: Path, value: str) -> Path | None:
    """The handoff's folder that a path in dev-home names, given as the folder or its HANDOFF.md,
    or None when there's no handoff there."""
    full = Path(os.path.abspath(root / value))
    folder = full.parent if full.name.lower() == HANDOFF_FILE.lower() else full
    if root / HANDOFFS not in folder.parents or not (folder / HANDOFF_FILE).is_file():
        return None
    return folder


def move_folder(root: Path, old: Path, new: Path, data: dict[str, Any], message: str) -> int:
    """Moves a handoff's files to another folder, with data in its project.json, and points each PC
    that uses the handoff to where it is now, in one commit that's pushed. Returns 0, or 1 when it
    moved nothing."""
    old_name, new_name = (folder.relative_to(root).as_posix() for folder in (old, new))
    pointers = pointers_to(root, old)
    # This PC may use the handoff already, and take it over.
    own_pointer = new / PROJECT_FILE
    taking_over = only_a_pointer(root, new) and own_pointer in pointers
    if not taking_over:
        stopped = in_the_way(root, new)
        if stopped:
            return problem(f"{stopped}, so nothing was moved.")
    busy = uncommitted(root, [old, *pointers])
    if busy:
        return problem(f"{old_name} was not moved: {busy}.")
    moving = files_in(old)
    alone = not any(
        path.is_dir() for path in (*old.iterdir(), *(new.iterdir() if new.is_dir() else ()))
    )

    def files(change: Change) -> None:
        if own_pointer.is_file():
            change.delete(own_pointer)
        for path in moving:
            change.rename(path, new / path.name)
        if data:
            change.write(own_pointer, project_text(data))
        elif own_pointer.is_file():
            change.delete(own_pointer)
        for pointer in pointers:
            if pointer != own_pointer:
                now = read_project(pointer.parent) | {SHARED: f"{new_name}/"}
                change.write(pointer, project_text(now))

    why = make(root, message, files, [old, new], [old, new] if alone else [])
    if why:
        return problem(f"The handoff is still at {old_name}: {why}.")
    status_line("OK", f"Moved the handoff from {old_name} to {new_name}.")
    return 0


def move(root: Path, value: str, project: Project, home: Path) -> int:
    """Moves the handoff that value names to where the project's handoff goes, and brings its
    project.json up to date. Returns 0, or 1 when it moved nothing."""
    old = named_folder(root, value)
    if old is None:
        return problem(f"There's no handoff at {value} in dev-home, so nothing was moved.")
    new = (root / project.handoff).parent
    if same_path(old, new):
        name = old.relative_to(root).as_posix()
        return problem(f"{name} is already where this project's handoff goes.")
    found, other = ask_for_id(root, project, [old, new])
    if other:
        return problem(f"This repo already has another handoff: {other}. Nothing was moved.")
    data = project_data(project, found, read_project(old), home)
    code = move_folder(root, old, new, data, f"handoff: {project.name}")
    if code == 0:
        report_no_id(project, found)
    return code


def move_to(root: Path, value: str, name: str, handoff: str) -> int:
    """Moves the handoff that value names to where the one for a repo on GitHub goes, given that
    repo's owner/repo and that handoff's path. Its project.json stays as it is. Returns 0, or 1 when
    it moved nothing."""
    old = named_folder(root, value)
    if old is None:
        return problem(f"There's no handoff at {value} in dev-home, so nothing was moved.")
    new = (root / handoff).parent
    if same_path(old, new):
        return problem(f"{old.relative_to(root).as_posix()} is already where that repo's goes.")
    return move_folder(root, old, new, read_project(old), f"handoff: {name}")


def renew(root: Path, project: Project, home: Path) -> int:
    """Saves the ID the project's repo has now beside its handoff. Returns 0, or 1 when it changed
    nothing."""
    folder = (root / project.handoff).parent
    if not (folder / HANDOFF_FILE).is_file():
        return problem("This project has no handoff in its own place, so nothing was changed.")
    found, other = ask_for_id(root, project, [folder])
    if other:
        return problem(f"This repo already has another handoff: {other}. Nothing was changed.")
    if not found.id:
        return problem(f"The repo's ID couldn't be looked up: {found.why or 'it has none'}.")
    data = project_data(project, found, {}, home)
    path = folder / PROJECT_FILE
    busy = uncommitted(root, [path])
    if busy:
        return problem(f"The repo's ID was not saved: {busy}.")
    why = make(
        root, f"handoff: {project.name}", lambda c: c.write(path, project_text(data)), [folder]
    )
    if why:
        return problem(f"The repo's ID was not saved: {why}.")
    status_line("OK", "Saved the ID this repo has now.")
    return 0


def share(root: Path, value: str, project: Project, home: Path) -> int:
    """Has this PC use another PC's handoff for the project's folder. Returns 0, or 1 when it
    changed nothing."""
    target = named_folder(root, value)
    if target is None:
        return problem(f"There's no handoff at {value} in dev-home, so nothing was changed.")
    name = target.relative_to(root).as_posix()
    if not project.folder or not name.startswith(f"{HANDOFFS}/pcs/"):
        return problem(
            "Only a folder whose handoff goes under handoffs/pcs/ can share one, and only one from "
            "there. Nothing was changed."
        )
    folder = (root / project.handoff).parent
    if same_path(target, folder):
        return problem(f"{name} is this folder's own handoff. Nothing was changed.")
    if files_in(folder) and not only_a_pointer(root, folder):
        own = folder.relative_to(root).as_posix()
        return problem(f"There are files at {own} already, so nothing was changed.")
    data = shared_data(project, name, home)
    path = folder / PROJECT_FILE
    why = make(
        root, f"handoff: {project.name}", lambda c: c.write(path, project_text(data)), [folder]
    )
    if why:
        return problem(f"The handoff is not shared: {why}.")
    status_line("OK", f"This PC now uses {name}/{HANDOFF_FILE} for this folder.")
    return 0


def unshare(root: Path, project: Project) -> int:
    """Has this PC stop using another PC's handoff for the project's folder, which leaves the
    folder with none. Returns 0, or 1 when it changed nothing."""
    folder = (root / project.handoff).parent
    if not only_a_pointer(root, folder):
        return problem("This PC uses no other PC's handoff for this folder. Nothing was changed.")
    path = folder / PROJECT_FILE
    why = make(root, f"handoff: {project.name}", lambda c: c.delete(path), [folder])
    if why:
        return problem(f"The handoff is still shared: {why}.")
    status_line("OK", "This PC no longer uses another PC's handoff for this folder.")
    return 0


def kept_data(data: dict[str, Any], host: str) -> dict[str, Any]:
    """What project.json holds for a repo on host whose handoff stays though the repo is gone, from
    what it holds now."""
    known = saved_id(data, host)
    repo = {"host": host, **({"id": known} if known else {}), "keepWhenGone": True}
    return {"repo": repo, **{key: value for key, value in data.items() if key != "repo"}}


def keep(root: Path, value: str) -> int:
    """Notes that the handoff value names stays though its repo is gone from GitHub, so that the
    check of every handoff doesn't ask about it again. Returns 0, or 1 when it changed nothing."""
    folder = named_folder(root, value)
    if folder is None:
        return problem(f"There's no handoff at {value} in dev-home, so nothing was changed.")
    name = folder.relative_to(root).as_posix()
    host = HOSTS.get(name.split("/")[1])
    if host is None:
        return problem(f"{name} isn't for a repo on GitHub. Nothing was changed.")
    path = folder / PROJECT_FILE
    busy = uncommitted(root, [path])
    if busy:
        return problem(f"{name} was not changed: {busy}.")
    text = project_text(kept_data(read_project(folder), host))
    title = name.removeprefix(f"{HANDOFFS}/").partition("/")[2]
    why = make(root, f"handoff: keep {title}", lambda c: c.write(path, text), [])
    if why:
        return problem(f"{name} was not changed: {why}.")
    status_line("OK", f"{name} stays, and won't be asked about again.")
    return 0


def delete(root: Path, value: str) -> int:
    """Deletes the handoff that value names, with its files and each project.json that says a PC
    uses it. dev-home's git history keeps them. Returns 0, or 1 when it deleted nothing."""
    folder = named_folder(root, value)
    if folder is None:
        return problem(f"There's no handoff at {value} in dev-home, so nothing was deleted.")
    name = folder.relative_to(root).as_posix()
    pointers = pointers_to(root, folder)
    busy = uncommitted(root, [folder, *pointers])
    if busy:
        return problem(f"{name} was not deleted: {busy}.")
    going = [*files_in(folder), *pointers]
    alone = not any(path.is_dir() for path in folder.iterdir())

    def files(change: Change) -> None:
        for path in going:
            change.delete(path)

    title = name.removeprefix(f"{HANDOFFS}/").partition("/")[2]
    folders = [folder, *(pointer.parent for pointer in pointers)]
    why = make(root, f"handoff: delete {title}", files, folders, [folder] if alone else [])
    if why:
        return problem(f"{name} was not deleted: {why}.")
    status_line("OK", f"Deleted {name}. dev-home's git history keeps it.")
    return 0
