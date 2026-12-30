"""The files dev-home-toolkit keeps current in dev-home, README.md, .gitignore, and .gitattributes:
internal/shared/dev_home_files.py, what a sync's setup does with them, and the update check when
another PC runs a newer dev-home-toolkit (decision 0070, "Who owns each file in dev-home").

The syncs are real, with a remote for dev-home and one for the sandbox's copy of this repo. Another
PC is a commit pushed from this one, as dev-home gets it. Each test finds both repos as the first
one did.
"""

import contextlib
import json
import re
from collections.abc import Iterator
from itertools import pairwise
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from helpers import (
    REPO_ROOT,
    Run,
    Sandbox,
    git,
    hook,
    on_this_pc,
    run_python,
    sandbox_for,
    shared_module,
    write_text,
)

pytestmark = pytest.mark.xdist_group("dev-home-files")

FILES = ("README.md", ".gitignore", ".gitattributes")
LISTED = r"README\.md, \.gitignore, and \.gitattributes"
VERSIONS = "internal/shared/dev-home-files.json"
OTHER = rf"^PROBLEM\s+dev-home's {LISTED} come from a different dev-home-toolkit than this PC's"
NEWER = r"^UPDATE\s+Another PC that shares this dev-home runs a newer dev-home-toolkit"


@pytest.fixture(scope="module")
def sandbox(request: pytest.FixtureRequest) -> Iterator[Sandbox]:
    for box in sandbox_for(request, "dev-home-files", toolkit_repo=True):
        first = run_python(box, "sync.py")
        assert first.code == 0, str(first)
        yield box


@pytest.fixture
def box(sandbox: Sandbox) -> Iterator[Sandbox]:
    """The sandbox, whose dev-home, copy of this repo, and remotes go back afterwards to how the
    test found them."""
    repos = (sandbox.content, sandbox.toolkit, sandbox.upstream)
    before = [git("-C", str(repo), "rev-parse", "HEAD")[0] for repo in repos]
    yield sandbox
    for repo, commit in zip(repos, before, strict=True):
        git("-C", str(repo), "reset", "--quiet", "--hard", commit)
        git("-C", str(repo), "clean", "--quiet", "-fd")
        git("-C", str(repo), "push", "--quiet", "--force", "origin", "HEAD:main")
        git("-C", str(repo), "fetch", "--quiet")
    (sandbox.generated / "update-check.json").unlink(missing_ok=True)


@pytest.fixture
def module(sandbox: Sandbox) -> ModuleType:
    return shared_module(sandbox, "dev_home_files")


def append(path: Path, line: str) -> None:
    write_text(path, path.read_text(encoding="utf-8") + line + "\n")


def sync(box: Sandbox) -> Run:
    return run_python(box, "sync.py")


def held(box: Sandbox, name: str) -> str:
    return (box.content / name).read_text(encoding="utf-8")


def shipped(box: Sandbox, name: str) -> str:
    return (box.toolkit / "templates" / "dev-home" / name).read_text(encoding="utf-8")


def settings(box: Sandbox) -> dict[str, Any]:
    data: dict[str, Any] = json.loads(held(box, "dev-home.json"))
    return data


def commit(repo: Path, message: str = "test: a change") -> None:
    git("-C", str(repo), "add", "--all")
    git("-C", str(repo), "commit", "--quiet", "-m", message)
    git("-C", str(repo), "push", "--quiet", "origin", "HEAD:main")


def subject(box: Sandbox) -> str:
    """The last commit's subject on dev-home's remote."""
    return git("--git-dir", str(box.remote), "log", "-1", "--format=%s", "main")[0]


def head(box: Sandbox) -> str:
    return git("-C", str(box.content), "rev-parse", "HEAD")[0]


def set_version(box: Sandbox, entry: object) -> None:
    """Has dev-home.json say dev-home has that version, as another PC's commit would."""
    data = settings(box) | {"files": entry}
    if entry is None:
        del data["files"]
    write_text(box.content / "dev-home.json", json.dumps(data, indent=2) + "\n")
    commit(box.content)


