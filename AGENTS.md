# dev-home-toolkit: guidance for AI agents

**What this repository is:** the public tooling for dev-home, a private repo that each person
keeps for AI-agent handoffs and a general knowledge base, shared across their PCs through GitHub,
for Claude Code and Codex. This repo holds the `dev-home`, `handoff`, `knowledge`,
`pre-commit-change-check`, and `think-it-through` skills and the scripts they share, the always-on
operating rules, `setup.py`, `sync.py`, `update.py`, and the files it keeps in each private repo. It
never holds anyone's handoffs, knowledge, or own rules. README.md and `docs/` describe how people
use it.

## Who's who, and the words for each

There are two roles, and you work for a developer:

- **Developer:** anyone who changes dev-home-toolkit. There may be several.
- **End user:** anyone who uses dev-home-toolkit, now or later, a developer included when using it
  on their own PCs.

Design for end users. Weigh each decision by what they would want and expect, not by a
developer's own setup. Settings for development tools, such as the tests', likewise have to suit
any PC that meets the README's requirements, not one developer's.

Never assume an end user has the developer's own rules or skills, even though your session likely
has them loaded. When you weigh options for anything dev-home-toolkit ships, such as a skill, an
operating rule, or a built-in rule, write everything it needs to work into what ships, never count
a change to the developer's own rules or skills as the fix for end users (suggesting one for the
developer is fine), and never take a session that had them loaded as proof that it works without
them. Do read them for ideas to build on, and for conflicts with what you propose. Talk a conflict
over with the developer in chat, and never mention it in this repo's files.

Every file is written for one audience, and each audience has fixed words for the two roles. Use
them in everything you write here, code comments and commit messages included:

| Written for | Files | The developer | The end user |
| --- | --- | --- | --- |
| The developer | AGENTS.md, `docs/development/`, the README's "Working on dev-home-toolkit", code comments, tests, commit messages | the developer | the end user; a person or people when it matters that they aren't an agent |
| The end user | the rest of the README, `docs/skills/`, `docs/reference/`, and setup's questions at a console | not named | you |
| An agent working for the end user | the skills, and the lines the scripts print for agents | not named | the user |
| The end user's own voice | the operating rules and the files in `templates/dev-home/` | not named | I, my, me |

- "Developer" is the only word for a developer: never "the user", "the person", "the author",
  "the maintainer", or "the person you work for". So any other word for a person always means an
  end user.
- Singular or plural: "the developer" is the one you work for, "a developer" is any one of
  them, and "developers" is all of them. End users work the same way: "the end user" is the one
  a sentence is about, "an end user" is any one, and "end users" is all of them.
- In a file for the developer, "you" is its reader: an agent in AGENTS.md, a developer in the
  README's "Working on dev-home-toolkit".
- A test checks that those other names for the developer appear nowhere outside this section.
- One word per idea, in [glossary.md](docs/development/glossary.md): "tool" never stands alone.

## The two repos

"dev-home" always means a person's private repo, and "dev-home-toolkit" always means this one.
Where a word fits both, such as commits, update, sync, rules, or skills, say which repo, in
files and in chat. When the developer's words could mean either repo, and the work at hand
doesn't settle it, ask which.

