"""Prints facts about where a session is running, for the skills, one topic at a time.

Called by: dev-home, handoff

Name the topics you want. It prints each topic's lines, as key: value, in the order asked:

    handoff         where the current project's handoff lives in dev-home (six lines)
    missing-handoff whether another handoff may be the project's, only when it has none there
    environment     the name of the computer the session is on (one line)
    newer-commits   the project's commits since the one its handoff says was checked
    decisions       whether each decision draft's file is on the project's default branch
    skills          each skill and its state on this PC: dev-home-toolkit's own, then the user's
    preferences     the running skill's preferences on this PC (one line each)
    local-work      the project's uncommitted changes, stashes, and commits that no remote has, and
                    the leftover files on this PC that no list names
    long-items      the handoff's items, and environments' subsections, whose details belong in a
                    file of their own (one line each)

It only reports, and only from this PC: it changes nothing and never uses the network, which is
what lets a skill run it without asking first. Anything a skill needs done, rather than told,
goes in a script of its own. A test reads this file for both.

The skills named above rely on each topic's lines as they are. Add a topic freely, but change or
remove a line only after reading every skill that asks for its topic. When you add a skill that
runs this script, add it to the list above (a test compares the two).

With no topic, an unknown one, or a topic that fails, it prints the reason and no facts at all,
and exits 1.

THE SKILL'S STAMP

A skill names itself and its stamp before the topics, as in --skill handoff --stamp s3f9c2ab1d0e4.
Setup stamps each skill when it writes the skill's SKILL.md: the stamp is a fingerprint of the
skill's text, its SKILL.md and its other Markdown files, written into the skill's own commands.
An agent keeps the text of a skill it has loaded, and of the skill's files it has read, until
the user runs the skill's command again, so when the stamp given differs from the one in that
SKILL.md now, the agent is following steps that have changed since. Then this prints
why, and no facts, and exits 1. Both options are for dev-home-toolkit's own skills.

prepare.py runs this file's code inside its own process, after a sync that may have brought in a
newer copy of this file than the prepare.py already running. So keep the names and arguments of
what prepare.py uses: parse_request, skill_changed, collect, GENERATED_SKILLS, and FactsError, and
what the lines it reads say: service, missing, and checked. An argument added later, such as
collect's skill, is optional, so an older prepare.py still calls it as it did.
Three scripts load it too: the handoff skill's issue_status.py and match_handoff.py, and
place_handoff.py, each of whose descriptions says what it uses here.
And nothing here may change what the whole process shares, such as environment variables or the
current folder, except in the block that runs only when this file is run as a script.

THE HANDOFF TOPIC

Run it in the project's folder. It reads the project's origin address from the project's own git
config, so it needs no network and no sign-in, and prints six lines:

    service: github
    name: you/tool
    handoff: handoffs/github/you/tool/HANDOFF.md
    draft: .drafts/github/you/tool/issue.md
    link: ../dev-home/handoffs/github/you/tool/HANDOFF.md
    project: .

The handoff and draft paths are relative to dev-home. Everything is lowercase, so two PCs whose
addresses differ only in case get the same handoff.

The link is the handoff, and project is the project's folder (the top of this checkout), as link
targets for an agent's replies: an agent links a project file as project, a slash, and the
file's path in the project. Both are percent-encoded like a URL path, so a space becomes %20,
and both take the form that opens where the agent is running:
- In Claude Code's CLI, file:/// URLs, such as file:///C:/Users/you/dev-home/handoffs/...: the
  CLI's terminal opens those, but not a relative path. Claude Code says where it's running in
  CLAUDE_CODE_ENTRYPOINT, which is cli there.
- Everywhere else, paths relative to the current folder: some editors can't open a link to a full
  path that starts with a drive letter. When dev-home is on another drive, there's no relative
  path, so the link is the full path.

A project hosted on a service in SERVICES gets a folder under that service's name, with the rest
of the address after it: <owner>/<repo> for GitHub and Bitbucket, <group>/<project> for GitLab
(plus any subgroups), and <org>/<project>/<repo> for Azure DevOps. HTTPS and SSH addresses give
the same folder.

A project whose origin names any other computer, or a known host in a shape the script can't use,
is filed under other, by that computer's name and the path after it, such as
other/git.example.com/team/app. A network share's path, such as //nas/git/tool.git, with slashes
either way, names a computer too. So every PC with the repo finds the same handoff, whatever its
own folder is called.

Anything else gets a handoff on this PC alone, under pcs, in this PC's folder, named as rules/pcs/
names it, then the folder's name, a hyphen, and a hash of its full path, such as
pcs/office/notes-1a2b3c4d: a folder outside git, and a repo with no origin, or whose origin is a
folder on this PC, such as C:/repos/tool or one on a mapped drive, or names a computer that every
PC takes as itself: localhost, localhost.localdomain, or a name that ends in either, a 127.x
address, 0.0.0.0, or its own WSL, through //wsl$ or //wsl.localhost. Nothing about such a folder
is the same on another PC, and the hash keeps apart two folders with the same name. The path is
resolved first, following links and short names, and its letter case is ignored where the file
system ignores it, so a folder gets the same hash however a session reaches it.

A handoff's folder too long for the path budget of decision 0088, 139 characters inside dev-home,
once 60 characters of room for the files beside a handoff are added, keeps the folders above its
last one whole, and only the last is cut from its end to fit, with any hyphens, spaces, and dots
left at the cut dropped, then given a hyphen and the CRC-32 of name, as 8 hexadecimal characters
(those alone, when nothing is left), which keep apart two long names that start the same. When
the folders above leave the last no room for even its first character, as a long Azure DevOps
organization and project can, it joins with the one just above it, with a hyphen, and so on up,
only as far as it must. name stays whole, since commit messages and gh's repository use it, and
draft uses the same folders. On GitHub, cutting takes more than 61 characters of owner and
repository together, and the owner's folder always stays. A folder under pcs already ends with
its hash, so only the folder's name before it is cut, and name is the folder as cut.

A worktree uses its main checkout's origin and folder, so it shares that checkout's handoff. A
repo whose git folder isn't a .git in its checkout, such as a bare repo, a submodule, or one made
with --separate-git-dir, goes by that git folder instead.

A PC can use another PC's handoff for a folder that's on both, such as one a sync program keeps
there (decision 0119). In place of a handoff, this PC's folder under pcs then holds a project.json
whose sharedHandoff names the other's, and every line is that handoff's. When it has moved,
dev-home's history says where.

THE MISSING-HANDOFF TOPIC

Run it in the project's folder, like the handoff topic. When the project has a handoff, it prints
nothing. Otherwise it looks for one that may be the project's from before its address or folder
changed, and prints one line, how many it found:

    missing: no match
    missing: 2 matches

It looks for where dev-home's history says the handoff at this path moved to; the handoff under pcs
for this folder, from before the repo had an address; for a git repo, each handoff whose State line
names a commit the repo has; and for a folder outside git, each handoff under pcs for a folder of
the same name. match_handoff.py, the handoff skill's own, says what each match is. A repo that
shares history with another, such as a fork, matches the other's handoff, so a match alone settles
nothing.

THE ENVIRONMENT TOPIC

Prints one line, the computer's name:

    environment: PC-NAME

A handoff keeps the facts that are true on only one computer under that name, so it has to come
out the same in every session there. It's the computer's host name, the name its owner gave it,
up to the first dot, in capitals, as dev-home-toolkit names a PC everywhere.

THE NEWER-COMMITS TOPIC

Run it in the project's folder, like the handoff topic, which finds the handoff it reads. It
looks in the handoff's State line, the paragraph that starts "**State as of", for the commit the
last update checked, such as "Checked against `3f9c2ab`", and compares it with this checkout:

    checked: 3f9c2ab
    newer: 2
    behind: 0
    newer-commit: 9d4e1b7 docs: fix a link
    newer-commit: 5a0c3e2 setup: skip a missing folder

newer counts the commits this checkout has that the checked one doesn't, which the handoff may
not reflect yet, and behind counts the ones the checked commit has that this checkout doesn't,
as when another PC pushed work that hasn't been pulled here. One newer-commit line per newer
commit follows, newest first, at most ten, while newer always gives the full count. When the
paragraph names more than one commit this repo has, the checked one is the one with the fewest
commits after it.

checked can also be:
- "none": there's no handoff yet, its State line names no commit, or this isn't a git repo.
- "missing" and a hash: the State line names, in backticks, a commit this checkout doesn't have,
  so it's probably behind. Only a hash with both letters and digits counts, so a plain number or
  a word made of hex letters doesn't.

newer and behind are "unknown" whenever they can't be counted, never "none" or 0, so they can't
be read as "nothing changed". A git failure here never stops the script, so it can't hide where
the handoff is. It reads dev-home's copy as it is, so run it after a sync to compare with the
latest one.

THE DECISIONS TOPIC

Run it in the project's folder, like the handoff topic, which finds the handoff whose folder it
reads. A decision draft there, for a design the user said yes to moving into the project, names
the decision's file in the project in a line that starts "Project file:". For each such file,
in name order, it prints one line: the draft's name, then where that file stands:

    decision: build-cache.md: on origin/main
    decision: build-index.md: in this checkout, not on origin/main
    decision: build-sync.md: not on origin/main
    decision: build-tags.md: default branch unknown

The branch is the one the draft names in a line that starts "Default branch:", such as one the
user named, or else the one origin/HEAD points to, as this checkout last fetched it. With
neither, the line says default branch unknown. "In this checkout" means the file is in this
checkout's folder, committed or not. A path that isn't a file's place in the project, a branch
named that isn't here, or a git failure gives "can't tell" and why. With no draft naming a
project file, it prints nothing and asks git nothing beyond finding the handoff, which the handoff
topic does too; otherwise one batch of git, cat-file --batch-check, answers every draft at once.
A git failure here never stops the script.

THE SKILLS TOPIC

Prints one line for each skill: dev-home-toolkit's own, from the folder of generated skills that
this script's _shared folder is in, then the user's, from the skills folder in dev-home, each in
name order. A skill is a folder with a SKILL.md, as setup sees one. Each line says whose the skill
is and its state on this PC, as setup last recorded it beside the generated skills, then its
summary, in quotes after the word summary, from the same record, or, for a skill with none, its
description from the frontmatter, on one line; and then its compatibility text from there, if it
has any:

    skill: handoff (dev-home-toolkit, added to your agents): summary "Keep a private note for ..."
    skill: mac-notes (yours, not supported: works only on macOS): Keeps notes in Apple Notes.
    skill: tidy (yours, not added: setup hasn't seen it yet): Tidies a project's imports.
    skill: vpn-check (yours, added to your agents): Checks the VPN. Compatibility: Needs ...

A skill setup hasn't seen yet, such as one made since the last sync, says so, as tidy's line
does. Before setup has recorded any state, the lines say only whose each skill is.

What a skill needs that setup only warns about, a program or a Python version, is checked again
here, where the agent runs, and the state says what's missing:

    skill: jira (yours, added to your agents; jira isn't on the PATH, and the skill uses it ...

A program counts when it's in a folder that this process's PATH, the one the agent's commands
get, names by its full path, and the Python is the one running this script, the skills' own.

One of the user's skills with the same name as one of dev-home-toolkit's isn't added, and its line
says so, as setup does:

    skill: handoff (yours, not added: has the same name as a dev-home-toolkit skill): ...

It reads only this PC's copy of dev-home, so a skill added on another PC shows up after the next
sync. It runs anywhere: no project folder is needed.

THE PREFERENCES TOPIC

Prints each preference the skill named by --skill declares in its dev-home-skill.json, one line
each, by its name, with this PC's value from local-settings.json in dev-home-toolkit's folder:

    offerIssues: bug, feature

A yes-or-no preference saved as true or false prints that, a multi-select prints the options its
saved list names, or none, and a single-select prints the option saved. Anything else, such as one
that's missing, saved to follow its default, or saved as a value that can't be used, prints the
default, as setup's code reads it (a test checks the two agree); setup says when a value can't be
used. A skill that declares no preferences gets no lines. It runs anywhere: no project folder is
needed.

THE LOCAL-WORK TOPIC

Run it in the project's folder, like the handoff topic, which finds the git folder it reads. It
reports the work in the project's repo that a new session on another PC can't get (decision 0103):

    uncommitted: C:/Users/you/tool (main): 3 files
    uncommitted: C:/Users/you/tool-work (detached at 1a2b3c4): 1 file
    stashes: 1
    unpushed: 2
    unpushed-commit: 9d4e1b7 (feature): setup: skip a missing folder
    unpushed-commit: 5a0c3e2 (HEAD of C:/Users/you/tool-work): docs: fix a link

An uncommitted line names each worktree with changes not committed, untracked files included,
with its branch, or says none. The worktrees are the session's own, the main checkout, and each
one in the git folder's worktrees folder, found from its gitdir file with no git process; one
whose folder is gone is left out. A main checkout made with --separate-git-dir is found only when
the session is in it, since its git folder doesn't say where it is. stashes counts the repo's
stashes. unpushed counts the commits that no remote-tracking branch has, on any branch, tag, or
worktree's HEAD, but not a stash's, or says more than 10. One unpushed-commit line per commit
follows, newest first, at most ten, with a ref that reaches it: git picks which, so a tag can
stand for a branch.

Every git call only reads, with --no-optional-locks so that git status doesn't refresh the index,
and they run at once, each on a thread of its own. A call that fails gives "can't tell" and git's
error for what it covers, and never stops the script, because the other topics matter more.
Outside git it prints:

    uncommitted: none: this isn't a git checkout
    stashes: 0
    unpushed: 0

When this computer's part of the handoff's Environments has a bullet that starts "Leftover files:"
and names a folder in backticks, it then compares what's in that folder with the list in the
folder's README.md (decision 0115):

    leftovers: 2 not listed in temp/README.md
    leftover: flash-check/
    leftover: notes.txt
    leftover-gone: old-build

leftovers counts the files and folders there that the list doesn't name in backticks, or says
none, and a leftover line names each, in name order and at most ten. A leftover-gone line names
each one that starts a bullet of the list and isn't there any more. In the list, * stands for any
characters, as in run-*/. The folder is the one in the session's checkout, or else in another of
the project's worktrees. When it's in none of them, can't be read, or holds the project itself, the
line says can't tell and why. No git call is needed for any of it.

THE LONG-ITEMS TOPIC

Run it in the project's folder, like the handoff topic, which finds the handoff it reads. For an
audit, which moves each long item's details into a further file (decisions 0042 and 0091), it
prints one line for each item past 100 words that has no such file yet, in order: its section, the
number of its first line, its length, and its first words:

    long-item: To do, line 48, 131 words: Add search to the docs site, so that...
    long-item: Private notes, line 90, 104 words: The staging server is shared with two other...

These are the items that sync.py calls too long when a change makes them so. Then it prints the same
for each environment's subsection, with its name for the first words. The bullets that always stay
there, Before work here and Leftover files, don't count toward its length:

    long-item: Environments, line 120, 193 words: PC-NAME

With none of either, or no handoff yet, it prints nothing.

ALL TOPICS

Every line is written as UTF-8, so an accented letter in a name, path, or commit subject reaches
the agent as it is.

Example, shortened: the skills give the full path of python.exe, which is
internal/.python/python.exe in dev-home-toolkit's folder, and of this script.

    python.exe -I facts.py handoff environment
"""