def raise_version(module: ModuleType, repo: Path, line: str) -> dict[str, Any]:
    """Changes the README's template in a copy of this repo, with a version of its own, as a
    developer does. Returns that version as dev-home.json has it."""
    templates = repo / "templates" / "dev-home"
    append(templates / "README.md", line)
    texts = {name: (templates / name).read_bytes().replace(b"\r\n", b"\n") for name in FILES}
    listed = json.loads((repo / VERSIONS).read_text(encoding="utf-8"))["fingerprints"]
    listed.append(module.fingerprint_of(texts))
    write_text(repo / VERSIONS, json.dumps({"fingerprints": listed}, indent=2) + "\n")
    return {"version": len(listed), "fingerprint": listed[-1]}


# The versions this repo has


def test_the_last_version_is_for_the_templates_as_they_are(module: ModuleType) -> None:
    listed = json.loads((REPO_ROOT / VERSIONS).read_text(encoding="utf-8"))["fingerprints"]
    folder = REPO_ROOT / "templates" / "dev-home"
    texts = {name: (folder / name).read_bytes().replace(b"\r\n", b"\n") for name in FILES}
    now = module.fingerprint_of(texts)
    assert listed[-1] == now, (
        f"A template of {', '.join(FILES)} changed, so its version has to go up: add {now!r} at "
        f"the end of the list in {VERSIONS}. Put it in place of the last one only when that one "
        "was never on main."
    )
    assert all(before != after for before, after in pairwise(listed))


def test_the_files_are_the_same_on_every_pc() -> None:
    # A path filled in would differ from PC to PC, and each PC would write its own over the last.
    folder = REPO_ROOT / "templates" / "dev-home"
    found = [name for name in FILES if "{{" in (folder / name).read_text(encoding="utf-8")]
    assert found == []


# Keeping them current


def test_a_dev_home_thats_current_gets_no_commit_and_no_line(box: Sandbox) -> None:
    before = head(box)
    result = sync(box)
    assert result.code == 0 and head(box) == before, str(result)
    assert not result.has_line(LISTED), str(result)


def test_a_dev_home_from_before_versions_gets_the_current_files_in_one_commit(
    box: Sandbox,
) -> None:
    write_text(box.content / "README.md", "# An old README\n")
    write_text(box.content / ".gitignore", "# Mine\n/AGENTS.md\n/CLAUDE.md\n*.secret\nbuild/\n")
    (box.content / ".gitattributes").unlink()
    set_version(box, None)
    result = sync(box)
    assert result.code == 0, str(result)
    assert [held(box, name) for name in FILES] == [shipped(box, name) for name in FILES]
    assert subject(box) == on_this_pc(
        box, f"dev-home: update {', '.join(FILES[:2])}, and {FILES[2]}"
    )
    assert settings(box)["files"]["version"] >= 1 and settings(box)["multiMachine"] is True
    assert git("-C", str(box.content), "status", "--porcelain") == []
    assert result.has_line(rf"^WROTE\s+dev-home's {LISTED}, updated to this .* git history\."), str(
        result
    )
    # The end user's own patterns are named, with where they go.
    assert result.has_line(r"\.gitignore no longer has: \*\.secret, build/\. .*skills/\.gitignore")
    after = head(box)
    again = sync(box)
    assert head(box) == after and not again.has_line(r"^WROTE\s"), str(again)


def test_an_edit_is_put_back_once_its_committed(box: Sandbox) -> None:
    append(box.content / "README.md", "A line of mine.")
    append(box.content / ".gitignore", "*.mine")
    before = head(box)
    result = sync(box)
    # Not committed yet, so another session may still be working on it.
    assert head(box) == before and "A line of mine." in held(box, "README.md"), str(result)
    assert not result.has_line(r"^WROTE\s"), str(result)
    commit(box.content)
    result = sync(box)
    assert result.code == 0 and held(box, "README.md") == shipped(box, "README.md"), str(result)
    assert subject(box) == on_this_pc(box, "dev-home: put back README.md and .gitignore")
    line = r"^WROTE\s+dev-home's README\.md and \.gitignore, put back to .* doesn't last\. What was"
    assert result.has_line(line), str(result)
    assert result.has_line(r"\.gitignore no longer has: \*\.mine\."), str(result)
    assert "A line of mine." in "\n".join(git("-C", str(box.content), "show", "HEAD~1:README.md"))


