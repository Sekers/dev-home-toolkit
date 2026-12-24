"""The hosts dev-home can be on, one entry each in HOSTS, with each host's own code in a module
beside this file, such as github.py (decision 0100, "Kind first").

dev-home works only on GitHub so far. How setup tells which host a dev-home is on is decided when
a second one is built (decision 0086, "dev-home's host"); until then, dev_home_host gives the only
one. What sync.py and setup print about dev-home's host takes its name from here, apart from the
labels and help in setting-definitions.json. dev-home-toolkit's own repo is on GitHub whatever host
dev-home is on, so lines about its updates name GitHub themselves."""

from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from pathlib import Path

    class HostCode(Protocol):
        """What each host's module has, which mypy checks. name is a repo's, as a person types
        it, and folder is where this PC's copy goes, or is."""

        # How a person can name their dev-home repo, for the question that asks for it.
        NAME_HELP: str

        def not_ready(self) -> str:
            """Why setup can't clone or create a dev-home there yet, with what to do about it, or
            "", said after "There is no dev-home at <folder>, and "."""

        def clone(self, name: str, folder: Path, /) -> str:
            """Clones the repo into folder, with git's long-path option on before the checkout.
            Returns why it failed, or ""."""

        def create(self, name: str, folder: Path, /) -> str:
            """Creates a private repo for the one in folder, as its remote, and pushes to it.
            Returns why it failed, with how to do it by hand, or ""."""


@dataclass(frozen=True)
class Host:
    """A host dev-home can be on: its name, as people know it, and the command-line program setup
    needs to clone or create a dev-home there."""

    name: str
    program: str


GITHUB = Host("GitHub", "gh")
HOSTS = (GITHUB,)


def dev_home_host() -> Host:
    """The host dev-home is on."""
    return HOSTS[0]


def code_for(host: Host) -> "HostCode":
    """A host's module, loaded only here, since only a missing dev-home needs it."""
    from . import github

    modules: dict[str, HostCode] = {GITHUB.name: github}
    return modules[host.name]