import functools
import io
import json
import os
import re
import shutil
import subprocess
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import quote, unquote

# Every topic. To add one, add it here, to the description above, and to the topic functions in
# collect, with a test for its lines.
TOPICS = (
    "handoff",
    "missing-handoff",
    "environment",
    "newer-commits",
    "decisions",
    "skills",
    "preferences",
    "local-work",
    "long-items",
)

# The most newer-commit lines the newer-commits topic prints. Its newer line has the full count.
MAX_NEWER_COMMITS = 10

# The most unpushed-commit lines the local-work topic prints. Its unpushed line has the count, or
# says there are more, so that a repo with no remote, where every commit counts, asks git for no
# more than that.
MAX_UNPUSHED_COMMITS = 10

# The most leftover lines the local-work topic prints, about as many as one question can cover. Its
# leftovers line has the full count.
MAX_LEFTOVERS = 10

# Hosting services by the host name in a repo's address. To add one, add its hosts here and its
# path shape to service_parts, with a test for each address form it documents.
SERVICES = {
    "github.com": "github",
    "gitlab.com": "gitlab",
    "bitbucket.org": "bitbucket",
    "dev.azure.com": "azure-devops",
    "ssh.dev.azure.com": "azure-devops",
}

# The longest any path inside dev-home may be (decision 0088): a copy of PATH_BUDGET in
# dev-home-toolkit's internal/shared/paths.py, which a skill's script can't import, so a test
# checks that the two are the same.
PATH_BUDGET = 139

# Room for the files beside a handoff: the longest path inside a handoff's folder, HANDOFF.md
# included (decision 0088).
HANDOFF_ROOM = 60

# The longest a PC's folder under handoffs/pcs/ may be: a copy of PC_NAME_LIMIT in
# dev-home-toolkit's internal/shared/rules.py, since a handoff's PC folder is named as rules/pcs/
# names one, and a test checks that the two name a PC the same.
PC_NAME_LIMIT = 32

# dev-home's folder, filled in by setup.
CONTENT_DIR = "{{CONTENT_DIR}}"

# This PC's settings, in dev-home-toolkit's folder, filled in by setup.
LOCAL_SETTINGS = "{{TOOLKIT_DIR}}/local-settings.json"

# The file in a skill's folder that declares its preferences.
SKILL_SETTINGS = "dev-home-skill.json"
# What a preference's option may be named, as setup's settings.py has it.
OPTION_NAME = r"[A-Za-z][A-Za-z0-9-]*"

# The generated skills, beside the _shared folder that setup writes this script's own folder in, so
# that setup alone decides where the generated files go.
GENERATED_SKILLS = Path(__file__).parent.parent.parent

# What setup decided for each skill on this PC, beside the generated skills: setup alone works
# out whether a skill is added, and this script only shows it.
SKILL_STATES = GENERATED_SKILLS.parent / "skill-states.json"


class FactsError(Exception):
    """Stops without printing any fact: a guess would file the handoff in the wrong place, and a
    skill given only some of what it asked for could go on as if it had the rest."""


@dataclass(frozen=True)
class Request:
    """What a skill asked for: the topics, and the skill's name and stamp, when it gave them."""

    topics: tuple[str, ...]
    skill: str | None
    stamp: str | None


@dataclass(frozen=True)
class GitResult:
    """What a git command printed: its exit code, its output lines, and its first error line."""

    code: int
    lines: list[str]
    error: str

    @property
    def line(self) -> str:
        return self.lines[0] if self.lines else ""


@dataclass(frozen=True)
class Address:
    """A remote address's host, lowercase, and the path after it."""

    host: str
    path: str


@dataclass(frozen=True)
class HandoffPlace:
    """Where the current project's handoff lives, worked out once for every topic that needs it."""

    service: str
    name: str
    relative: str
    handoff: str
    project_root: str
    in_repo: bool
    # The repo's git folder, which its worktrees share, or empty outside git.
    git_folder: str = ""
    # The project's own name in its own letter case, for the title of a new handoff: the last part
    # of its address, or its folder's name.
    title: str = ""
    # For a handoff under handoffs/pcs/, the full path its name's hash is made from, links
    # followed. Empty for any other.
    folder: str = ""
    # The project's own folder: a repo's main checkout, or its git folder when that isn't in one.
    main_folder: str = ""
    # The repo's origin address as git has it, or empty when it has none.
    origin: str = ""


@dataclass(frozen=True)
class Match:
    """A handoff that may be the current project's: its folder in dev-home, and how it was found,
    as HISTORY, PUBLISHED, COMMIT, or SAME_NAME."""

    folder: str
    how: str


@dataclass(frozen=True)
class Worktree:
    """One of the project's worktrees: its folder, with forward slashes, and the name git's
    --source gives its HEAD."""

    folder: str
    head: str


