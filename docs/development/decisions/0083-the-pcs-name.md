# 0083: The PC's name

**Built:** yes, except: the saved name and what rests on it: points 1 and 3 to 9, and in point 2,
capitals in folder names, the limits on a name, and comparing names. Until then, the name is the
system's host name, read each time, up to the first dot, in capitals (`internal/shared/computer.py`,
which `facts.py` copies, with a test that both give the same name), and folders use it in
lowercase, with a hyphen for anything but a letter or digit, cut to 32 characters.

**Decision:** dev-home-toolkit names each place it's set up by a name saved there, in capitals,
and uses that one name everywhere it names the place. A place is a PC, WSL, a virtual machine, a
container, or a cloud session. Decided by the developer on 2026-10-23, changed on 2026-11-04 and
2026-12-30 (`sharedHandoff` in point 8).

1. **Saved per place,** as a setting `pc.name` in `local-settings.json` (declared in
   `setting-definitions.json`, asked like `devHome.folder`), proposed from the system's name on
   setup's first run by hand, as Tailscale does.
2. **One form, capitals everywhere, folders included:** `environment: OFFICE-PC`,
   `### OFFICE-PC`, `(OFFICE-PC)` in commit subjects, `rules/pcs/OFFICE-PC/`, and
   `handoffs/pcs/OFFICE-PC/<folder>-<hash>/`. Letters A to Z, digits, and hyphens; up to 32
   characters ([0088: Path lengths](0088-path-lengths.md)'s budget); starting and ending with a
   letter or digit; never a name Windows reserves (`CON`, `PRN`, `AUX`, `NUL`, `COM1` to `COM9`,
   `LPT1` to `LPT9`), since a Linux PC named `aux` would break every Windows checkout of its
   folder. Names are compared ignoring case.
   - The `environment` fact, which heads a place's part of a handoff's Environments, shows it as
     it is.
   - Every commit dev-home-toolkit makes in a dev-home ends its first line with it in
     parentheses, such as `handoff: you/tool (<PC>)`: the commits agents make through
     `sync.py --message`, setup's own commits, and the commit a merge makes, whose subject is
     `sync: merge GitHub's commits (<PC>)`. A first line that already ends with it stays as it
     is.
3. **Proposals:** Windows, the host name; macOS, the ComputerName (`scutil --get ComputerName`);
   Linux, `/etc/hostname`, otherwise the host name; WSL, the host name plus `WSL_DISTRO_NAME`,
   such as `OFFICE-PC-UBUNTU` (WSL's host name equals Windows' by default, and `<name>-WSL` would
   clash between two distributions). Converted: accents and apostrophes dropped (`É` becomes
   `E`), anything else a hyphen, runs of hyphens one, hyphens at the ends trimmed, capitals, cut
   to 32, host names up to the first dot. No proposal, so setup asks you to type one, for an
   empty result, `LOCALHOST`, or a reserved name.
4. **Scope:** PCs, WSL, virtual machines, containers from any program, Codespaces, Claude Code cloud
   sessions, and Codex cloud tasks. The name is designed for all of them now; setup in containers
   and cloud sessions comes after Linux support.
5. **A place that starts fresh:** its startup script sets `pc.name`. With no name given and
   nobody to answer, setup uses `CODESPACES` when the variable `CODESPACES` is `true`, and
   `CLAUDE-CLOUD` when `CLAUDE_CODE_REMOTE` is `true`; Codex cloud documents no variable, so its
   scripts always name it; anything else stops, as in 6. At a console, when `/.dockerenv` or
   `/run/.containerenv` exists, setup proposes no name from the random host name and asks for
   one, with examples such as `DEVCONTAINER` and `CODESPACES`. These checks run only while no name
   is saved.
6. **No saved name** (places set up before this, a hand edit, a container whose script gave none):
   stop, as for a missing dev-home folder. A quiet setup changes nothing, a commit doesn't happen,
   and the handoff skill's facts stop, each with one line such as "PROBLEM: This PC has no name
   yet. Run setup.py in a terminal to choose one (it proposes OFFICE-PC), or have /dev-home set
   pc.name.", printed only in that state.
7. **A name already in dev-home** (a `rules/pcs/` or `handoffs/pcs/` folder, ignoring case): at a
   console, setup shows what's there and when that name last committed, and asks, such as "Your
   dev-home already has a PC named OFFICE-PC: rules in `rules/pcs/OFFICE-PC/`, 2 handoffs in
   `handoffs/pcs/OFFICE-PC/`, last commit `YYYY-MM-DD`. Is this that PC, for example after a
   reinstall, or one replacing it?". Yes reuses the folders and renames them to the name's case in
   a commit; no proposes another, such as `OFFICE-PC-2`, and checks again. A name from a startup
   script or `--configure` is taken as meant.
8. **Renaming** (setup's menu, or `/dev-home`): setup lists what carries the old name (its two
   folders, and each `### OLD` heading under `## Environments` in any handoff) and asks "Move
   these to NEW?". Yes moves them in one commit; no changes only the name, leaving the old ones as
   a retired PC's. It touches no file with uncommitted changes, naming them instead; a NEW already
   in dev-home gets 7's question first, and a file at the same path under both stops it; only
   headings written exactly `### OLD` change, and others are listed. It also updates each
   `sharedHandoff` that points into the old folder
   ([0119: Which project a handoff belongs to](0119-which-project-a-handoff-belongs-to.md)).
9. **The system's name changes:** a notice only when the saved name is setup's proposal unchanged,
   only for names set on purpose (Windows' name, macOS's ComputerName, Linux's `/etc/hostname`,
   WSL's), once per new name with a no remembered, as one `NEW` line at the next skill command:
   "This PC's system name is now DESK-01, but dev-home still calls it OFFICE-PC. Rename it here
   too?". With the end user's OK, the agent renames through `/dev-home`. Setup saves the system's
   name and any declined one. On Windows it reads `COMPUTERNAME` and looks the name up only when
   that changes; Linux reads `/etc/hostname`.

**Why:**

- New since this decision's first version, which read the host name each time: a Mac's host name
  changes with the network (chezmoi's docs say to use the ComputerName), macOS adds a number to
  the LocalHostName on a network clash, Linux machines can share default names and fall back to
  `localhost`, and containers get random names. The developer wants macOS, Linux, WSL,
  containers, and cloud sessions designed for now, "even if we can't yet fully test", which
  settles the first version's "Look again if".
- One form: agents and docs only copy, never convert; the shown name works in a path on Linux and
  in case-sensitive searches; and capitals read as a name in prose (`LAPTOP`, not "the laptop"),
  and are how Windows writes computer names.
- Compared ignoring case: git 2.54.0.windows.1 (tested 2026-11-03) clones a repo holding
  `rules/pcs/OFFICE/` and `rules/pcs/office/` with a "paths have collided" warning and checks out
  only one.
- The scope: the project already says dev-home is used in those places
  ([0022: Active copies](0022-active-copies.md), setup's copies question, the glossary, and the
  handoff skill's rule 6).
- A place that starts fresh: `CODESPACES` and `CLAUDE_CODE_REMOTE` are both documented, and Docker
  and Podman put `/.dockerenv` or `/run/.containerenv` in every container, the files systemd
  checks too.
- A name already in dev-home: finding the last commit searches dev-home's history (about 0.1 s for
  a repo of 180 commits), only in this question. The rename fixes any folder whose case differs,
  not only older setups', so it isn't a conversion step for older versions
  ([0080: Compatibility before 1.0.0](0080-compatibility-before-1-0-0.md)).
- Renaming: the yes-or-no covers the first version's worry that a saved name "keeps a renamed
  PC's rules and notes".
- The notice when the system's name changes is dev-home-toolkit's own design. Reading
  `COMPUTERNAME` takes about 0.004 ms and matches the host name's first 15 characters, so quiet
  runs drop the `socket` import (8.8 ms); macOS's cost is unmeasured.
- The host name, in proposals: it's the name a person gave the PC, in full. Windows' NetBIOS
  computer name (`GetComputerNameW`, `%COMPUTERNAME%`) is a legacy copy, cut to 15 characters
  when the host name is longer (Microsoft's "Computer Names" page). Up to the first dot, since a
  host name on macOS and Linux can carry a domain, such as `.local`. `socket.gethostname()` over
  `platform.node()`, which gives the same name: on Windows, `platform.node()` first asks WMI for
  the Windows version and the processor (about 40 ms against 4, measured on 2026-10-23 with
  Python 3.14.7), and it returns an empty string when the name can't be found, where
  `socket.gethostname()` fails with an error.
- In commit subjects: with dev-home in use on several PCs, which PC made a commit is the first
  question when something looks wrong, such as a merge whose page on GitHub lists a day of other
  PCs' changes because the PC that made it had fallen behind. At the end, `<area>: <what>` still
  leads, so a list of commits still scans by area. The merge's subject was "merge another PC's
  commits", and a name after it would read as naming the other PC, so the name always means the
  PC that made the commit. `sync.py` and setup add it, so the skills' text doesn't change.

**Costs:** a setting to manage, and a question at setup's first run by hand; a place set up
before this stops until it's named; a system name changed only past its 15th character brings no
notice on Windows; a few tokens more in each `COMMITTED` line agents read; and capitals read loud
for a long name, and are unusual on macOS and Linux.

**Options set aside:**

- Reading the system's name each time, as the first version did: a Mac becomes a new PC when
  macOS renames it, Linux machines with one default name merge, and macOS would start `scutil` on
  every skill command.
- A machine ID plus a name: unreadable folders, and VM images and containers copy IDs.
- Capitals with lowercase folders (first proposed, to leave existing folders alone; the developer
  rejected weighing that before 1.0.0): two forms, a Linux path trap, and missed searches.
- Lowercase everywhere: names blend into prose. As typed. Any characters with a converted folder:
  two names can become one folder.
- For the scope: PCs and WSL only (it takes back those four places); no cloud agent sessions; and
  building everything now with Linux support (it holds up the work planned before it).
- For a place that starts fresh: the script alone (a script without the line stops setup, and a
  hand-run container proposes a random name); automatic names alone; the container check alone;
  and falling back to the system's name (a new PC folder per container).
- For no saved name: the proposal unsaved, with a reminder (anything made meanwhile sits under a
  name not chosen, the reminder costs tokens on every command, and it's a fallback for older
  setups, which AGENTS.md rules out before 1.0.0); and carrying on without a name (rules files
  rebuilt without this PC's rules).
- For a name already in dev-home: reusing without asking (two Macs both named "Sam's MacBook Pro"
  would merge); and refusing a name in use (a reinstall loses its rules).
- For renaming: folders without headings (agents would treat `### OLD` as another environment);
  and the name alone (this PC's rules stop loading).
- For a change of the system's name: no notice (a new PC accepted as `DESKTOP-<random>` and renamed
  a week later would keep that name in dev-home); and the menu only.
- The NetBIOS computer name, as the name itself: cut to 15 characters, and a different kind of
  name from the one macOS and Linux give; and `%COMPUTERNAME%` read as the name, from a variable
  any program can change for what it starts.
- In commit subjects: the name after a word, such as `, from <PC>` (longer, and it reads as part
  of the description); in the area, such as `handoff(<PC>): you/tool` (it breaks the
  `<area>: <what>` form dev-home's AGENTS.md describes, and looks like a Conventional Commits
  scope); a trailer in the commit's body (GitHub's list of commits and `git log --oneline` don't
  show it); and a name per PC as the commit's author (GitHub shows the linked account's login
  instead of git's name, and it would override the name the end user set).
