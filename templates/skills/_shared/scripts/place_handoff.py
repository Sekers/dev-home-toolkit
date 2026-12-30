"""Creates the current project's handoff, or moves, shares, keeps, or deletes one, then commits and
pushes that.

Called by: dev-home, handoff

Run it only after the user's yes to what it will do. In the project's folder:

    create                  makes the handoff from the handoff skill's template, with its title,
                            today's date, and the project's current commit filled in
    move "<path>"           moves the handoff at that path in dev-home, such as
                            handoffs/github/you/old-name/HANDOFF.md, to where this project's goes,
                            with every file beside it
    move-to "<owner/repo>"  moves the handoff in this project's place to where that GitHub repo's
                            goes, for one that's that repo's
    renew                   saves the ID this repo has now beside its handoff, for a repo that was
                            deleted and made again
    share "<path>"          has this PC use another PC's handoff for this folder, for a folder
                            that's on both
    unshare                 has this PC stop doing that, which leaves the folder with no handoff

In any folder:

    move-to "<owner/repo>" "<path>"
                            moves the handoff at that path to where that GitHub repo's goes
    keep "<path>"           notes that the handoff at that path stays though its repo is gone from
                            GitHub, so /dev-home check-handoffs doesn't ask about it again
    delete "<path>"         deletes the handoff at that path, which dev-home's git history keeps

It keeps the project.json beside each handoff, which tells the project apart once its address or
folder changes: for a repo on GitHub, the repo's permanent ID, asked of GitHub through gh; for a
folder with a handoff only on this PC, the folder; and for a shared handoff, where it is. Decision
0119, "Which project a handoff belongs to", says what each is for. When GitHub can't be asked, a new
handoff is created without the ID, and one that moves keeps the ID it had. A handoff that moves, or
is deleted, takes along what other PCs that share it have.

It finds the handoff's place as facts.py does, and works through the code in dev-home-toolkit's
internal/shared/, as prepare.py does, so the commit is the sync's own. It changes nothing, and says
why in a PROBLEM line, when:

- the project already has a handoff, or there are files where one goes
- this repo already has a handoff somewhere else, by its ID
- a handoff to move or delete, or the project.json of one to keep, has uncommitted changes, since
  another session may be working on it
- the commit fails, in which case it puts everything back

The other lines are the sync's, such as COMMITTED and PUSHED, and OK for what it did. It always
exits 0, as prepare.py does: everything it has to say is in its lines. When the skill has changed
since the agent loaded it, it prints only a RELOAD line, and does nothing.

Of facts.py, it uses own_handoff_place, service_parts, place_on, skill_changed, run_git, Request,
FactsError, CONTENT_DIR, and GENERATED_SKILLS.

Example, shortened: the skill gives the full path of python.exe, which is
internal/.python/python.exe in dev-home-toolkit's folder, and of this script.

    python.exe -I place_handoff.py --skill handoff --stamp s3f9c2ab1d0e4 create
"""

import importlib
import importlib.util
import io
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

# dev-home-toolkit's folder, filled in by setup.
TOOLKIT_DIR = "{{TOOLKIT_DIR}}"

# How many words each action may have after it, and those that work on the current project, with
# that many: the others work in any folder.
ACTIONS = {
    "create": (0,),
    "move": (1,),
    "move-to": (1, 2),
    "renew": (0,),
    "share": (1,),
    "unshare": (0,),
    "keep": (1,),
    "delete": (1,),
}
IN_A_PROJECT = {
    ("create", 0),
    ("move", 1),
    ("move-to", 1),
    ("renew", 0),
    ("share", 1),
    ("unshare", 0),
}
USAGE = (
    "Give --skill and --stamp, as the skill does, then one of: create, move, move-to, renew, "
    "share, unshare, keep, or delete. move, share, keep, and delete take a handoff's path in "
    "dev-home after them, and move-to an owner/repo and maybe a path, such as: move "
    '"handoffs/github/you/old-name/HANDOFF.md".'
)


def write_status(state: str, message: str) -> None:
    """A status line in the same format as the sync's, which skills already handle."""
    print(f"{state:<9} {message}", flush=True)