def parse_request(argv: Sequence[str]) -> Request:
    """Reads the arguments: --skill and --stamp, each with a value, and the topics."""
    values: dict[str, str] = {}
    topics: list[str] = []
    rest = list(argv)
    while rest:
        word = rest.pop(0)
        if word in ("--skill", "--stamp"):
            if not rest:
                raise FactsError(f"{word} needs a value after it.")
            values[word] = rest.pop(0)
        elif word.startswith("-"):
            raise FactsError(f"No such option: {word}. The options are --skill and --stamp.")
        else:
            topics.append(word)
    skill = values.get("--skill")
    stamp = values.get("--stamp")
    if (skill is None) != (stamp is None):
        raise FactsError("Give --skill and --stamp together, or neither.")
    return Request(tuple(topics), skill, stamp)


def skill_changed(request: Request) -> str | None:
    """Why the skill the agent follows is out of date, or None when it matches the one on disk:
    the stamp it was given is the one in the skill's SKILL.md now. See THE SKILL'S STAMP."""
    if request.skill is None or request.stamp is None:
        return None
    name = request.skill
    if not re.fullmatch(r"[a-z0-9-]+", name):
        raise FactsError(f"No skill can be named {name}.")
    path = GENERATED_SKILLS / name / "SKILL.md"
    current = None
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        text = ""
    match = re.search(rf"--skill {re.escape(name)} --stamp ([0-9a-z]+)", text)
    if match:
        current = match.group(1)
    if current == request.stamp:
        return None
    return (
        f"The {name} skill has changed since this session loaded it, so the steps this session "
        f"has for it are out of date. Stop here, and ask the user to run the skill's command "
        f"again, such as /{name} in Claude Code or ${name} in Codex: that loads the new steps, "
        f"with no need for a new session."
    )


@functools.cache
def find_program(name: str) -> str | None:
    """A program's full path, from the folders in PATH. On Windows, a search would look in the
    current folder first, which here is a project's: a program of the same name there must
    never run, so only full paths in PATH count."""
    if sys.platform != "win32":
        return shutil.which(name)
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        if folder and Path(folder).is_absolute():
            candidate = Path(folder) / f"{name}.exe"
            if candidate.is_file():
                return str(candidate)
    return None


def run_git(*args: str, stdin: str = "", cwd: str | None = None) -> GitResult:
    """Runs git in the current folder, or in cwd, reading its output as UTF-8. Git's messages are
    in English, so "not a git repository" can be told apart from other failures. Only git's own
    environment changes, since this may run inside prepare.py's process."""
    git = find_program("git") or "git"
    done = subprocess.run(
        [git, *args],
        input=stdin,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        env=os.environ | {"LC_ALL": "C"},
        cwd=cwd,
        check=False,
    )
    lines = [line.strip() for line in done.stdout.splitlines()]
    errors = [line.strip() for line in done.stderr.splitlines() if line.strip()]
    return GitResult(done.returncode, lines, errors[0] if errors else "")


def run_together(calls: Sequence[Callable[[], GitResult]]) -> list[GitResult]:
    """The results of the calls, in order, each run on a thread of its own, so that git calls in
    different folders don't wait for each other. subprocess has already loaded threading, so this
    loads nothing more."""
    import threading

    results = [GitResult(1, [], "it gave no answer")] * len(calls)

    def run(index: int) -> None:
        try:
            results[index] = calls[index]()
        except OSError as error:
            results[index] = GitResult(1, [], str(error))

    threads = [threading.Thread(target=run, args=(index,)) for index in range(len(calls))]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return results


# A drive letter and a colon, as in C:\repos\tool, or C:repos, which git for Windows takes as a
# path on this PC too.
DRIVE_PATH = re.compile(r"^[A-Za-z]:")
# https://host/path, ssh://user@host:port/path, and the like.
URL_ADDRESS = re.compile(
    r"^[A-Za-z][A-Za-z0-9+.-]*://(?:[^@/]*@)?(?P<host>[^/:@]+)(?::\d+)?/(?P<path>.+)$"
)
# user@host:path, the short form SSH addresses use. A path after the colon never starts with a
# slash, which keeps out drive paths such as C:/repos/tool.
SCP_ADDRESS = re.compile(r"^(?:[^@/:]+@)?(?P<host>[^/:@]+):(?P<path>[^/].*)$")
# \\server\share\path, a network share, which Windows takes with forward slashes too.
SHARE_ADDRESS = re.compile(r"^(?:\\\\|//)(?P<host>[^\\/]+)[\\/](?P<path>.+)$")
# Computers that every PC takes as itself. On Linux, systemd-resolved answers localhost,
# localhost.localdomain, and every name that ends in either with the PC's own address, and a
# connection to 0.0.0.0 reaches the PC too. Windows reaches the PC's own WSL through the shares
# wsl$ and wsl.localhost, which ends in .localhost. Lowercase, as split_address compares them.
THIS_PC_HOSTS = frozenset({"localhost", "localhost.localdomain", "wsl$", "0.0.0.0"})
THIS_PC_ENDINGS = (".localhost", ".localhost.localdomain")
# 127.0.0.1 and every other address that starts with 127, each of which reaches the PC itself.
# Shorter forms, such as 127.1, count too: Windows doesn't resolve them, but other systems may
# read them as 127.0.0.1, and no computer elsewhere goes by such a name.
LOOPBACK_ADDRESS = re.compile(r"^127(?:\.[0-9]+){1,3}$")


def split_address(address: str) -> Address | None:
    """Splits a remote address that names another computer into that computer's name and the
    path after it, dropping any scheme, user name, port, and trailing .git, with forward slashes
    in the path. Returns None for anything else, such as a path on this PC, or an address that
    names this PC, such as localhost: the same address reaches a different computer from each
    PC, so it can't tell the project apart. It's a check of the text alone, with no lookup."""
    # A drive path, such as C:\repos\tool or C:repos, would otherwise look like host:path below.
    if DRIVE_PATH.match(address):
        return None
    match = URL_ADDRESS.match(address) or SHARE_ADDRESS.match(address) or SCP_ADDRESS.match(address)
    if not match:
        return None
    host = match.group("host").lower()
    if host in THIS_PC_HOSTS or host.endswith(THIS_PC_ENDINGS) or LOOPBACK_ADDRESS.match(host):
        return None
    path = match.group("path").replace("\\", "/").rstrip("/")
    if path.lower().endswith(".git"):
        path = path[:-4]
    return Address(host, path)


def service_parts(service: str, path: str) -> list[str] | None:
    """The folder names for a service's repo, from the path in its address. Returns None when
    the path doesn't have that service's usual shape."""
    # Decoded before splitting, so an encoded slash can't hide a segment from the checks below.
    parts = unquote(path).lower().split("/")
    if service == "azure-devops":
        # SSH addresses read v3/<org>/<project>/<repo>, and HTTPS ones <org>/<project>/_git/<repo>.
        # The short HTTPS form <org>/_git/<repo> is for a repo named the same as its project.
        if parts[0] == "v3":
            parts.pop(0)
        if "_git" in parts:
            at = parts.index("_git")
            parts.pop(at)
            if at == 1 and len(parts) == 2:
                parts.insert(1, parts[1])
        if len(parts) != 3:
            return None
    elif service == "gitlab":
        if len(parts) < 2:
            return None
    elif len(parts) != 2:
        return None
    if not all(is_folder_name(part) for part in parts):
        return None
    return parts


def is_folder_name(name: str) -> bool:
    """True when a name is safe as one folder in dev-home: no path tricks, and nothing Windows
    refuses in a folder name."""
    if not name.strip() or name in (".", ".."):
        return False
    if re.search(r'[\x00-\x1f<>:"/\\|?*]', name):
        return False
    if name.endswith((".", " ")):
        return False
    return not re.fullmatch(r"(con|prn|aux|nul|com[0-9]|lpt[0-9])(\..*)?", name, re.IGNORECASE)


def other_parts(address: Address) -> list[str] | None:
    """The folder names for a repo whose address names a computer no service in SERVICES fits:
    the computer's name, then each folder of the path after it, lowercase. Returns None when one
    isn't safe as a folder."""
    # Decoded before splitting, as in service_parts. An empty folder, as in team//app, is one
    # that git's address leaves out too.
    path = [part for part in unquote(address.path).lower().split("/") if part]
    parts = [address.host, *path]
    if len(parts) < 2 or not all(is_folder_name(part) for part in parts):
        return None
    return parts


def pc_folder(computer: str) -> str:
    """This PC's folder under handoffs/pcs/, from its name (computer_name): the name in lowercase,
    with any other character than a letter or a digit as a hyphen, cut to PC_NAME_LIMIT, or pc for
    an empty one: a copy of pc_folder in dev-home-toolkit's internal/shared/rules.py, which a test
    checks gives the same folder."""
    return re.sub(r"[^a-z0-9]", "-", computer.lower())[:PC_NAME_LIMIT] or "pc"


def pc_name(folder: Path) -> str:
    """The name, under handoffs/pcs/, of the handoff for a folder nothing names on another PC:
    this PC's folder, then the folder's own name, cut to fit the path budget, a hyphen, and the
    hash of its full path. The path is resolved first, following junctions, links, and short
    names, then compared in any letter case where the file system ignores case, so a folder gets
    the same hash however a session reaches it, such as through C: or c:."""
    resolved = os.path.realpath(folder)
    folder_name = Path(resolved).name.lower()
    if not is_folder_name(folder_name):
        raise FactsError(
            f'No handoff can be named after the folder "{resolved}". Run this in a project folder.'
        )
    pc = pc_folder(computer_name())
    digest = short_hash(os.path.normcase(resolved))
    return f"{pc}/{fitted_folder(f'handoffs/pcs/{pc}/', folder_name, digest)}"


def link_target(path: str) -> str:
    """Percent-encodes a forward-slash path the way a URL path is written, so it works as a
    markdown link's target: a space becomes %20. Letters, digits, and the marks a URL path allows
    stay as they are, except parentheses, which could end the link early. A drive letter stays
    too."""
    parts = []
    for part in path.split("/"):
        if re.fullmatch(r"[A-Za-z]:", part):
            parts.append(part)
        else:
            parts.append(quote(part, safe="!$&'*+,;=@"))
    return "/".join(parts)


