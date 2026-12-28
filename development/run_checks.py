"""The development task run-checks: picks the checks a change needs, from what changed since the
last commit, as AGENTS.md's "Testing" section says, then runs them all at once and says how each
went. With --what-if it only says which it would run. The exit code is 0 when every check passed.

- A change only to README.md or pages under docs/ runs the docs tests alone: only test_docs.py
  reads those files, and ruff and mypy check only Python.
- A change only to those and to the prose of skills' built copies runs test_docs.py and
  test_skill_scripts.py. Of a built copy, setup and the skill scripts act only on its frontmatter,
  its placeholders, and its text in backticks, copying the rest as it is, but for the text a
  placeholder leaves out by the answer to a preference, and the tests of setup
  and sync check only those, so a change anywhere else in the file is prose. One without
  frontmatter setup can find, before or after, gets the four checks. What a built copy is made
  from, a skill's SKILL.md, the passages, and the phrases, counts as prose: all of it but the name
  in a SKILL.md's frontmatter, which its built copy repeats, reaches setup only through the built
  copies, and test_skill_scripts.py fails when one isn't current.
- Anything else, or nothing at all, runs the four checks.

What changed is the working tree, staged or not, and any file git doesn't ignore that it doesn't
track yet, against the last commit. docs/development/testing.md says why, and what keeps the
smaller sets enough."""

import argparse
import re
import subprocess
import sys
import time
from collections.abc import Callable, Sequence
from pathlib import Path

DEVELOPMENT = Path(__file__).resolve().parent
REPO_ROOT = DEVELOPMENT.parent
# Each check as it's run from development/, and what runs one by hand from the repo's root.
RUN = "uv run --directory development"
WHOLE_RUN = "pytest"
FOUR_CHECKS = (
    WHOLE_RUN,
    "ruff check --config pyproject.toml ..",
    "ruff format --check --config pyproject.toml ..",
    "mypy",
)
DOCS_TESTS = ("pytest tests/test_docs.py",)
PROSE_TESTS = ("pytest tests/test_docs.py tests/test_skill_scripts.py",)
# How long the checks may take in all, in seconds, before one still running counts as failed: the
# slowest run recorded, on a laptop's battery, took 386 (docs/development/research/
# test-suite-timings.md).
DEADLINE = 1800
BUILT_COPY = re.compile(r"templates/skills/[^/]+/built/SKILL\.md")
# What build-skills makes the built copies from.
SOURCE = re.compile(
    r"templates/skills/(?:[^/]+/(?:SKILL\.md|phrases\.toml)|_shared/text/[^/]+\.(?:md|toml))"
)
# Text in backticks, from a single backtick to a fenced block, which may span lines.
IN_BACKTICKS = re.compile(r"(`+)(.+?)\1", re.DOTALL)
PLACEHOLDER = re.compile(r"\{\{[^}]*\}\}")
# A file's text at the last commit and now, each None where the file doesn't exist, by its path.
Texts = Callable[[str], tuple[str | None, str | None]]


def is_docs(path: str) -> bool:
    return path == "README.md" or path.startswith("docs/")


def split_frontmatter(text: str) -> tuple[str, str] | None:
    """A SKILL.md's frontmatter, from its opening --- line to its closing one, and the rest, or
    None when it has none. It finds the --- lines as setup does (frontmatter_value in
    internal/shared/settings.py): after a byte order mark, and with spaces around them."""
    lines = text.removeprefix("\ufeff").splitlines(keepends=True)
    if lines and lines[0].strip() == "---":
        for number, line in enumerate(lines[1:], 1):
            if line.strip() == "---":
                return "".join(lines[: number + 1]), "".join(lines[number + 1 :])
    return None


def what_code_reads(body: str) -> list[str]:
    """Everything in a SKILL.md's body that setup, the skill scripts, or the tests of setup and
    sync read: each piece of text in backticks, and each placeholder, in order."""
    return [match.group(0) for match in IN_BACKTICKS.finditer(body)] + PLACEHOLDER.findall(body)


def only_prose_changed(before: str | None, after: str | None) -> bool:
    """Whether a SKILL.md changed only in its prose: it was there before and still is, with the
    same frontmatter, and the same text in backticks and placeholders, in the same order."""
    if before is None or after is None:
        return False
    before_parts = split_frontmatter(before.replace("\r\n", "\n"))
    after_parts = split_frontmatter(after.replace("\r\n", "\n"))
    if before_parts is None or after_parts is None:
        return False
    (before_front, before_body), (after_front, after_body) = before_parts, after_parts
    return before_front == after_front and what_code_reads(before_body) == what_code_reads(
        after_body
    )


