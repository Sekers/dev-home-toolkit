"""Creates and moves handoffs, and keeps the project.json beside each, which tells its project apart
once its address or folder changes (decision 0119, "Which project a handoff belongs to"). The
skills reach this through place_handoff.py, which says how it's used."""

import json
import os
import re
import subprocess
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

# The server whose repo IDs can be looked up so far, by the service facts.py names. An ID is unique
# only on its own server, so project.json holds both.
HOSTS = {"github": "github.com"}
# An owner and a repo in the characters GitHub allows, lowercase as facts.py gives them, so they go
# into gh's address as they are. An owner has an underscore when a company manages the account.
GITHUB_NAME = re.compile(r"[a-z0-9_-]+/[a-z0-9._-]+")
# What gh exits with when it isn't signed in.
GH_SIGNED_OUT = 4
# As in the handoff skill's issue_status.py. gh answered such a question in 0.4 to 0.6 seconds
# (measured 2026-12-30), so this is far past a slow answer.
GH_TIMEOUT_SECONDS = 60


@dataclass(frozen=True)
class Project:
    """The project a session is in, as facts.py works it out."""

    service: str
    name: str
    # Its handoff's path in dev-home.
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
    code, out, err = run_gh(gh, "api", f"repos/{name}", "--jq", ".node_id")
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


def other_handoff(root: Path, host: str, repo_id: str, leave_out: list[Path]) -> str:
    """The path of a handoff, outside the folders to leave out, whose project.json has that ID, or
    empty text."""
    for path in sorted((root / HANDOFFS).rglob(PROJECT_FILE)):
        folder = path.parent
        if any(same_path(folder, other) for other in leave_out):
            continue
        if saved_id(read_project(folder), host) == repo_id and (folder / HANDOFF_FILE).is_file():
            return (folder / HANDOFF_FILE).relative_to(root).as_posix()
    return ""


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


def has_files(folder: Path) -> bool:
    """Whether there are files directly in a folder. A folder in it is another project's."""
    return folder.is_dir() and any(path.is_file() for path in folder.iterdir())


def remove_empty(folder: Path, root: Path) -> None:
    """Removes a folder, then each one above it up to handoffs/, for as long as they're empty."""
    while folder != root / HANDOFFS and root / HANDOFFS in folder.parents:
        try:
            folder.rmdir()
        except OSError:
            # Not empty, or another program has it open.
            return
        folder = folder.parent


def new_handoff(template: str, project: Project, today: date) -> str:
    """The template with its title, and with its State line's date and commit, or only the date for
    a project with no commit."""
    text = template.replace("<Project>", project.title).replace("YYYY-MM-DD", today.isoformat())
    if project.commit:
        return text.replace("<commit>", project.commit)
    return text.replace(" Up to date with `<commit>`.", "")


def create(root: Path, project: Project, template: str, home: Path) -> int:
    """Creates the project's handoff from the template, with its project.json, and commits and
    pushes both. Returns 0, or 1 when it created nothing."""
    handoff = root / project.handoff
    folder = handoff.parent
    if handoff.exists():
        return problem(f"This project already has a handoff: {project.handoff}.")
    if has_files(folder):
        name = folder.relative_to(root).as_posix()
        return problem(f"There are files at {name} already, so nothing was created.")
    found, other = ask_for_id(root, project, [folder])
    if other:
        return problem(
            f"This repo already has a handoff, from when it had another name or address: {other}. "
            "Nothing was created. Offer to move that one instead."
        )
    data = project_data(project, found, {}, home)
    files = {handoff: new_handoff(template, project, date.today())}
    if data:
        files[folder / PROJECT_FILE] = project_text(data)
    written: list[Path] = []
    try:
        folder.mkdir(parents=True, exist_ok=True)
        for path, text in files.items():
            written.append(path)
            path.write_text(text, encoding="utf-8", newline="\n")
    except OSError as error:
        why = f"{project.handoff} could not be written: {error}"
    else:
        paths = [path.relative_to(root).as_posix() for path in written]
        if setup_commit(root, paths, f"handoff: {project.name}").committed:
            report_no_id(project, found)
            return 0
        why = "it could not be committed (see the lines above)"
    for path in written:
        path.unlink(missing_ok=True)
    remove_empty(folder, root)
    return problem(f"No handoff was created: {why}.")