def file_url(path: str) -> str:
    """A full path as a file:/// URL, percent-encoded as link_target does. A network path, such
    as //server/share, becomes file://server/share."""
    full = os.path.abspath(path).replace("\\", "/").rstrip("/")
    if full.startswith("//"):
        return "file:" + link_target(full)
    return "file:///" + link_target(full)


def relative_to_here(path: str) -> str:
    """A path relative to the current folder, with forward slashes, or the full path when it's
    on another drive and there's no relative one."""
    try:
        relative = os.path.relpath(path, Path.cwd())
    except ValueError:
        relative = os.path.abspath(path)
    return relative.replace("\\", "/")


def windows_length(path: str) -> int:
    """A path's length as Windows counts it, in UTF-16 units, so a character such as an emoji
    counts 2: a copy of windows_length in dev-home-toolkit's internal/shared/paths.py, which a
    test checks counts the same."""
    return len(path.encode("utf-16-le", "surrogatepass")) // 2


def fits_budget(folder: str) -> bool:
    """Whether a folder inside dev-home, written with a slash at its end, leaves the room for the
    files beside a handoff within the path budget."""
    return windows_length(folder) + HANDOFF_ROOM <= PATH_BUDGET


def short_hash(text: str) -> str:
    """The CRC-32 of a text, as 8 hexadecimal characters, which ends a handoff's folder under
    handoffs/pcs/, or one cut to fit the path budget, to keep apart two folders that start the
    same. Nothing chooses the text to make two clash, so a hash made for security adds nothing,
    and SHA-256's module took 6 to 9 ms to load."""
    # Loaded here, so only a handoff that needs a hash pays for it: about 0.2 ms.
    import binascii

    return f"{binascii.crc32(text.encode('utf-8')):08x}"


def fitted_folder(parent: str, start: str, digest: str) -> str:
    """One folder for a handoff under parent, a folder inside dev-home written with a slash at its
    end: start, cut from its end until the folder fits the path budget, with any hyphens, spaces,
    and dots left at its end dropped, then a hyphen and the digest, or the digest alone when
    nothing is left, so no folder starts with a hyphen."""
    # Every character counts at least 1, so no more than this many can fit. Cutting to it first
    # keeps the loop short, however long the name.
    most = PATH_BUDGET - HANDOFF_ROOM - windows_length(f"{parent}-{digest}/")
    start = start[: max(most, 0)]
    while start and not fits_budget(f"{parent}{start}-{digest}/"):
        start = start[:-1]
    start = start.rstrip("-. ")
    return f"{start}-{digest}" if start else digest


def shortened_place(service: str, parts: list[str], name: str) -> str:
    """Where a handoff whose folders are too long for the path budget goes, after handoffs/: the
    folders above the last stay whole, and the last is cut to fit. When the folders above leave it
    no room for even its first character, it joins with the one just above it, with a hyphen, and
    so on up, only as far as it must: keeping a folder whole hides no more of the name than
    joining it would."""
    digest = short_hash(name)
    keep = len(parts) - 1
    while keep > 0:
        above = "/".join([service, *parts[:keep]])
        if fits_budget(f"handoffs/{above}/{parts[keep][0]}-{digest}/"):
            break
        keep -= 1
    parent = "/".join([service, *parts[:keep]])
    return f"{parent}/{fitted_folder(f'handoffs/{parent}/', '-'.join(parts[keep:]), digest)}"


def place_on(service: str, parts: list[str]) -> str:
    """Where the handoff of a project with an address goes, after handoffs/."""
    name = "/".join(parts)
    relative = f"{service}/{name}"
    # A path too long for every PC to open: its last folder is cut to fit.
    if not fits_budget(f"handoffs/{relative}/"):
        return shortened_place(service, parts, name)
    return relative


def own_handoff_place() -> HandoffPlace:
    """Where the current project's own handoff goes, by its address or folder, whether or not this
    PC uses another PC's for it. Stops when it can't be told for sure."""
    if find_program("git") is None:
        raise FactsError(
            "git was not found, so the handoff can't be found. Install Git, or add it to PATH."
        )

    # The project's folder: the repo's own, from where git keeps it, so a worktree gets its main
    # checkout's. Outside a git repo, the current folder. Any other failure stops the script,
    # because treating a repo git can't read as a plain folder would give the wrong handoff.
    here = Path.cwd()
    folder = here
    common = run_git("rev-parse", "--path-format=absolute", "--git-common-dir")
    in_repo = common.code == 0 and bool(common.line)
    if in_repo:
        # A main checkout's .git is in its folder. A bare repo's, a submodule's under its
        # superproject's .git/modules/, or one kept apart with --separate-git-dir is a folder of
        # its own, named for the repo.
        git_folder = Path(common.line)
        folder = git_folder.parent if git_folder.name.lower() == ".git" else git_folder
    elif "not a git repository" not in common.error.lower():
        raise FactsError(
            f"git could not read this folder, so the handoff can't be found. git: {common.error}"
        )

    # Where the project is hosted, from its origin address, when that names another computer.
    service = "pcs"
    parts: list[str] | None = None
    title = ""
    origin_address = ""
    if in_repo:
        # Exit code 2 means there's no origin.
        origin = run_git("remote", "get-url", "origin")
        if origin.code not in (0, 2):
            raise FactsError(f"git could not read this project's origin. git: {origin.error}")
        origin_address = origin.line if origin.code == 0 else ""
        address = split_address(origin_address) if origin_address else None
        if address is not None:
            known = SERVICES.get(address.host)
            parts = service_parts(known, address.path) if known else None
            if known and parts is not None:
                service = known
            else:
                parts = other_parts(address)
                if parts is not None:
                    service = "other"
            title = unquote(address.path).rstrip("/").split("/")[-1]

    pc_path = ""
    if parts is None:
        # Nothing names it on another PC, so its handoff stays on this one. Its folder already
        # fits the path budget.
        name = pc_name(folder)
        relative = f"{service}/{name}"
        pc_path = os.path.realpath(folder)
        title = Path(pc_path).name
    else:
        # name stays whole when the folder is cut, for commit messages and gh's repository.
        name = "/".join(parts)
        relative = place_on(service, parts)

    # The project's folder: the top of this checkout, or the current folder outside one, such as
    # in a bare repo.
    project_root = str(here)
    if in_repo:
        top = run_git("rev-parse", "--show-toplevel")
        if top.code == 0 and top.line:
            project_root = top.line

    return HandoffPlace(
        service=service,
        name=name,
        relative=relative,
        handoff=f"handoffs/{relative}/HANDOFF.md",
        project_root=project_root,
        in_repo=in_repo,
        git_folder=common.line if in_repo else "",
        title=title,
        folder=pc_path,
        main_folder=str(folder),
        origin=origin_address,
    )


def from_home(path: str) -> str:
    """A folder as a project.json writes it: from ~ when it's in the home folder, links followed,
    and in full otherwise, with forward slashes: a copy of written_folder in dev-home-toolkit's
    internal/shared/projects.py, which a test checks writes the same."""
    full = os.path.realpath(path)
    home = os.path.realpath(Path("~").expanduser())
    if os.path.normcase(full) == os.path.normcase(home):
        return "~"
    if os.path.normcase(full).startswith(os.path.normcase(home) + os.sep):
        return "~/" + os.path.relpath(full, home).replace("\\", "/")
    return full.replace("\\", "/")


def has_handoff(folder: str) -> bool:
    """Whether a folder in dev-home has a handoff in it."""
    return is_file(Path(CONTENT_DIR) / folder / "HANDOFF.md")


def moved_to(folder: str) -> str:
    """Where dev-home's history says the handoff in a folder there went, followed through each
    move, or empty text when it was never there, or was deleted."""
    seen = {folder}
    while True:
        # literal, so a [ or * in a folder's name is only that.
        gone = run_git(
            "--no-optional-locks",
            "log",
            "-1",
            "--format=%H",
            "--diff-filter=D",
            "--no-renames",
            "--",
            f":(literal){folder}/HANDOFF.md",
            cwd=CONTENT_DIR,
        )
        if gone.code != 0 or not gone.line:
            return ""
        # --no-walk, since log would otherwise go on past a commit with no rename to an older one.
        # With -z, names come as they are, not quoted: R100, the old name, the new one, and so on.
        moves = run_git(
            "--no-optional-locks",
            "log",
            "--no-walk",
            "-z",
            "--format=",
            "--name-status",
            "--diff-filter=R",
            "-M",
            gone.line,
            cwd=CONTENT_DIR,
        )
        words = moves.line.split("\0")
        new = ""
        for at in range(0, len(words) - 2, 3):
            if words[at + 1] == f"{folder}/HANDOFF.md":
                new = "/".join(words[at + 2].split("/")[:-1])
        if not new or new in seen:
            return ""
        if has_handoff(new):
            return new
        seen.add(new)
        folder = new


def shared_folder(folder: str) -> str:
    """The folder in dev-home of the handoff that a project.json in a folder there says this PC
    uses in place of its own, or empty text when it names none that's there."""
    data = read_json(Path(CONTENT_DIR) / folder / "project.json")
    named = data.get("sharedHandoff") if isinstance(data, dict) else None
    if not isinstance(named, str) or not re.fullmatch(r"handoffs/pcs/[^/\\]+/[^/\\]+/?", named):
        return ""
    target = named.rstrip("/")
    return target if has_handoff(target) else moved_to(target)


def find_handoff_place() -> HandoffPlace:
    """Where the current project's handoff lives: its own place, or that of another PC's handoff
    this PC uses for it. Stops when it can't be told for sure."""
    place = own_handoff_place()
    own = f"handoffs/{place.relative}"
    if place.service != "pcs" or has_handoff(own):
        return place
    shared = shared_folder(own)
    if not shared.startswith("handoffs/pcs/"):
        return place
    relative = "/".join(shared.split("/")[1:])
    return HandoffPlace(
        service=place.service,
        name="/".join(shared.split("/")[2:]),
        relative=relative,
        handoff=f"{shared}/HANDOFF.md",
        project_root=place.project_root,
        in_repo=place.in_repo,
        git_folder=place.git_folder,
        title=place.title,
        folder=place.folder,
        main_folder=place.main_folder,
        origin=place.origin,
    )