def test_one_file_with_uncommitted_changes_doesnt_hold_back_the_others(box: Sandbox) -> None:
    write_text(box.content / ".gitattributes", "* text=auto\n")
    set_version(box, None)
    append(box.content / "README.md", "Being written.")
    result = sync(box)
    assert held(box, ".gitattributes") == shipped(box, ".gitattributes"), str(result)
    assert "Being written." in held(box, "README.md"), str(result)
    assert subject(box) == on_this_pc(box, "dev-home: update .gitattributes")
    commit(box.content)
    result = sync(box)
    assert held(box, "README.md") == shipped(box, "README.md"), str(result)


def test_waits_while_dev_home_json_has_uncommitted_changes(box: Sandbox) -> None:
    write_text(box.content / "README.md", "# An old README\n")
    set_version(box, None)
    data = settings(box) | {"x": 1}
    write_text(box.content / "dev-home.json", json.dumps(data, indent=2) + "\n")
    before = head(box)
    result = sync(box)
    assert result.code == 0 and head(box) == before, str(result)
    assert settings(box) == data and held(box, "README.md") == "# An old README\n"


def test_a_deleted_file_comes_back(box: Sandbox) -> None:
    (box.content / "README.md").unlink()
    result = sync(box)
    assert result.code == 0 and held(box, "README.md") == shipped(box, "README.md"), str(result)
    git("-C", str(box.content), "rm", "--quiet", ".gitattributes")
    commit(box.content)
    result = sync(box)
    assert result.code == 0, str(result)
    assert held(box, ".gitattributes") == shipped(box, ".gitattributes")
    assert subject(box) == on_this_pc(box, "dev-home: put back .gitattributes")


def test_windows_line_breaks_arent_an_edit(box: Sandbox, module: ModuleType) -> None:
    # In a template, as a clone whose git changes them has it, or in dev-home.
    for folder in (box.toolkit / "templates" / "dev-home", box.content):
        path = folder / "README.md"
        path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    assert module.this_toolkit() is not None, "its templates still have their version"
    before = head(box)
    result = sync(box)
    assert result.code == 0 and head(box) == before and not result.has_line(r"^WROTE"), str(result)


def test_a_commit_that_isnt_made_leaves_everything_as_it_was(box: Sandbox) -> None:
    write_text(box.content / "README.md", "# An old README\n")
    set_version(box, None)
    before = settings(box)
    with hook(box.content / ".git", "pre-commit", "exit 1\n"):
        result = sync(box)
    assert result.code == 1 and not result.has_line(r"^WROTE\s"), str(result)
    assert held(box, "README.md") == "# An old README\n" and settings(box) == before
    assert git("-C", str(box.content), "status", "--porcelain") == []
    result = sync(box)
    assert result.code == 0 and held(box, "README.md") == shipped(box, "README.md"), str(result)


def test_setup_by_hand_leaves_them_to_the_next_sync(box: Sandbox) -> None:
    # It hasn't just brought in what other PCs pushed.
    write_text(box.content / "README.md", "# An old README\n")
    set_version(box, None)
    result = run_python(box, "setup.py")
    assert result.code == 0 and held(box, "README.md") == "# An old README\n", str(result)
    assert result.has_line(rf"^OK\s+dev-home's {LISTED}: the next sync updates them"), str(result)


def test_templates_with_no_version_yet_are_never_written(box: Sandbox) -> None:
    # As while a developer whose own setup runs from this folder is changing them.
    append(box.toolkit / "templates" / "dev-home" / "README.md", "Half a senten")
    set_version(box, None)
    before = head(box)
    result = sync(box)
    assert result.code == 0 and head(box) == before, str(result)