def load_from_path(name: str, path: Path, folder: Path | None = None) -> ModuleType:
    """Loads a module, or with a folder a package, by its path: python -I leaves this script's
    folder off the import path."""
    locations = [str(folder)] if folder else None
    spec = importlib.util.spec_from_file_location(name, path, submodule_search_locations=locations)
    if spec is None or spec.loader is None:
        raise ImportError(f"{path} could not be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def load_projects() -> ModuleType:
    """The code that changes handoffs, in dev-home-toolkit's internal/shared/."""
    shared = Path(TOOLKIT_DIR) / "internal" / "shared"
    package = load_from_path("dev_home_toolkit_shared", shared / "__init__.py", shared)
    return importlib.import_module(f"{package.__name__}.projects")


def move_to(facts: ModuleType, projects: ModuleType, path: str, name: str) -> None:
    """Moves the handoff at a path in dev-home to where that owner/repo's on GitHub goes."""
    parts = facts.service_parts("github", name)
    if parts is None:
        write_status("PROBLEM", f"{name} isn't an owner/repo, so nothing was moved.")
        return
    handoff = f"handoffs/{facts.place_on('github', parts)}/HANDOFF.md"
    projects.move_to(Path(facts.CONTENT_DIR), path, "/".join(parts), handoff)


def act_anywhere(facts: ModuleType, action: str, given: list[str]) -> None:
    """Does an action that works in any folder, given what came after it."""
    projects = load_projects()
    root = Path(facts.CONTENT_DIR)
    if action == "move-to":
        move_to(facts, projects, given[1], given[0])
    elif action == "keep":
        projects.keep(root, given[0])
    else:
        projects.delete(root, given[0])


def act(facts: ModuleType, place: Any, action: str, given: str) -> None:
    """Does an action on the current project, given what came after it."""
    head = facts.run_git("rev-parse", "--short", "HEAD") if place.in_repo else None
    projects = load_projects()
    project = projects.Project(
        service=place.service,
        name=place.name,
        handoff=place.handoff,
        title=place.title,
        folder=place.folder,
        commit=head.line if head is not None and head.code == 0 else "",
    )
    root, home = Path(facts.CONTENT_DIR), Path.home()
    if action == "create":
        template = facts.GENERATED_SKILLS / "handoff" / "template.md"
        projects.create(root, project, template.read_text(encoding="utf-8"), home)
    elif action == "move":
        projects.move(root, given, project, home)
    elif action == "move-to":
        move_to(facts, projects, project.handoff, given)
    elif action == "renew":
        projects.renew(root, project, home)
    elif action == "share":
        projects.share(root, given, project, home)
    else:
        projects.unshare(root, project)


def main(argv: list[str]) -> int:
    """Does what the arguments ask. Always returns 0."""
    try:
        action = argv[4] if len(argv) > 4 else ""
        if argv[0:1] != ["--skill"] or argv[2:3] != ["--stamp"] or action not in ACTIONS:
            write_status("PROBLEM", USAGE)
            return 0
        given = argv[5:]
        if len(given) not in ACTIONS[action]:
            write_status("PROBLEM", USAGE)
            return 0
        here = (action, len(given)) in IN_A_PROJECT
        facts = load_from_path("dev_home_facts", Path(__file__).with_name("facts.py"))
        try:
            changed = facts.skill_changed(facts.Request((), argv[1], argv[3]))
            if changed is not None:
                write_status("RELOAD", changed)
                return 0
            place = facts.own_handoff_place() if here else None
        except facts.FactsError as error:
            write_status("PROBLEM", f"Nothing was changed: {error}")
            return 0
        if here:
            act(facts, place, action, "".join(given))
        else:
            act_anywhere(facts, action, given)
    except Exception as error:
        # Every failure becomes a line, so the agent always gets one to act on.
        write_status("PROBLEM", f"place_handoff.py stopped: {type(error).__name__}: {error}")
    return 0


if __name__ == "__main__":
    # Agents read UTF-8, but Python writes the console's code page when its output is redirected.
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