# How a match was found: dev-home's history says the handoff at the project's path moved there; it's
# this folder's, from before the repo had an address; its State line names a commit the repo has; or
# it's for a folder of the same name.
HISTORY = "history"
PUBLISHED = "published"
COMMIT = "commit"
SAME_NAME = "same name"


def all_handoffs() -> list[str]:
    """The folder of every handoff in dev-home, in name order."""
    found: list[str] = []
    left = ["handoffs"]
    while left:
        folder = left.pop()
        if has_handoff(folder):
            found.append(folder)
        try:
            inside = [entry.name for entry in (Path(CONTENT_DIR) / folder).iterdir()]
        except OSError:
            continue
        left.extend(
            f"{folder}/{name}" for name in inside if (Path(CONTENT_DIR) / folder / name).is_dir()
        )
    return sorted(found)


# A commit in backticks, as an update writes the one it checked.
QUOTED_COMMIT = re.compile(r"`([0-9a-f]{7,64})`")


def folders_with_a_commit(folders: Sequence[str]) -> list[str]:
    """Those of the handoffs in the given folders whose State line names a commit this repo has.
    One git process for them all. It also settles whether a number or a word that could be a hash
    is one, such as one that happens to be all digits."""
    named: list[tuple[str, str]] = []
    for folder in folders:
        try:
            text = (Path(CONTENT_DIR) / folder / "HANDOFF.md").read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError):
            continue
        found = QUOTED_COMMIT.finditer(state_paragraph(text))
        named.extend((folder, match.group(1)) for match in found)
    if not named:
        return []
    check = run_git(
        "cat-file", "--batch-check", stdin="".join(f"{value}^{{commit}}\n" for _, value in named)
    )
    if check.code != 0 or len(check.lines) != len(named):
        return []
    return [
        folder
        for (folder, _), answer in zip(named, check.lines, strict=True)
        if answer.split()[1:2] == ["commit"]
    ]


def project_folder_name(folder: str) -> str:
    """The name of the folder a handoff under handoffs/pcs/ is for, lowercase: its project.json's,
    or else its own folder's, without the hash at its end."""
    data = read_json(Path(CONTENT_DIR) / folder / "project.json")
    recorded = data.get("folder") if isinstance(data, dict) else None
    if isinstance(recorded, str) and recorded.strip("/~"):
        return recorded.rstrip("/").split("/")[-1].lower()
    return re.sub(r"-?[0-9a-f]{8}$", "", folder.split("/")[-1])


def find_matches(place: HandoffPlace) -> list[Match]:
    """Each handoff that may be a project's that has none in its own place, given that place, once
    each, the surest way first."""
    own = f"handoffs/{place.relative}"
    found: dict[str, str] = {}

    def add(folder: str, how: str) -> None:
        if folder and folder != own and has_handoff(folder):
            found.setdefault(folder, how)

    add(moved_to(own), HISTORY)
    add(shared_folder(own), HISTORY)
    everything = all_handoffs()
    if place.in_repo:
        if place.service != "pcs":
            try:
                before = f"handoffs/pcs/{pc_name(Path(place.main_folder))}"
            except FactsError:
                # A folder no handoff can be named after never had one.
                before = ""
            add(before, PUBLISHED)
            add(shared_folder(before) if before else "", PUBLISHED)
        for folder in folders_with_a_commit(everything):
            add(folder, COMMIT)
    else:
        for folder in everything:
            same = project_folder_name(folder) == place.title.lower()
            if folder.startswith("handoffs/pcs/") and same:
                add(folder, SAME_NAME)
    return [Match(folder, how) for folder, how in found.items()]


def missing_lines(place: HandoffPlace) -> list[str]:
    """The missing-handoff topic's line, or none when the project has a handoff."""
    if has_handoff(f"handoffs/{place.relative}"):
        return []
    count = len(find_matches(place))
    return [f"missing: {count or 'no'} match{'es' if count > 1 else ''}"]


def handoff_lines(place: HandoffPlace) -> list[str]:
    """The handoff topic's six lines."""
    handoff_path = f"{CONTENT_DIR}/{place.handoff}"
    if os.environ.get("CLAUDE_CODE_ENTRYPOINT") == "cli":
        link = file_url(handoff_path)
        project = file_url(place.project_root)
    else:
        link = link_target(relative_to_here(handoff_path))
        project = link_target(relative_to_here(place.project_root))
    return [
        f"service: {place.service}",
        f"name: {place.name}",
        f"handoff: {place.handoff}",
        f"draft: .drafts/{place.relative}/issue.md",
        f"link: {link}",
        f"project: {project}",
    ]


def computer_name() -> str:
    """The computer's host name up to the first dot, in capitals: a copy of computer_name in
    dev-home-toolkit's internal/shared/computer.py, which a test checks gives the same name."""
    # Loaded here, so only what needs the computer's name pays for it: the environment topic, and
    # finding a handoff under handoffs/pcs/.
    import socket

    try:
        name = socket.gethostname()
    except OSError as error:
        raise FactsError(f"The system could not report this computer's name. {error}") from None
    return name.split(".")[0].upper()


def environment_lines() -> list[str]:
    """The environment topic's one line."""
    return [f"environment: {computer_name()}"]


STATE_LINE = re.compile(r"^\*\*State as of", re.IGNORECASE)
# Lowercase hex as git prints it, from a 7-character short hash to a full SHA-256 one, standing
# apart from any word or number.
COMMIT_HASH = re.compile(r"(?<![0-9A-Za-z])[0-9a-f]{7,64}(?![0-9A-Za-z])")


def state_paragraph(text: str) -> str:
    """The handoff's State line: the paragraph that starts "**State as of", joined into one
    line, or empty text when there is none."""
    lines = text.replace("\r\n", "\n").split("\n")
    for start, line in enumerate(lines):
        if STATE_LINE.match(line):
            paragraph = []
            for next_line in lines[start:]:
                if not next_line.strip():
                    break
                paragraph.append(next_line)
            return " ".join(paragraph)
    return ""


def named_commits(text: str) -> tuple[list[str], list[str]]:
    """The commits named in a handoff's State line, where an update records what it checked,
    such as "Checked against `3f9c2ab`". Returns the full hash of each one this repo has, in the
    order named and each once, and each hash in backticks that this repo doesn't have. A hash
    elsewhere in the handoff doesn't count."""
    paragraph = state_paragraph(text)
    matches = list(COMMIT_HASH.finditer(paragraph))
    if not matches:
        return [], []
    # One git process for every hash: each answer is the full hash and "commit", "missing", or
    # "ambiguous" for a short hash that matches more than one object.
    check = run_git(
        "cat-file", "--batch-check", stdin="".join(m.group() + "^{commit}\n" for m in matches)
    )
    if check.code != 0 or len(check.lines) != len(matches):
        return [], []
    found: list[str] = []
    missing: list[str] = []
    for match, answer in zip(matches, check.lines, strict=True):
        words = answer.split()
        if len(words) >= 2 and words[1] == "commit" and re.fullmatch(r"[0-9a-f]{40,64}", words[0]):
            if words[0] not in found:
                found.append(words[0])
            continue
        # Counted as a hash this checkout lacks only when written as an update writes one: in
        # backticks, with both letters and digits. A plain number, or a word such as `deadbee`,
        # isn't taken for one.
        value = match.group()
        quoted = paragraph[match.start() - 1 : match.start()] == "`" and (
            paragraph[match.end() : match.end() + 1] == "`"
        )
        has_both = re.search(r"[a-f]", value) and re.search(r"[0-9]", value)
        if answer.endswith(" missing") and quoted and has_both:
            missing.append(value)
    return found, missing


def count_both_ways(commit: str) -> tuple[int, int] | None:
    """How many commits the given one has that this checkout doesn't (behind), and how many this
    checkout has that it doesn't (newer), or None when git can't count them."""
    counts = run_git("rev-list", "--left-right", "--count", f"{commit}...HEAD")
    match = re.fullmatch(r"(\d+)\s+(\d+)", counts.line)
    if counts.code != 0 or not match:
        return None
    return int(match.group(1)), int(match.group(2))


def latest_named(commits: list[str]) -> list[str]:
    """The commits that aren't an ancestor of another one given, in the order given. An ancestor
    never has fewer commits after it than its descendant, so the latest is always among them. One
    git process for them all, so the counts that follow run once, not once per commit named;
    when git can't tell, all of them."""
    if len(commits) < 2:
        return commits
    independent = run_git("merge-base", "--independent", *commits)
    if independent.code != 0:
        return commits
    kept = set(independent.lines)
    return [commit for commit in commits if commit in kept] or commits


def newer_commit_lines(place: HandoffPlace) -> list[str]:
    """The newer-commits topic's lines. A count that can't be told is unknown, never none or 0,
    so it can't be read as "nothing changed". A git failure here never stops the script, because
    the other topics, which say where the handoff is, matter more than this one."""
    found: list[str] = []
    missing: list[str] = []
    if place.in_repo:
        try:
            text = (Path(CONTENT_DIR) / place.handoff).read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError):
            text = ""
        found, missing = named_commits(text)

    # A commit the update knew of that this checkout lacks means the checkout is probably behind,
    # even when the State line also names one it has: pulling is the safe advice.
    if missing:
        return [f"checked: missing {missing[0][:7]}", "newer: unknown", "behind: unknown"]
    if not found:
        return ["checked: none", "newer: unknown", "behind: unknown"]

    # A State line can name more than one commit, such as an earlier one in passing. The one with
    # the fewest commits after it is the latest the update knew of. Of those latest_named leaves,
    # the first named wins a tie.
    best: tuple[str, int, int] | None = None
    for commit in latest_named(found):
        counts = count_both_ways(commit)
        if counts is not None and (best is None or counts[1] < best[2]):
            best = (commit, counts[0], counts[1])
    if best is None:
        return [f"checked: {found[0][:7]}", "newer: unknown", "behind: unknown"]

    commit, behind, newer = best
    lines = [f"checked: {commit[:7]}", f"newer: {newer}", f"behind: {behind}"]
    if newer > 0:
        listing = run_git(
            "rev-list", "--oneline", f"--max-count={MAX_NEWER_COMMITS}", f"{commit}..HEAD"
        )
        if listing.code == 0:
            lines.extend(f"newer-commit: {line}" for line in listing.lines if line)
    return lines