@pytest.mark.parametrize(
    "entry", [7, "2", [], {}, {"version": "2"}, {"version": True}, {"version": 0}, {"version": -3}]
)
def test_a_version_that_isnt_one_counts_as_none(module: ModuleType, entry: object) -> None:
    assert module.version_in({"files": entry}) == module.Version()


# A newer dev-home-toolkit on another PC


@contextlib.contextmanager
def installing_updates(box: Sandbox, *, automatically: bool) -> Iterator[None]:
    """This PC's answer to whether syncs install updates, for the length of the block."""
    path = box.toolkit / "local-settings.json"
    before = path.read_bytes()
    data = json.loads(before)
    data.setdefault("updates", {})["installAutomatically"] = automatically
    write_text(path, json.dumps(data, indent=2) + "\n")
    try:
        yield
    finally:
        path.write_bytes(before)


def test_a_pc_thats_behind_checks_for_the_update_at_once_and_installs_it(
    box: Sandbox, module: ModuleType
) -> None:
    # The sync before has just checked, so the next check isn't due for a day.
    assert not sync(box).has_line(r"^(?:UPDATE|PULLED)\s")
    newer = raise_version(module, box.upstream, "From the update.")
    commit(box.upstream, "readme: a line")
    write_text(box.content / "README.md", "# From the newer one\n")
    set_version(box, newer)
    with installing_updates(box, automatically=True):
        result = sync(box)
    assert result.has_line(r"^PULLED\s+1 commit to dev-home-toolkit\."), str(result)
    # The same sync's setup runs the new version, which puts back what isn't its text.
    assert held(box, "README.md").endswith("From the update.\n"), str(result)
    assert not result.has_line(NEWER) and not result.has_line(OTHER), str(result)
    assert settings(box)["files"] == newer


def test_a_pc_thats_behind_says_so_until_its_updated_and_writes_nothing(
    box: Sandbox, module: ModuleType
) -> None:
    newer = raise_version(module, box.upstream, "From the update.")
    commit(box.upstream, "readme: a line")
    write_text(box.content / "README.md", "# From the newer one\n")
    set_version(box, newer)
    for _ in range(2):
        with installing_updates(box, automatically=False):
            result = sync(box)
        assert result.has_line(r"^UPDATE\s+1 commit waiting in dev-home-toolkit"), str(result)
        assert result.has_line(NEWER) and not result.has_line(OTHER), str(result)
        assert held(box, "README.md") == "# From the newer one\n", str(result)


