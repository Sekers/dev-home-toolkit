"""The files dev-home-toolkit owns in dev-home and commits there, README.md, .gitignore, and
.gitattributes: which version of them this copy of dev-home-toolkit has, which one dev-home has, and
what that means for a PC that shares the dev-home (decision 0070, "Who owns each file in
dev-home"). Setup keeps them current with this, and the update check sees by it that another PC
runs a newer dev-home-toolkit.

The files have one version number together, which goes up each time any of their templates changes,
and a fingerprint of their texts. dev-home-files.json, beside this module, lists the fingerprint of
each version, the current one last, so the number is how many it lists. dev-home.json says which
version dev-home has:

    "files": { "version": 2, "fingerprint": "3f9c2ab1d0e4" }

So a PC can tell what to do without knowing any other version's texts: a lower number in dev-home
is an older version, which it brings up to date; a higher one is from a newer dev-home-toolkit; and
the same number with another fingerprint is from a different one, such as a fork.
"""

import contextlib
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .settings import TOOLKIT_ROOT, read_dev_home_settings

FILES = ("README.md", ".gitignore", ".gitattributes")
TEMPLATES = TOOLKIT_ROOT / "templates" / "dev-home"
VERSIONS_PATH = Path(__file__).with_name("dev-home-files.json")
# dev-home.json's key for the version dev-home has.
KEY = "files"
# The version in dev-home that an update check on this PC has already looked for (decision 0068,
# "Versions and layouts in dev-home").
UPDATE_CHECK = TOOLKIT_ROOT / "internal" / ".generated" / "update-check.json"


@dataclass(frozen=True)
class Version:
    """A version of the files: its number, 0 for none, and the fingerprint of their texts."""

    number: int = 0
    fingerprint: str = ""

    @property
    def entry(self) -> dict[str, Any]:
        """What dev-home.json holds for it."""
        return {"version": self.number, "fingerprint": self.fingerprint}


def as_written(data: bytes) -> bytes:
    """A file's text with LF line breaks, as git keeps it, however this PC has it."""
    return data.replace(b"\r\n", b"\n")


def templates() -> dict[str, bytes]:
    """Each file's text as this dev-home-toolkit writes it, by its path in dev-home. The same on
    every PC, so none has anything to fill in."""
    return {name: as_written((TEMPLATES / name).read_bytes()) for name in FILES}


def fingerprint_of(texts: dict[str, bytes]) -> str:
    """The first 12 hex digits of the SHA-256 of the files' texts, each after its name and size."""
    digest = hashlib.sha256()
    for name in FILES:
        digest.update(f"{name} {len(texts[name])}\n".encode())
        digest.update(texts[name])
    return digest.hexdigest()[:12]


def this_toolkit() -> Version | None:
    """The version this dev-home-toolkit has, or None while its templates aren't the ones its last
    version is for, as when a developer is partway through changing them: setup writes nothing
    then, so a dev-home never gets a text that has no version."""
    listed = json.loads(VERSIONS_PATH.read_text(encoding="utf-8"))["fingerprints"]
    version = Version(len(listed), listed[-1])
    return version if fingerprint_of(templates()) == version.fingerprint else None


def version_in(data: dict[str, Any]) -> Version:
    """The version dev-home.json's data says dev-home has: number 0 when it says none, or nothing
    that can be used."""
    entry = data.get(KEY)
    if not isinstance(entry, dict):
        return Version()
    number, fingerprint = entry.get("version"), entry.get("fingerprint")
    if isinstance(number, bool) or not isinstance(number, int) or number < 1:
        return Version()
    return Version(number, fingerprint if isinstance(fingerprint, str) else "")


def newer_version(content_root: Path) -> int:
    """The number of dev-home's version when it's higher than this dev-home-toolkit's, so another
    PC runs a newer one, or 0."""
    found = read_dev_home_settings(content_root)
    ours = this_toolkit()
    if found.layout or ours is None:
        return 0
    theirs = version_in(found.data)
    return theirs.number if theirs.number > ours.number else 0


def looked_for() -> int:
    """The version an update check on this PC last looked for because dev-home has it, or 0."""
    try:
        found = json.loads(UPDATE_CHECK.read_text(encoding="utf-8"))["alreadyCheckedFor"]
    except (OSError, ValueError, KeyError, TypeError):
        return 0
    return found if isinstance(found, int) else 0


def note_looked_for(number: int) -> None:
    """Notes that an update check that reached GitHub looked for that version. When it can't be
    noted, the next sync only checks GitHub again."""
    with contextlib.suppress(OSError):
        UPDATE_CHECK.write_text(
            json.dumps({"alreadyCheckedFor": number}, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )


def settings_text(data: dict[str, Any], version: Version) -> str:
    """dev-home.json's text with that version of the files, and every other key as it was."""
    return json.dumps({**data, KEY: version.entry}, indent=2) + "\n"


def lost_patterns(before: bytes, after: bytes) -> list[str]:
    """The lines of an ignore or attributes file that its new text doesn't have, without comments
    and empty lines."""

    def lines(data: bytes) -> list[str]:
        rows = data.decode("utf-8", errors="replace").splitlines()
        return [row.strip() for row in rows if row.strip() and not row.lstrip().startswith("#")]

    kept = set(lines(after))
    return [line for line in lines(before) if line not in kept]
