# 0094: Pre-approved commands

**Built:** yes, except: setup still writes the rules from
`templates/per-agent/codex/rules/dev-home-toolkit.rules` instead of deriving them.

**Decision:** an agent runs each of dev-home-toolkit's scripts without asking, by the script's
name, with any arguments, in Claude Code and in Codex, with no exceptions.

- Claude Code: each skill's `allowed-tools`, which applies while that skill runs.
- Codex: it reads only `name`, `description`, and `metadata.short-description` from a skill, so a
  skill can't carry its pre-approvals there. Its command rules can. Setup writes
  `rules/dev-home-toolkit.rules` in each Codex home answered yes, derived from the skills'
  `allowed-tools`: one `allow` rule for each script, as `{{PYTHON}} -I <script>`, and one for
  each other command the skills pre-approve, by the words before its wildcard: `gh label list`
  and `gh issue list`. It splits each command into words before filling in the PC placeholders,
  so a path with spaces stays one word, and fills `{{SKILL_DIR}}` with the folder of the skill's
  copy that Codex reads. The file's comment for end users is fixed text in setup. An `allow` rule
  runs the command outside Codex's sandbox, as the end user, so git and `gh` can use their GitHub
  sign-in. No skill pre-approves `gh issue create`, so it gets no rule, and each agent treats it as
  the end user's own permission settings say. A test checks the mapping.
- A Codex rule applies in every Codex session, not only while a skill runs: Codex has no way to
  tie one to a skill.