def named_folder(root: Path, value: str) -> Path | None:
    """The handoff's folder that a path in dev-home names, given as the folder or its HANDOFF.md,
    or None when there's no handoff there."""
    full = Path(os.path.abspath(root / value))
    folder = full.parent if full.name.lower() == HANDOFF_FILE.lower() else full
    if root / HANDOFFS not in folder.parents or not (folder / HANDOFF_FILE).is_file():
        return None
    return folder


def move(root: Path, value: str, project: Project, home: Path) -> int:
    """Moves the handoff that value names, with the files beside it, to where the project's
    handoff goes, brings its project.json up to date, and commits and pushes the move. Returns 0,
    or 1 when it moved nothing."""
    old = named_folder(root, value)
    if old is None:
        return problem(f"There's no handoff at {value} in dev-home, so nothing was moved.")
    new = (root / project.handoff).parent
    old_name, new_name = (folder.relative_to(root).as_posix() for folder in (old, new))
    if same_path(old, new):
        return problem(f"{old_name} is already where this project's handoff goes.")
    if has_files(new):
        return problem(f"There are files at {new_name} already, so nothing was moved.")
    changed = run_git(
        root,
        "--literal-pathspecs",
        "status",
        "--porcelain",
        "--untracked-files=all",
        "--",
        old_name,
    )
    if changed.code != 0:
        return problem(
            f"Could not see whether {old_name} has uncommitted changes, so nothing was moved. "
            f"git: {first_line(changed.err)}"
        )
    if changed.out:
        files = ", ".join(line[3:] for line in changed.out)
        return problem(
            f"Another session may be working on {old_name}, so nothing was moved. These files have "
            f"uncommitted changes: {files}."
        )
    found, other = ask_for_id(root, project, [old, new])
    if other:
        return problem(f"This repo already has another handoff: {other}. Nothing was moved.")

    before = read_project(old)
    saved = old / PROJECT_FILE
    saved_bytes = saved.read_bytes() if saved.is_file() else None
    data = project_data(project, found, before, home)
    # A handoff's files are all directly in its folder. A folder in it is another project's, such
    # as one of a GitLab subgroup with the same name, so then each file is named to git by itself.
    names = [path.name for path in sorted(old.iterdir()) if path.is_file()]
    alone = not any(
        path.is_dir() for path in (*old.iterdir(), *(new.iterdir() if new.is_dir() else ()))
    )
    moved: list[str] = []
    try:
        new.mkdir(parents=True, exist_ok=True)
        for name in names:
            (old / name).rename(new / name)
            moved.append(name)
        if data:
            (new / PROJECT_FILE).write_text(project_text(data), encoding="utf-8", newline="\n")
        else:
            (new / PROJECT_FILE).unlink(missing_ok=True)
    except OSError as error:
        why = f"{old_name} could not be moved to {new_name}: {error}"
    else:
        handoffs = [f"{old_name}/{HANDOFF_FILE}", f"{new_name}/{HANDOFF_FILE}"]
        if alone:
            paths = [*handoffs, old_name, new_name]
        else:
            both = dict.fromkeys([*names, *([PROJECT_FILE] if data else [])])
            paths = [f"{old_name}/{name}" for name in names] + [f"{new_name}/{n}" for n in both]
        if setup_commit(root, paths, f"handoff: {project.name}").committed:
            remove_empty(old, root)
            report_no_id(project, found)
            status_line("OK", f"Moved the handoff from {old_name} to {new_name}.")
            return 0
        why = "the move could not be committed (see the lines above)"
    (new / PROJECT_FILE).unlink(missing_ok=True)
    for name in moved:
        if name != PROJECT_FILE:
            (new / name).rename(old / name)
    if saved_bytes is not None:
        saved.write_bytes(saved_bytes)
    remove_empty(new, root)
    return problem(f"The handoff is still at {old_name}: {why}.")