# A decision draft's line naming the decision's file in the project, and the line naming the
# branch to look for it on, such as one the user named, each with the value in backticks or not.
PROJECT_FILE_LINE = re.compile(r"(?m)^Project file:[ \t]*`?([^`\r\n]+?)`?[ \t]*$")
DEFAULT_BRANCH_LINE = re.compile(r"(?m)^Default branch:[ \t]*`?([^`\s]+)`?[ \t]*$")
# A file's place in a project: folders and a name, with forward slashes, none of them empty, ".",
# or "..", and no drive letter.
PROJECT_PATH = re.compile(r"(?!.*(?:^|/)\.\.?(?:/|$))[^/\\:]+(?:/[^/\\:]+)*")


def decision_drafts(place: HandoffPlace) -> list[tuple[str, str, str | None]]:
    """Each file beside the handoff that names its decision's file in the project, in name
    order: the draft's name, that path, and the branch it names, if any."""
    folder = (Path(CONTENT_DIR) / place.handoff).parent
    try:
        files = sorted(
            (f for f in folder.iterdir() if f.name.endswith(".md") and f.name != "HANDOFF.md"),
            key=lambda f: f.name,
        )
    except OSError:
        return []
    drafts: list[tuple[str, str, str | None]] = []
    for file in files:
        try:
            text = file.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError):
            continue
        project_file = PROJECT_FILE_LINE.search(text)
        if project_file:
            branch = DEFAULT_BRANCH_LINE.search(text)
            drafts.append(
                (file.name, project_file.group(1).strip(), branch.group(1) if branch else None)
            )
    return drafts


def decision_lines(place: HandoffPlace) -> list[str]:
    """The decisions topic's lines: for each decision draft that names its file in the project,
    whether that file is on the project's default branch. One batch of git answers them all; a
    git failure never stops the script, because the other topics matter more."""
    drafts = decision_drafts(place)
    if not drafts:
        return []
    if not place.in_repo:
        return [f"decision: {name}: can't tell: this isn't a git checkout" for name, _, _ in drafts]

    default: str | None = None
    if any(branch is None for _, _, branch in drafts):
        head = run_git("rev-parse", "--abbrev-ref", "origin/HEAD")
        if head.code == 0 and head.line and head.line != "origin/HEAD":
            default = head.line

    # One question per branch, whether it's here at all, then one per draft, in one batch. git
    # answers each with the object's name, type, and size, or with the question and "missing":
    # a branch counts as here when it names a commit, and a file when it names a blob.
    states: dict[str, str] = {}
    asks: list[str] = []
    branches: list[str] = []
    for name, path, named in drafts:
        branch = named or default
        if branch is None:
            states[name] = "default branch unknown"
        elif not re.fullmatch(PROJECT_PATH, path):
            states[name] = "can't tell: its project file isn't a file's place in the project"
        else:
            if branch not in branches:
                branches.append(branch)
            asks.append(f"{branch}:{path}")
    found: dict[str, bool] = {}
    error = ""
    questions = [*branches, *asks]
    if questions:
        batch = run_git("cat-file", "--batch-check", stdin="".join(f"{q}\n" for q in questions))
        if batch.code == 0 and len(batch.lines) == len(questions):
            for question, answer in zip(questions, batch.lines, strict=True):
                kind = answer.split()[1:2] if len(answer.split()) == 3 else []
                found[question] = kind == ["commit" if question in branches else "blob"]
        else:
            error = batch.error or "it gave no answer"

    lines: list[str] = []
    for name, path, named in drafts:
        branch = named or default
        if name in states:
            state = states[name]
        elif error:
            state = f"can't tell: git: {error}"
        elif not found.get(branch or ""):
            state = f"can't tell: there's no branch {branch} here"
        elif found.get(f"{branch}:{path}"):
            state = f"on {branch}"
        elif (Path(place.project_root) / path).is_file():
            state = f"in this checkout, not on {branch}"
        else:
            state = f"not on {branch}"
        lines.append(f"decision: {name}: {state}")
    return lines


def forward(path: str) -> str:
    """A path with forward slashes, as git writes them."""
    return path.replace("\\", "/")


def same_folder(one: str, other: str) -> bool:
    """Whether two paths name the same folder, written either way, and on Windows in either
    letter case."""
    return os.path.normcase(os.path.normpath(one)) == os.path.normcase(os.path.normpath(other))


def project_worktrees(place: HandoffPlace) -> tuple[Worktree | None, list[Worktree]]:
    """The session's own worktree, when it's in one, and the project's other worktrees whose
    folders are there: the main checkout, when the git folder is a .git inside it, then each one
    in the git folder's worktrees folder, in name order. Each of those has a gitdir file naming
    the .git file in its folder, so no git process is needed. Git writes that path in full,
    unless worktree.useRelativePaths has it written from the gitdir file's own folder."""
    git_folder = Path(place.git_folder)
    found: list[Worktree] = []
    if git_folder.name.lower() == ".git":
        found.append(Worktree(forward(str(git_folder.parent)), "main-worktree/HEAD"))
    try:
        entries = sorted(
            (entry for entry in (git_folder / "worktrees").iterdir() if entry.is_dir()),
            key=lambda entry: entry.name,
        )
    except OSError:
        entries = []
    for entry in entries:
        try:
            named = (entry / "gitdir").read_text(encoding="utf-8").strip()
        except (OSError, UnicodeDecodeError):
            continue
        if named:
            # A full path after / replaces the folder before it, as it does in os.path.join.
            dot_git = Path(os.path.normpath(entry / named))
            found.append(Worktree(forward(str(dot_git.parent)), f"worktrees/{entry.name}/HEAD"))

    # git's --source calls the session's own worktree's HEAD plain HEAD.
    session: Worktree | None = None
    others: list[Worktree] = []
    for tree in found:
        if session is None and same_folder(tree.folder, place.project_root):
            session = Worktree(tree.folder, "HEAD")
        elif Path(tree.folder).is_dir():
            others.append(tree)
    root = Path(place.project_root)
    if session is None and ((root / ".git").is_file() or (root / ".git").is_dir()):
        session = Worktree(forward(place.project_root), "HEAD")
    return session, others


def read_status(result: GitResult) -> tuple[str, int, int]:
    """What git status --porcelain=v2 --branch printed: the branch, or "detached at" and the
    commit; how many files have changes not committed, untracked ones included; and how many
    stashes --show-stash counted."""
    branch = commit = ""
    files = stashes = 0
    for line in result.lines:
        if line.startswith("# branch.oid "):
            commit = line[len("# branch.oid ") :][:7]
        elif line.startswith("# branch.head "):
            branch = line[len("# branch.head ") :]
        elif line.startswith("# stash ") and re.fullmatch(r"\d+", line[len("# stash ") :]):
            stashes = int(line[len("# stash ") :])
        elif line[:2] in ("1 ", "2 ", "u ", "? "):
            files += 1
    if branch == "(detached)":
        branch = f"detached at {commit}"
    return branch, files, stashes


def ref_label(source: str, heads: dict[str, str]) -> str:
    """How an unpushed-commit line names the ref git's --source gave: a worktree's HEAD by the
    worktree's folder, a branch by its name, and a tag as tag and its name."""
    if source in heads:
        return heads[source]
    for prefix, label in (("refs/heads/", ""), ("refs/tags/", "tag ")):
        if source.startswith(prefix):
            return label + source[len(prefix) :]
    return source


def status_in(folder: str) -> Callable[[], GitResult]:
    """A call of git status in another worktree, for run_together."""
    return lambda: run_git(
        "--no-optional-locks", "status", "--porcelain=v2", "--branch", cwd=folder
    )


def local_work_lines(place: HandoffPlace) -> list[str]:
    """The local-work topic's lines. A git call that fails gives can't tell for what it covers,
    and never stops the script, because the other topics matter more."""
    if not place.in_repo:
        return ["uncommitted: none: this isn't a git checkout", "stashes: 0", "unpushed: 0"]
    session, others = project_worktrees(place)
    trees = ([session] if session else []) + others

    # Every call reads only. --no-optional-locks keeps git status from refreshing the index, and
    # --exclude must come before the --all it applies to.
    calls: list[Callable[[], GitResult]] = []
    if session is not None:
        own = session.folder
        calls.append(
            lambda: run_git(
                "--no-optional-locks",
                "status",
                "--porcelain=v2",
                "--branch",
                "--show-stash",
                cwd=own,
            )
        )
    calls.extend(status_in(tree.folder) for tree in others)
    calls.append(
        lambda: run_git(
            "--no-optional-locks",
            "log",
            "--exclude=refs/stash",
            "--all",
            "--not",
            "--remotes",
            "--source",
            f"--max-count={MAX_UNPUSHED_COMMITS + 1}",
            "--format=%h%x09%S%x09%s",
            cwd=place.project_root,
        )
    )
    *statuses, log = run_together(calls)

    lines: list[str] = []
    stashes = "stashes: can't tell: the session isn't in a worktree"
    for tree, status in zip(trees, statuses, strict=True):
        if status.code != 0:
            why = f"can't tell: git: {status.error or 'it gave no answer'}"
            lines.append(f"uncommitted: {tree.folder}: {why}")
            if tree is session:
                stashes = f"stashes: {why}"
            continue
        branch, files, count = read_status(status)
        if tree is session:
            stashes = f"stashes: {count}"
        if files:
            plural = "" if files == 1 else "s"
            lines.append(f"uncommitted: {tree.folder} ({branch}): {files} file{plural}")
    if not lines:
        lines.append("uncommitted: none")
    lines.append(stashes)

    if log.code != 0:
        lines.append(f"unpushed: can't tell: git: {log.error or 'it gave no answer'}")
        return lines
    commits = [line for line in log.lines if line]
    if len(commits) > MAX_UNPUSHED_COMMITS:
        lines.append(f"unpushed: more than {MAX_UNPUSHED_COMMITS}")
    else:
        lines.append(f"unpushed: {len(commits)}")
    heads = {tree.head: f"HEAD of {tree.folder}" for tree in trees}
    for line in commits[:MAX_UNPUSHED_COMMITS]:
        commit, source, subject = [*line.split("\t", 2), "", ""][:3]
        named = f"unpushed-commit: {commit} ({ref_label(source, heads)})"
        lines.append(f"{named}: {subject}" if subject else named)
    return lines


