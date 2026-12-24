"""GitHub's own part of setup: checking the sign-in, and cloning or creating a dev-home, all through
gh, the GitHub CLI."""

from collections.abc import Sequence
from pathlib import Path

from ..output import first_line
from ..programs import find_program, run_tool
from . import GITHUB

NAME_HELP = "owner/name, or just the name if it is under your account"


def gh(*args: str) -> tuple[int, list[str]]:
    """Runs gh, by its full path (see find_program), and returns what run_tool does, or a failure
    when it isn't there."""
    program = find_program(GITHUB.program)
    if program is None:
        return 1, [f"{GITHUB.program} isn't in any folder in PATH"]
    return run_tool(program, *args)


def not_ready() -> str:
    """Why setup can't clone or create a dev-home on GitHub yet, or "" (see HostCode)."""
    if find_program(GITHUB.program) is None:
        return (
            "cloning or creating one needs the GitHub CLI (gh). Install it, sign in with gh auth "
            "login, then run setup.py again."
        )
    if gh("auth", "status")[0] != 0:
        return "the GitHub CLI is not signed in. Run gh auth login, then run setup.py again."
    return ""


def clone(name: str, folder: Path) -> str:
    """Clones a repo into folder. Returns why it failed, or "" (see HostCode)."""
    # git's long-path option, which gh passes on to git, is on before the checkout: set
    # afterward with the other git settings, it would come too late for a path in
    # dev-home past Windows' limit (decision 0065).
    code, lines = gh("repo", "clone", name, str(folder), "--", "-c", "core.longpaths=true")
    return "" if code == 0 else f"gh: {clone_error(lines)}"


def create(name: str, folder: Path) -> str:
    """Creates a private repo for the one in folder, and pushes to it. Returns why it failed, with
    the command that does it by hand, or "" (see HostCode)."""
    where = ("--private", "--source", str(folder), "--remote", "origin", "--push")
    code, lines = gh("repo", "create", name, *where)
    if code == 0:
        return ""
    return (
        f"gh: {first_line(lines)}. Once that is fixed, run: gh repo create {name} {' '.join(where)}"
    )


def clone_error(lines: Sequence[str]) -> str:
    """Why a clone failed, in one line, from gh's output, which holds git's too: git's first
    error line, since git says "Cloning into ..." before it, or else the last line."""
    texts = [line.strip() for line in lines if line.strip()]
    errors = [text for text in texts if text.startswith(("fatal:", "error:"))]
    return (errors or texts[-1:] or ["(no message)"])[0]