def choose(paths: Sequence[str], texts: Texts) -> tuple[str, tuple[str, ...]]:
    """The line saying why, and the checks to run, when these paths changed. It reads the
    texts of built copies only, and stops at the first path that needs the four checks."""
    if not paths:
        return "Nothing changed since the last commit, so this takes the four checks:", FOUR_CHECKS
    prose = False
    for path in paths:
        if is_docs(path):
            continue
        if SOURCE.fullmatch(path):
            prose = True
            continue
        if BUILT_COPY.fullmatch(path):
            if only_prose_changed(*texts(path)):
                prose = True
                continue
            return (
                f"{path} changed its frontmatter, a placeholder, or text in backticks, or was"
                " added or deleted, so this takes the four checks:",
                FOUR_CHECKS,
            )
        return f"{path} changed, so this takes the four checks:", FOUR_CHECKS
    if prose:
        return (
            "Only docs and the prose of skills changed, so this takes the tests that read them:",
            PROSE_TESTS,
        )
    return "Only README.md or pages under docs/ changed, so this takes the docs tests:", DOCS_TESTS


def git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-c", "core.quotepath=off", *args],
        cwd=root,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def listed(root: Path, *args: str) -> list[str]:
    """The paths a git command lists, separated by NUL characters (-z)."""
    done = git(root, *args)
    if done.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {done.stderr.strip()}")
    return [path for path in done.stdout.split("\0") if path]


def changed_paths(root: Path) -> list[str]:
    """Each file in the repo at root that differs from the last commit, or that git doesn't track
    yet and doesn't ignore, by its path from root, with forward slashes."""
    paths = listed(root, "diff", "HEAD", "--name-only", "--no-renames", "-z")
    paths += listed(root, "ls-files", "--others", "--exclude-standard", "-z")
    return sorted(set(paths))


def texts_in(root: Path) -> Texts:
    """Reads a file's text at the last commit, through git, and now, in the repo at root."""

    def texts(path: str) -> tuple[str | None, str | None]:
        before = git(root, "show", f"HEAD:{path}")
        file = root / path
        return (
            before.stdout if before.returncode == 0 else None,
            file.read_text(encoding="utf-8", errors="replace") if file.is_file() else None,
        )

    return texts


def run(checks: Sequence[str], folder: Path, deadline: float = DEADLINE) -> bool:
    """Runs the checks from folder, all at once, each as a module of the Python that runs this,
    whose environment holds the development tools. Prints how each went: a check that passed with
    the last line it printed, such as how many tests ran, and one that failed with everything it
    printed. Before it waits for the whole test run, it says so, since minutes with nothing printed
    look like it hangs. Returns whether they all passed."""
    ends = time.monotonic() + deadline
    started: list[tuple[str, subprocess.Popen[str]]] = []
    failed: list[str] = []
    try:
        for check in checks:
            process = subprocess.Popen(
                [sys.executable, "-m", *check.split()],
                cwd=folder,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                encoding="utf-8",
                errors="replace",
            )
            started.append((check, process))
        # From the last, since the tests, which take the longest, come first.
        for check, process in reversed(started):
            if check == WHOLE_RUN:
                print(f"running  {check}, which can take several minutes", flush=True)
            late = ""
            try:
                output, _ = process.communicate(timeout=max(0, ends - time.monotonic()))
            except subprocess.TimeoutExpired:
                process.kill()
                output, _ = process.communicate()
                late = f", still running after {deadline:g} seconds"
            if process.returncode == 0 and not late:
                last = output.rstrip().rpartition("\n")[2].strip("= ")
                print(f"passed   {check}{f': {last}' if last else ''}", flush=True)
            else:
                failed.append(check)
                print(f"FAILED   {check}{late}\n{output.rstrip()}", flush=True)
    finally:
        for _, process in started:
            if process.poll() is None:
                process.kill()
    if failed:
        print(f"{len(failed)} of {len(checks)} failed: {'; '.join(failed)}")
    else:
        print("Every check passed.")
    return not failed


def main(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="tasks.py run-checks",
        description="Picks the checks a change needs before a commit, and runs them.",
        allow_abbrev=False,
    )
    parser.add_argument(
        "--what-if", action="store_true", help="show which checks it would run, and run none"
    )
    options = parser.parse_args(argv)
    try:
        why, checks = choose(changed_paths(REPO_ROOT), texts_in(REPO_ROOT))
    except (RuntimeError, OSError) as error:
        why, checks = f"{error}, so this takes the four checks:", FOUR_CHECKS
    print(why, flush=True)
    if options.what_if:
        for check in checks:
            print(f"{RUN} {check}")
        return 0
    return 0 if run(checks, DEVELOPMENT) else 1