# The bullet in an environment's part of a handoff that names the folder of its leftover files; a
# name in the list that folder's README.md keeps; and the name that starts one of its bullets.
LEFTOVER_FOLDER = re.compile(r"(?m)^[-*+][ \t]+\**Leftover files:\**[ \t]*`([^`\r\n]+)`")
LISTED_NAME = re.compile(r"`([^`\r\n]+)`")
LISTED_BULLET = re.compile(r"(?m)^[-*+][ \t]+`([^`\r\n]+)`")
LEFTOVER_LIST = "README.md"


def leftover_folder(text: str, environment: str) -> str | None:
    """The folder that an environment's part of a handoff names for its leftover files, with
    forward slashes and none at the end, if it names one."""
    inside = False
    part: list[str] = []
    for line in text.splitlines():
        if line.startswith("#"):
            inside = line.strip() == f"### {environment}"
        elif inside:
            part.append(line)
    found = LEFTOVER_FOLDER.search("\n".join(part))
    return forward(found.group(1)).rstrip("/") if found else None


def leftover_lines(place: HandoffPlace) -> list[str]:
    """The local-work topic's lines on leftover files: what's in the folder the handoff names for
    this computer that the folder's own list doesn't name, and what the list names that's gone."""
    try:
        text = (Path(CONTENT_DIR) / place.handoff).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return []
    # Asked first, so a handoff that names no such folder never pays for the computer's name.
    if not LEFTOVER_FOLDER.search(text):
        return []
    shown = leftover_folder(text, computer_name())
    if not shown:
        return []

    checkouts = [place.project_root]
    if place.in_repo:
        checkouts.extend(tree.folder for tree in project_worktrees(place)[1])
    folder = next((f for f in (Path(root) / shown for root in checkouts) if f.is_dir()), None)
    if folder is None:
        return [f"leftovers: can't tell: there's no {shown}/ in {forward(place.project_root)}"]
    # The project's own folder, or one it's inside, would make the project's files look left over.
    holder = os.path.normcase(os.path.normpath(folder)).rstrip(os.sep) + os.sep
    if any(
        f"{os.path.normcase(os.path.normpath(r))}{os.sep}".startswith(holder) for r in checkouts
    ):
        return [f"leftovers: can't tell: {shown}/ holds the project itself"]
    try:
        there = {
            entry.name.lower(): f"{entry.name}/" if entry.is_dir() else entry.name
            for entry in folder.iterdir()
            if entry.name.lower() != LEFTOVER_LIST.lower()
        }
        listing = folder / LEFTOVER_LIST
        listed = listing.read_text(encoding="utf-8-sig") if listing.is_file() else ""
    except (OSError, UnicodeDecodeError) as error:
        return [f"leftovers: can't tell: {error}"]

    def top_name(written: str) -> str:
        """The file or folder in the leftover folder that a name in the list is, or is inside."""
        path = re.sub(r"^\./", "", forward(written))
        if path.lower().startswith(f"{shown.lower()}/"):
            path = path[len(shown) + 1 :]
        return path.strip("/").split("/")[0]

    def covers(listed_name: str, name: str) -> bool:
        """Whether a name in the list means this file or folder, with * for any characters."""
        return bool(re.fullmatch(re.escape(listed_name.lower()).replace(r"\*", ".*"), name))

    named = {top_name(found.group(1)) for found in LISTED_NAME.finditer(listed)}
    unlisted = [there[key] for key in sorted(there) if not any(covers(n, key) for n in named)]
    lines = [
        f"leftovers: {len(unlisted)} not listed in {shown}/{LEFTOVER_LIST}"
        if unlisted
        else "leftovers: none"
    ]
    lines.extend(f"leftover: {name}" for name in unlisted[:MAX_LEFTOVERS])
    starts = [top_name(found.group(1)) for found in LISTED_BULLET.finditer(listed)]
    gone = [n for n in dict.fromkeys(starts) if n and not any(covers(n, key) for key in there)]
    lines.extend(f"leftover-gone: {name}" for name in gone)
    return lines


# What the long-items topic lists: the most words an item may have before its details move to a file
# of its own, the sections whose items move, by how each heading starts, the line that starts an
# item, and the pointer to the file with its details. internal/shared/handoffs.py has the same, for
# the check a handoff's commit gets (a test checks that the two agree).
MOST_ITEM_WORDS = 100
MOVING_SECTIONS = (
    "Work in progress",
    "To do",
    "Bugs",
    "Waiting on others",
    "Private notes",
    "Needs a real system",
)
ITEM = re.compile(r"(?:[-*+]|\d+[.)])\s+")
ITEM_POINTER = re.compile(r"\(\[details\]\([^)]*\)\)")
# How many of an item's words its line gives.
ITEM_WORDS_SHOWN = 8
# In an environment's subsection, which moves as a whole past the same length: the pointer to its
# file, and the start of a bullet that stays in the handoff, so its words don't count.
ENVIRONMENT_POINTER = re.compile(r"\(\[details\]\(environment-[^)]*\)\)")
STAYS = re.compile(r"[-*+][ \t]+\**(?:Before work here|Leftover files):")


def handoff_items(text: str) -> list[tuple[str, int, list[str]]]:
    """Each item in a handoff: its section, the number of its first line, and its lines, without its
    bullet. An item ends at the next one, at a heading, or at a paragraph that isn't indented."""
    section = ""
    found: list[tuple[str, int, list[str]]] = []
    inside = False
    blank = True
    for number, line in enumerate(text.splitlines(), 1):
        start = ITEM.match(line)
        if line.startswith("#"):
            if line.startswith("## "):
                section = line[3:].strip()
            inside = False
        elif start:
            found.append((section, number, [line[start.end() :]]))
            inside = True
        elif inside and (not line.strip() or not blank or line[0].isspace()):
            found[-1][2].append(line)
        else:
            inside = False
        blank = not line.strip()
    return found


def handoff_environments(text: str) -> list[tuple[str, int, list[str]]]:
    """Each environment's subsection in a handoff: its name, the number of its heading's line, and
    its lines, without their bullets' marks, and without the bullets that STAYS names."""
    found: list[tuple[str, int, list[str]]] = []
    environments = inside = stays = False
    blank = True
    for number, line in enumerate(text.splitlines(), 1):
        if line.startswith("## "):
            environments = line.strip() == "## Environments"
            inside = False
        elif line.startswith("### "):
            inside, stays = environments, False
            if inside:
                found.append((line[4:].strip(), number, []))
        elif inside:
            bullet = ITEM.match(line)
            if bullet:
                stays = STAYS.match(line) is not None
            elif blank and line.strip() and not line[0].isspace():
                stays = False
            if not stays:
                found[-1][2].append(line[bullet.end() :] if bullet else line)
        blank = not line.strip()
    return found


def long_item_lines(place: HandoffPlace) -> list[str]:
    """The long-items topic's lines."""
    try:
        text = (Path(CONTENT_DIR) / place.handoff).read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return []
    lines: list[str] = []
    for section, first, parts in handoff_items(text):
        item = " ".join(parts)
        words = item.split()
        if (
            len(words) > MOST_ITEM_WORDS
            and not ITEM_POINTER.search(item)
            and section.startswith(MOVING_SECTIONS)
        ):
            opening = " ".join(words[:ITEM_WORDS_SHOWN])
            lines.append(f"long-item: {section}, line {first}, {len(words)} words: {opening}...")
    for name, first, parts in handoff_environments(text):
        subsection = " ".join(parts)
        count = len(subsection.split())
        if count > MOST_ITEM_WORDS and not ENVIRONMENT_POINTER.search(subsection):
            lines.append(f"long-item: Environments, line {first}, {count} words: {name}")
    return lines


def skill_folders(root: Path) -> list[Path]:
    """Each skill in a folder, as setup sees one: a folder with a SKILL.md, in name order."""
    try:
        return sorted(
            (f for f in root.iterdir() if f.is_dir() and (f / "SKILL.md").is_file()),
            key=lambda f: f.name.lower(),
        )
    except OSError:
        return []


def frontmatter_value(text: str, key: str) -> str:
    """A field of a SKILL.md's frontmatter, such as its description, on one line: a value on the
    line itself, quoted or not, with any indented lines that carry it on, or a YAML block (> or |)
    on the indented lines below. Empty text when there is none."""
    lines = text.replace("\r\n", "\n").split("\n")
    if lines[0].strip() != "---":
        return ""
    for start in range(1, len(lines)):
        if lines[start].strip() == "---":
            break
        match = re.match(rf"{re.escape(key)}:(.*)$", lines[start])
        if not match:
            continue
        value = match.group(1).strip()
        more: list[str] = []
        for line in lines[start + 1 :]:
            if not line.strip() or not line[0].isspace():
                break
            more.append(line.strip())
        parts = more if value[:1] in (">", "|") else [value, *more]
        value = " ".join(part for part in parts if part)
        # YAML writes ' as '' inside single quotes, and " and \ with a backslash inside double.
        if len(value) >= 2 and value[0] == value[-1] == "'":
            value = value[1:-1].replace("''", "'")
        elif len(value) >= 2 and value[0] == value[-1] == '"':
            value = re.sub(r'\\(["\\])', r"\1", value[1:-1])
        return value
    return ""