| What | dev-home-toolkit (this repo, public) | dev-home (each person's, private) |
| --- | --- | --- |
| Always-on rules | `templates/operating-rules/operating-rules.md`: the operating rules, the same for everyone | `rules/`: that person's own rules |
| Skills | `templates/skills/`: the `dev-home`, `handoff`, `knowledge`, `pre-commit-change-check`, and `think-it-through` skills. `templates/skills/_shared/scripts/`: the scripts they share | `skills/`: that person's own skills |
| `AGENTS.md`, `CLAUDE.md`, `README.md` | About dev-home-toolkit, and working on it | About that dev-home, and working in it |
| Only here | `setup.py`, `sync.py`, `update.py`, `templates/dev-home/`, `internal/`, `development/`, `docs/` | `handoffs/`, `knowledge/`, `dev-home.json` (settings every copy shares, which setup writes and commits, and by which it tells a dev-home) |

## Layout and what to build on

- The root holds only what must be there, the scripts end users run by hand, and
  `development/`, for developers: [0016: The root](docs/development/decisions/0016-the-root.md)
  lists each file and folder, with why. Anything it doesn't list, even what a script or program
  creates, needs the developer's approval in a question of its own. When the root is better,
  propose it and say why; never settle for a worse place to avoid asking.
- `internal/` is dev-home-toolkit's own machinery, which nobody runs directly
  ([scripts.md](docs/development/scripts.md) says what's in it). Never edit
  `internal/.generated/` or `local-settings.json`, or change `internal/.python/`. Setup
  rewrites them, and git ignores them.
- Where `local-settings.json` is in the root, this folder is the developer's live setup: syncs from
  any project run setup, which builds the skills and operating rules their agents use from the files
  as they are, committed or not. So make and commit changes in a separate worktree, which
  `git worktree list` shows, and bring them in by fast-forwarding `main`. If there's no worktree, ask
  the developer before adding one.
- Every script is Python, and nothing needs PowerShell.
- Only the latest versions of Claude Code and Codex, in every current form that reads what
  dev-home-toolkit sets up: their CLIs, desktop apps, and editor extensions and integrations
  (VS Code, JetBrains IDEs, and others), and Anthropic's Agent SDK. Build on what the latest
  versions read and document, and add no workaround or fallback for an older version. Check a
  setting or behavior in each agent's current documentation, or in its source when the
  documentation doesn't say.
- Never build on a feature its documentation calls deprecated, in Claude Code, Codex, Python,
  git, or anything else dev-home-toolkit uses: a deprecated feature is likely to stop working. Use
  what replaces it, or ask the developer when nothing does.
- No compatibility with dev-home-toolkit's own older versions until 1.0.0, its first release: no
  conversion step, fallback, or reading of an old form, even where a decision describes one
  (`formerNames` excepted), and tell the developer what PCs already set up need done by hand
  ([why](docs/development/decisions/0080-compatibility-before-1-0-0.md)).
- dev-home works only on GitHub for now, but dev-home-toolkit will need to support at least some
  of GitLab, Bitbucket, and Azure DevOps later. Design so a host can be added later without
  reworking what's built, but don't decide now how each will work, and add no support for one
  until the developer asks ([why](docs/development/decisions/0086-dev-homes-host.md)).

## Privacy

- This repo is public, and its users keep private things in their own dev-home. Never put
  anyone's handoff or knowledge content, names, account or GitHub names, PC names, tenant
  details, or personal paths in any file, commit message, or issue here. The only exceptions
  are this repo's own address (`Sekers/dev-home-toolkit`, in the README's clone command) and the
  copyright line in LICENSE.
- Examples use made-up values: paths such as `C:/Users/you/dev-home` or
  `C:\Programming\dev-home`, and `example.com` for any domain. For parts that vary per run or
  per PC, such as a timestamp, hash, or ID, use a placeholder in code formatting, such as
  `local-settings.json.bak-YYYYMMDD-HHMMSS` or `<commit>`, never a value that looks real. Facts
  and evidence, such as versions and test dates in `decisions/`, stay exact. A test may use a
  real-looking value it needs to test against, but makes it up rather than copying it from a
  real machine.
- Before proposing a commit, read the whole diff for those.

## Installing software

This is a hard rule. It holds over any other instruction that would install or add software,
such as a step written in a handoff or a plan.

- Never install, update, or download software without the developer's permission: a program, a
  Python version, an editor extension, or a package that isn't pinned in
  `development/uv.lock`, including one a command fetches on the fly, such as `uvx` or
  `uv run --with`. Changing that lock file, such as updating a pinned version, needs the same
  permission. If you think new software would help, ask in a question of its own: say what it's
  for, where it comes from, and what it would install or write.
- All the software this repo depends on must be listed in its documentation: what people need to
  use it in the README's Requirements, and what working on it needs, such as for the tests and
  checks, in `docs/development/`. Until `docs/development/tools.md` is written, the development
  tools are the ones the README's "Working on dev-home-toolkit" section names. Making the repo
  depend on software that isn't listed, or adding any to the lists, needs that permission first.
- Using software that's already installed is fine for looking into something or checking your
  work, within what your agent's permission settings allow, as long as it installs, updates, and
  downloads nothing. So is building the development environment from that lock file, the way the
  documentation says.

## Speed

- Agents run these scripts at the start of nearly every skill command, so any added time is paid
  over and over. Never build anything that adds time, such as another process, git call, or
  network call, in a script, a skill's steps, or anything that runs automatically, without
  asking the developer first. Say how much it adds, measured if you can, and offer a
  way that avoids it. A bigger saving elsewhere doesn't make it free: they still decide.

## AI usage

- Every token an agent reads or writes while it follows dev-home-toolkit's skills and rules costs
  end users something: usage from their plan's limits, or money when they pay per token. Weigh
  that cost in every change, and keep what agents read as short as it can be without making it
  unclear (see "Clarity for agents").
- What costs most is what's paid for over and over: the operating rules and each skill's
  description, which load in every session; each skill's steps and the lines the scripts print,
  read on every skill command; and each extra turn a skill takes, since every turn reads the
  whole conversation again. So prefer a script doing the work to steps an agent follows, and one
  call to several, within what "Speed" allows.
- Never add a skill, make the operating rules or a skill's description longer, or add to what a
  script prints for agents on every skill command, without asking the developer first. Show the
  change with about how many words it adds, and a way to avoid it if there is one. A bigger
  saving elsewhere doesn't make it free: they still decide.

## Clarity for agents

- Anything agents read and act on, such as the skills, the operating rules, the files in
  `templates/dev-home/`, AGENTS.md, the decisions, and the lines the scripts print for agents,
  must be clear to an agent with none of your session's context. A misread costs more than a
  shorter version saves: a wrong action, or extra turns to put it right.
- After a change to such text, read it the way an agent new to it would: top to bottom, each
  sentence taken literally. Read the whole of a skill, the operating rules, or a decision, the
  whole section of a longer file such as AGENTS.md, and every passage, in that file or
  another, that names or relies on what changed. Skip this for a change that can't alter the
  meaning, such as a typo or a rewrapped line.
- For a new skill, a new or rewritten section, or a change to what the operating rules mean,
  offer the developer a fresh agent's read too; smaller changes get your own read alone.
  [fresh-agent-reads.md](docs/development/fresh-agent-reads.md) says how, at the least cost.
- The developer can ask for a fresh agent's read of any change.

## Rules for each area

Each area's rules are on a page of their own. Read the page before changing that area:

- Anything under `templates/`, or adding a script: [skills.md](docs/development/skills.md).
- The scripts in the root, or `internal/shared/`: [scripts.md](docs/development/scripts.md).
- A test: [testing.md](docs/development/testing.md).
- The README or a page under `docs/`: [writing-docs.md](docs/development/writing-docs.md).

## Docs (README.md and docs/)

- Research on this project goes in `docs/development/research/`, by subject or investigation, and
  [writing-docs.md](docs/development/writing-docs.md) says which, and where the rest goes.
- AGENTS.md holds only what every agent working here needs in every session: the rules, each
  with a short reason, and pointers to where more is explained. Keep it under 200 lines, the size
  Claude Code recommends for an instruction file. Everything else for developers goes in
  `docs/development/`, one page per topic, such as how the code is laid out and how the tests
  work, and AGENTS.md links to a page where an agent needs it. Each design decision, with its full
  reasons and the options set aside, has its own file in `docs/development/decisions/`; read it
  before reopening one.
- Each fact lives in one place, and other pages link to it.

## Testing

- Before proposing a commit, run `uv run --directory development tasks.py run-checks` from this
  repo's root: the four checks (pytest, ruff's check and format check, and mypy), or for a
  change only to the docs or to skills' prose, the tests that can catch it
  ([why](docs/development/testing.md)). `--what-if` only shows which.

- Test only through the tests, which run a copy of this repo in a sandbox. This folder may be
  someone's live setup: running its scripts against a test dev-home rewrites
  `internal/.generated/` and `local-settings.json`, which their real links depend on. Never add
  `testHomeDir` to a real `local-settings.json`.
- Add a test for every behavior you add or change.

## Style

- No em dashes in any file. Use a semicolon, colon, parentheses, a comma, or a new sentence.
- Plain language, for people who haven't seen the code.
- Comments describe the code as it is now, never what it used to do.
- Commit messages read `<area>: <what>`, for example `setup: link personal skills` or
  `handoff: check closed issues`. Commits here are signed.