- The yes to Codex approves the file, as it approves the change in each home's `config.toml`
  ([0053: What a folder's yes approves](0053-what-a-folders-yes-approves.md)), and the
  explanation before the question says so: "It also writes rules/dev-home-toolkit.rules in each
  Codex home, so Codex runs dev-home-toolkit's own commands, such as its syncs, outside its
  sandbox, where your GitHub sign-in works." A no removes it
  ([0054: Removing what setup set up](0054-removing-what-setup-set-up.md)).
- Every run of setup, quiet ones included, writes the file when it's missing or differs, and says
  so, adding "Restart Codex to load the change.", since Codex reads rules only when it starts. An
  update that changes the skills' pre-approvals reaches Codex that way, with no question, just as
  it reaches Claude Code.
- A hand edit goes to the Recycle Bin, then setup writes its own file again. While the bin can't
  take it, the file stays as edited, named in a `PROBLEM` line on every run. In a home answered
  no, setup removes the file once the bin has any hand edit to it. A file of that name with other
  text, which setup has no copy of, isn't setup's, and stays.
- The skills give Codex the same steps as Claude Code, so it syncs, commits, and pushes too. For
  `gh issue create`, the handoff skill tells a Codex agent to request escalation, so Codex hands
  it to whoever reviews requests in the end user's chosen mode, them or Codex's own reviewer,
  rather than failing inside the sandbox first.
- [Commands that run without asking](../../reference/approvals.md) explains all this to end
  users, with how the two agents differ.

Decided by the developer on 2026-11-18. `gh issue create`'s exception confirmed by the developer
on 2026-11-19. Changed by the developer on 2026-12-02 (setup derives the rules). Changed by the
developer on 2026-12-17 (`gh issue create` follows each end user's permission mode).

**Why:**

- On Windows, Codex's default sandbox runs commands as a separate account, `CodexSandboxOffline`
  or `CodexSandboxOnline`, which can't use the end user's Git Credential Manager or `gh` sign-in.
  So the skills skipped every sync, commit, push, and `gh` step in Codex, and a PC with only Codex
  never synced. Measured on 2026-11-18: an `allow` rule ran `sync.py` outside the sandbox, and its
  fetch of a private repo worked, in the Codex CLI 0.170.0, through `codex exec` with the VS Code
  extension's bundled 0.169.0-alpha.11.1, and in a chat in the desktop app 26.1111.9265.0, while
  `whoami` in the same sessions ran in the sandbox. `codex execpolicy check` matched the filled-in
  template's rules to the skills' commands, and matched nothing for `gh issue create`.
- From Codex's docs and source: its
  [rules page](https://learn.chatgpt.com/docs/agent-configuration/rules.md) says `allow` means
  "Run the command outside the sandbox without prompting", and that Codex reads `rules/` beside
  each config layer when it starts. Its source at `rust-v0.170.0` (`core/src/exec_policy.rs`)
  splits a `powershell -Command` script into its commands before matching them, and its skill
  parser (`skills/src/parser.rs`) reads only the three fields above.
- By name, with any arguments: a change to a script's options then needs no change to any agent's
  pre-approvals. Codex's rules couldn't hold the skills' stamps anyway: each skill update changes
  them, while Codex reads rules only when it starts. The scripts refuse options they don't have
  ([0017: Command-line options](0017-command-line-options.md)), so a rule reaches only what a
  script already does.
- `gh issue create` gets no pre-approval because it's the only command the skills run that
  publishes: an issue is public at once, notifies the repo's watchers, can't really be taken
  back, and may be drafted from a private handoff. The handoff skill's yes to the exact draft is
  enforced only by the agent. Without a pre-approval, the command goes through whatever check
  the end user chose for their agent: a prompt, or in Claude Code's auto mode and Codex's
  "Approve for me", the agent product's own reviewer, which judges it apart from the agent.
  dev-home-toolkit doesn't override that choice either way (the developer, 2026-12-17):
  pre-approving the command would skip the end user's prompt in a mode that asks, and forcing a
  prompt would override a mode they chose to let a reviewer decide. The docs say what each mode
  does, and how to be asked every time: an `ask` rule for the command in Claude Code, which auto
  mode always honors, or "Ask for approval" in Codex
  ([research](../research/agent-permission-modes.md)).
- One file in each Codex home, rewritten by setup like the rules file there: updates reach it the
  way they reach Claude Code's pre-approvals.
- Derived, not written by hand: a hand-written file was a second copy of the skills'
  `allowed-tools` in Codex's syntax. Its seven rules were exactly their union, a test kept the
  two in step, and its `issue_status.py` rule named the path of the handoff skill's generated
  copy, which is setup's to choose. The rules come out the same, so the reasons and costs here
  still hold, and an agent added later gets a function from the same list.

**Costs:**

- Codex calls its rules experimental.
- Codex needs a restart after setup writes or changes the file. Codex's
  [skills page](https://learn.chatgpt.com/docs/build-skills.md) says it notices changed skills
  while it runs, so after an update that adds a script, a session can see the new skill before its
  rule, and asks to run that command outside the sandbox until Codex restarts.
- Pre-approvals arrive with updates, with no question, so they're only as trustworthy as the
  update that brings them.
- Deriving the rules is setup code on every end user's PC: a bug in the mapping could write a
  rule too broad, though the tests run the same code. No file in the repo shows the rules as
  written.
- Codex lists every `allow` rule in the model's instructions in each session whose
  `approval_policy` lets it ask the end user (`on-request`, its default, or `granular`), in every
  project, so the file's seven rules add about 200 to 250 tokens to each such session. The list
  is 756 characters when dev-home-toolkit's folder path is 31 characters long, and each character
  more or less in that path changes it by 10, since each of the five Python rules names the
  folder twice. Worked out from Codex's source at `rust-v0.170.0`
  (`prompts/src/permissions_instructions.rs` and `protocol/src/models.rs`, read 2026-11-19), which
  caps the list at 100 rules and 5,000 characters, shortest first. The developer accepted the cost
  on 2026-11-19: without a rule, a command runs in the sandbox first and fails, then the agent
  asks the end user to run it outside, and that extra turn reads the whole conversation again.
- Codex matches a rule only when it can take the command apart into plain words, and otherwise
  runs the command in the sandbox. On Windows, its PowerShell splitter refuses an unquoted word
  that holds `@`, or that starts with a digit but isn't a whole number; on macOS and Linux, its
  bash and zsh splitter refuses `$` and backticks, even in double quotes; and both refuse `$` in
  double quotes (`shell-command/src/command_safety/powershell_tree_sitter.rs` and
  `shell-command/src/bash.rs` at `rust-v0.170.0`, read 2026-11-19). So each skill's stamp starts
  with `s`
  ([0013: Telling a session its skill changed](0013-telling-a-session-its-skill-changed.md)),
  setup's folder check refuses `@`, a test checks every command the skills give against the
  stricter of the two ([skills.md](../skills.md)), and a commit message can't hold `$` or a
  backtick. Measured on 2026-11-19 in the Codex CLI 0.170.0 on Windows, through `codex exec`:
  `prepare.py`, `setup.py --quiet`, `setup.py --configure` with a single-quoted value, two
  `sync.py --message` commits that pushed, `issue_status.py`, `gh label list`, and
  `gh issue list` ran outside the sandbox, and `gh issue create` inside it. `facts.py` ran inside
  it with a stamp that started with a digit, or with `"a $b"`, and outside with that stamp in
  single quotes, or with a backtick in double quotes.

**Options set aside:**

- Pre-approving `gh issue create` too, since the handoff skill already waits for a yes to the
  exact draft: only the agent would then stand between a private handoff and a public issue.
- The skills telling Codex to ask before running each command outside the sandbox: an approval
  on nearly every skill command; Codex's "Always allow" then saves a rule of its own choosing in
  `default.rules`; and approving a `prompt` rule still runs the command in the sandbox, as Codex's
  source shows.
- Changing Codex's sandbox mode: `unelevated` still has no network, full access drops the sandbox
  for every command, and each changes far more than dev-home-toolkit needs.
- Keeping Codex to editing files, with Claude Code committing: a PC with only Codex never syncs,
  and `/handoff issue` doesn't work in Codex.
- A question of its own for the file: a no would leave Codex unable to sync or commit, and the
  skills would have to keep their steps for Codex for that case.
- Pre-approving each command word for word, as the skills did: each change to a script's options
  meant changing each skill's Bash and PowerShell lines, and Codex's rules can't hold the stamps.
- Leaving out of the pre-approvals what can't be undone, such as the planned uninstall, by
  requiring a console for it or putting it in a script of its own: the developer chose no
  exceptions, so such an option gets its yes through the skill's steps in chat, as a settings
  change does.
- The rules written by hand, in `templates/per-agent/codex/rules/` as at first, or in
  `templates/pre-approved-commands/codex/` (chosen briefly on 2026-12-02): two lists of the same
  commands, a hard-coded path to a generated copy, and a hand-kept list for each agent added
  later.
- Deriving the rules in a development task, into a committed file: the task would have to know
  where setup puts each skill's copy, so that layout would live in two places, and it couldn't
  cover end users' own skills if they get pre-approvals.
- Setup offering an `ask` rule for `gh issue create` as a recommended setting, so Claude Code
  prompts even in auto mode: it has dev-home-toolkit try to change how the end user's chosen mode
  treats the command, writes a permission into their settings for the first time, applies in
  every Claude Code session, covers neither Codex's "Approve for me" nor agents added later, and
  is ignored where an organization allows only managed rules.
- A `PreToolUse` hook in the handoff skill's frontmatter that answers "ask": the same override
  of the end user's mode.
- The end user running `gh issue create` themselves, from a command the skill shows: a
  terminal and pasted text for every issue, and the skill no longer files.
- The skill telling the end user, at the draft's question, that their yes may be the last
  check: they already expect their yes to file it, and an agent that misreads them, or has
  been steered, wouldn't relay it reliably.

**Look again if:** Codex lets a skill carry pre-approvals, or ties rules to skills; or its rules
change in a way that stops an `allow` rule from running a command outside the sandbox; or an
agent's default mode comes to prompt for commands that publish, or end users ask for
dev-home-toolkit to require a prompt.