def skills_lines() -> list[str]:
    """The skills topic's lines: dev-home-toolkit's skills, then the user's own."""
    lines: list[str] = []
    ours = skill_folders(GENERATED_SKILLS)
    taken = {os.path.normcase(folder.name) for folder in ours}
    theirs = skill_folders(Path(CONTENT_DIR) / "skills")
    states = skill_states()
    for folder in [*ours, *theirs]:
        whose = "dev-home-toolkit" if folder in ours else "yours"
        entry = states.get(folder.name.lower()) if states is not None else None
        summary = ""
        if whose == "yours" and os.path.normcase(folder.name) in taken:
            # The entry by this name is the dev-home-toolkit skill's, not this one's.
            whose += ", not added: has the same name as a dev-home-toolkit skill"
        elif entry is not None:
            whose += f", {'; '.join([entry['state'], *missing_needs(entry)])}"
            recorded = entry.get("summary")
            summary = recorded if isinstance(recorded, str) else ""
        elif states is not None:
            whose += ", not added: setup hasn't seen it yet"
        try:
            text = (folder / "SKILL.md").read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            text = ""
        if summary:
            line = f'skill: {folder.name} ({whose}): summary "{summary}"'
        else:
            description = frontmatter_value(text, "description") or "no description"
            line = f"skill: {folder.name} ({whose}): {description}"
        compatibility = frontmatter_value(text, "compatibility")
        lines.append(f"{line} Compatibility: {compatibility}" if compatibility else line)
    return lines


def read_json(path: Path) -> object:
    """A JSON file's contents, or None when it's missing or can't be read as JSON."""
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None


def skill_states() -> dict[str, dict[str, Any]] | None:
    """Each skill's entry on this PC, by its name in lowercase, as setup last recorded it: its
    state, such as "added to your agents", and what it needs that setup only warns about (see
    missing_needs). None when setup has recorded none."""
    data = read_json(SKILL_STATES)
    if not isinstance(data, dict):
        return None
    return {
        name.lower(): entry
        for name, entry in data.items()
        if isinstance(entry, dict) and isinstance(entry.get("state"), str)
    }


def is_file(path: Path) -> bool:
    """Whether a file is there, counting one that can't be looked at, such as in a folder this
    user can't read, as not there."""
    try:
        return path.is_file()
    except OSError:
        return False


def on_path(name: str) -> bool:
    """Whether a program is in a folder this process's PATH names by its full path, as a shell
    finds it, and as setup's requirements.on_path looks (a test checks the two agree): on
    Windows, with any of the extensions in PATHEXT, such as .exe or .cmd. The current folder,
    which here is a project's, never counts."""
    folders = [
        folder
        for folder in os.environ.get("PATH", "").split(os.pathsep)
        if folder and Path(folder).is_absolute()
    ]
    if sys.platform != "win32":
        return shutil.which(name, path=os.pathsep.join(folders)) is not None
    extensions = [
        extension
        for extension in os.environ.get("PATHEXT", ".COM;.EXE;.BAT;.CMD").split(";")
        if extension
    ]
    if any(name.lower().endswith(extension.lower()) for extension in extensions):
        candidates = [name]
    else:
        candidates = [name + extension for extension in extensions]
    return any(is_file(Path(folder, candidate)) for folder in folders for candidate in candidates)


def version_text(version: Sequence[int]) -> str:
    return ".".join(str(part) for part in version)


def program_missing(name: str, used_for: str) -> str:
    """The warning for a program this process's PATH doesn't have, worded as setup's
    requirements.program_missing words it (a test checks)."""
    uses = f", and the skill uses it for {used_for}" if used_for else ""
    return f"{name} isn't on the PATH{uses}"


def python_too_old(needs: Sequence[int], uses: Sequence[int]) -> str:
    """The warning for a skill that needs a newer Python than this one, worded as setup's
    requirements.python_too_old words it (a test checks)."""
    return (
        f"the skill needs Python {version_text(needs)} or later, and this PC's is "
        f"{version_text(uses)}"
    )


def missing_needs(entry: dict[str, Any]) -> list[str]:
    """What a skill needs that setup only warns about and this session lacks, from the skill's
    entry setup recorded: each program, by name and with what the skill uses it for, that isn't
    on this process's PATH, and the lowest Python it runs on, when this one is older."""
    found: list[str] = []
    programs = entry.get("programs")
    for program in programs if isinstance(programs, list) else []:
        if not isinstance(program, dict) or not isinstance(program.get("name"), str):
            continue
        if not on_path(program["name"]):
            used_for = program.get("usedFor")
            uses = used_for if isinstance(used_for, str) else ""
            found.append(program_missing(program["name"], uses))
    needs = entry.get("python")
    if isinstance(needs, str) and re.fullmatch(r"\d+(\.\d+)*", needs):
        version = tuple(int(part) for part in needs.split("."))
        runs = tuple(sys.version_info[:3])
        if runs[: len(version)] < version:
            found.append(python_too_old(version, runs))
    return found


def preference_value(saved: object, entry: dict[str, Any]) -> bool | list[str] | str:
    """What a saved preference counts as, by its declaration: true or false as saved; for a
    multi-select, the options the saved list names, in the order declared, leaving out any other
    name; or for a single-select, the option saved. Anything else, such as nothing or a state like
    {"$state": "default"}, counts as its default, as setup's read_value has it."""
    default: bool | list[str] | str = entry["default"]
    if isinstance(default, list):
        if isinstance(saved, list):
            return [option for option in entry["options"] if option in saved]
        return default
    if isinstance(default, str):
        return saved if isinstance(saved, str) and saved in entry["options"] else default
    return saved if isinstance(saved, bool) else default


def preference_text(value: bool | list[str] | str) -> str:
    """A preference's value as its line says it: true, false, or the options picked, or none."""
    if isinstance(value, list):
        return ", ".join(value) or "none"
    if isinstance(value, str):
        return value
    return json.dumps(value)


def usable_preference(name: str, entry: object) -> bool:
    """Whether setup uses a declared preference, by the same rules as its preference_mistake (a
    test checks the two agree): a name with no dots, a label, help if any as text, and
    formerNames if any as a list of names; then a default of true or false, or, for a
    multi-select or a single-select, options, each with a name --configure takes and its help if
    any as text, and a default that lists only their names, or is one of them."""
    if not isinstance(entry, dict) or not name.strip() or "." in name:
        return False
    label = entry.get("label")
    former = entry.get("formerNames", [])
    default = entry.get("default")
    if not (
        isinstance(label, str)
        and label.strip() != ""
        and isinstance(entry.get("help", ""), str)
        and isinstance(former, list)
        and all(isinstance(old, str) and old.strip() for old in former)
    ):
        return False
    kind = entry.get("type", "yes-no")
    if kind == "yes-no":
        return isinstance(default, bool) and "options" not in entry
    options = entry.get("options")
    if kind == "multi-select":
        listed = default
    elif kind == "single-select" and isinstance(default, str):
        listed = [default]
    else:
        return False
    return (
        isinstance(options, dict)
        and bool(options)
        and isinstance(listed, list)
        and all(option in list(options) for option in listed)
        and all(
            re.fullmatch(OPTION_NAME, option) is not None
            and option.lower() not in ("none", "default")
            and isinstance(declared, dict)
            and isinstance(declared.get("help", ""), str)
            for option, declared in options.items()
        )
    )


def declared_preferences(skill: str) -> dict[str, dict[str, Any]]:
    """The preferences a skill declares, by name: from dev-home-toolkit's own copy of the skill, or
    else the user's own in dev-home, as setup reads them. A file that can't be read, or an entry
    setup would skip, declares nothing."""
    for folder in (GENERATED_SKILLS / skill, Path(CONTENT_DIR) / "skills" / skill):
        if not (folder / "SKILL.md").is_file():
            continue
        data = read_json(folder / SKILL_SETTINGS)
        declared = data.get("preferences") if isinstance(data, dict) else None
        if not isinstance(declared, dict):
            return {}
        return {name: entry for name, entry in declared.items() if usable_preference(name, entry)}
    return {}


def preferences_lines(skill: str | None) -> list[str]:
    """The preferences topic's lines: each preference the skill declares, with this PC's value."""
    if skill is None:
        raise FactsError("The preferences topic needs --skill, to know whose preferences to print.")
    data = read_json(Path(LOCAL_SETTINGS))
    skills = data.get("skills") if isinstance(data, dict) else None
    entry = None
    if isinstance(skills, dict):
        # Matched without case, as Windows matches the skill's folder.
        entry = next((v for k, v in skills.items() if k.lower() == skill.lower()), None)
    saved = entry.get("preferences") if isinstance(entry, dict) else None
    if not isinstance(saved, dict):
        saved = {}
    return [
        f"{name}: {preference_text(preference_value(saved.get(name), declared))}"
        for name, declared in declared_preferences(skill).items()
    ]


def collect(topics: Sequence[str], skill: str | None = None) -> list[str]:
    """Every line of the topics asked for, in the order asked, for the skill named, if any.
    Checks the topics first, then works every one out before returning any, so a skill never gets
    only part of what it asked for. Raises FactsError instead."""
    asked = list(dict.fromkeys(topic.lower() for topic in topics if topic))
    if not asked:
        raise FactsError(f"Name at least one topic: {', '.join(TOPICS)}.")
    unknown = [topic for topic in asked if topic not in TOPICS]
    if unknown:
        raise FactsError(
            f"No such topic: {', '.join(unknown)}. The topics are: {', '.join(TOPICS)}."
        )

    place: HandoffPlace | None = None

    def handoff_place() -> HandoffPlace:
        nonlocal place
        if place is None:
            place = find_handoff_place()
        return place

    topic_lines: dict[str, Callable[[], list[str]]] = {
        "handoff": lambda: handoff_lines(handoff_place()),
        "missing-handoff": lambda: missing_lines(handoff_place()),
        "environment": environment_lines,
        "newer-commits": lambda: newer_commit_lines(handoff_place()),
        "decisions": lambda: decision_lines(handoff_place()),
        "skills": skills_lines,
        "preferences": lambda: preferences_lines(skill),
        "local-work": lambda: [
            *local_work_lines(handoff_place()),
            *leftover_lines(handoff_place()),
        ],
        "long-items": lambda: long_item_lines(handoff_place()),
    }
    lines: list[str] = []
    for topic in asked:
        lines.extend(topic_lines[topic]())
    return lines


def main(argv: Sequence[str]) -> int:
    """Prints the facts asked for, or the reason there are none and exits 1."""
    try:
        request = parse_request(argv)
        changed = skill_changed(request)
        if changed is not None:
            print(changed, file=sys.stderr)
            return 1
        lines = collect(request.topics, request.skill)
    except FactsError as error:
        print(error, file=sys.stderr)
        return 1
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    # Agents read UTF-8, but Python writes the console's code page when its output is redirected.
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