def test_the_early_check_comes_once_for_each_version(
    box: Sandbox, module: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    update = shared_module(box, "update")
    monkeypatch.setattr(update, "last_fetch_age", lambda git_dir: 60.0)
    set_version(box, {"version": 90, "fingerprint": "0" * 12})
    assert module.newer_version(box.content) == 90
    assert update.check_is_due(90)
    assert update.quiet_check(box.content) == (0, False)
    assert module.looked_for() == 90 and not update.check_is_due(90)
    assert update.check_is_due(91), "a version no check has looked for yet"
    assert not update.check_is_due(), "nothing newer, and the last check was a minute ago"
    set_version(box, {"version": 1, "fingerprint": "0" * 12})
    assert module.newer_version(box.content) == 0


def test_offline_a_newer_version_is_never_called_another_toolkits(box: Sandbox) -> None:
    address = git("-C", str(box.toolkit), "remote", "get-url", "origin")[0]
    set_version(box, {"version": 90, "fingerprint": "0" * 12})
    git("-C", str(box.toolkit), "remote", "set-url", "origin", str(box.root / "gone.git"))
    try:
        result = sync(box)
    finally:
        git("-C", str(box.toolkit), "remote", "set-url", "origin", address)
    assert result.has_line(r"^OFFLINE\s+Could not check dev-home-toolkit"), str(result)
    assert result.has_line(NEWER) and not result.has_line(OTHER), str(result)


# Another dev-home-toolkit, such as a fork, and switching to and from one


def answer_command(box: Sandbox) -> str:
    """The answer --configure lists for the question about another dev-home-toolkit."""
    listing = run_python(box, "setup.py", "--configure")
    text = "\n".join(listing.lines)
    assert "Waiting for your answer" in text, text
    found = re.search(r"Command: --configure '(dev-home\.json=this-pc@[0-9a-f]{12})'", text)
    assert found is not None, text
    return found.group(1)


@pytest.mark.parametrize(
    "entry",
    [{"version": 1, "fingerprint": "0" * 12}, {"version": 90, "fingerprint": "0" * 12}],
    ids=["the same version", "a higher version"],
)
def test_another_toolkits_files_stay_until_a_person_chooses(
    box: Sandbox, module: ModuleType, entry: dict[str, Any]
) -> None:
    if entry["version"] == 1:
        entry = entry | {"version": module.this_toolkit().number}
    write_text(box.content / "README.md", "# The fork's README\n")
    set_version(box, entry)
    before = head(box)
    for _ in range(2):
        result = sync(box)
        assert result.has_line(OTHER) and not result.has_line(NEWER), str(result)
        assert result.has_line(r"needs dev-home-toolkit from the same source\. .*/dev-home conf")
        assert head(box) == before, "a PC never writes over another's by itself"

    answer = answer_command(box)
    refused = run_python(box, "setup.py", "--configure", answer[:-12] + "0" * 12)
    assert refused.code == 1 and refused.has_line(r"changed since --configure showed it")
    assert head(box) == before
    refused = run_python(box, "setup.py", "--configure", answer.replace("this-pc", "theirs"))
    assert refused.has_line(r"takes one of these answers: this-pc, not theirs"), str(refused)

    result = run_python(box, "setup.py", "--configure", answer)
    assert result.code == 0, str(result)
    assert result.has_line(r"^WROTE\s+dev-home's README\.md, updated to .* the same source\.$")
    assert held(box, "README.md") == shipped(box, "README.md")
    assert settings(box)["files"] == module.this_toolkit().entry
    assert subject(box) == on_this_pc(box, "dev-home: update README.md")
    assert not sync(box).has_line(OTHER)
    listing = run_python(box, "setup.py", "--configure")
    assert not listing.has_line(r"Waiting for your answer"), str(listing)


def test_switching_to_a_fork_and_back_to_the_original(box: Sandbox, module: ModuleType) -> None:
    original = module.this_toolkit().entry
    fork = box.root / "fork.git"
    work = box.root / "fork"
    git("clone", "--quiet", "--bare", str(box.toolkit_remote), str(fork))
    git("clone", "--quiet", str(fork), str(work))
    forked = raise_version(module, work, "The fork's line.")
    commit(work, "readme: the fork's line")

    # As docs/reference/scripts.md says: the fork's higher version arrives by itself.
    git("-C", str(box.toolkit), "remote", "set-url", "origin", str(fork))
    git("-C", str(box.toolkit), "fetch", "--quiet")
    git("-C", str(box.toolkit), "merge", "--quiet", "--ff-only", "@{upstream}")
    result = sync(box)
    assert settings(box)["files"] == forked, str(result)
    assert held(box, "README.md").endswith("The fork's line.\n")

    # Back again: the original's version is lower, so a person says so.
    git("-C", str(box.toolkit), "remote", "set-url", "origin", str(box.toolkit_remote))
    git("-C", str(box.toolkit), "fetch", "--quiet", "origin")
    git("-C", str(box.toolkit), "reset", "--quiet", "--keep", "origin/main")
    result = sync(box)
    assert result.has_line(OTHER) and settings(box)["files"] == forked, str(result)
    result = run_python(box, "setup.py", "--configure", answer_command(box))
    assert result.code == 0 and settings(box)["files"] == original, str(result)
    assert held(box, "README.md") == shipped(box, "README.md")
    assert not sync(box).has_line(OTHER)
