# 0112: Agent texts

**Built:** not yet.

**Decision:** wherever a skill's text differs between agents, its template holds an agent
placeholder, `{{agent:<name>}}`. `build-skills` fills it in at build time, writing one built copy
of the skill for each supported agent. On each PC, setup gives each skills folder a copy made
from the agents set up there that read it: one agent's built copy, or, where several read the
folder, one merged copy with each difference labeled by agent.

- An agent text is defined once, with a wording for each agent (`claude-code`, `codex`), plus
  `default`, for any agent it doesn't name. A wording can be a word, a sentence, the text of a whole
  step (never its number), or empty; a placeholder alone on its line that comes out empty takes the
  line with it. `default`'s wording, like a phrase's shared wording ([0012: Shared skill
  text](0012-shared-skill-text.md)), is called a **default wording**.
- A skill command is written as a command placeholder, `{{command:<command>}}`, such as
  `{{command:handoff next}}`: the text after the colon, up to `}}`, is the command. `build-skills`
  fills it from the table of agents' command form ([0100: Kind first](0100-kind-first.md)), and
  writes the code span itself: "`/handoff next`" in Claude Code's built copy, "`$handoff next`" in
  Codex's. A template writes a skill command no other way, apart from its description (below).
- `build-skills` fills a skill's placeholders in this order: passages, agent texts, phrases, then
  command placeholders, so an agent text's wording can hold a phrase, and a passage, an agent
  text, or a phrase can hold a command placeholder.
- A built copy per agent, `templates/skills/<name>/built/<agent>/`, the agent named as
  `supportedOn` names it: the skill's `SKILL.md` filled in for that agent, its own version of any
  other file of the skill that holds an agent placeholder, and any side file only that agent
  reads, at the path it expects, such as Codex's `agents/openai.yaml`. Files with no agent
  placeholder stay only in the skill's template folder.
- It covers all of dev-home-toolkit's skills, `think-it-through` ([0095:
  think-it-through](0095-think-it-through.md)) included: its one aside, "(`$think-it-through` in
  Codex)", goes, since its commands become command placeholders; its `agents/openai.yaml` is the
  kind of side file Codex's built copy holds; and its Claude Code-only fields,
  `disable-model-invocation` and `argument-hint`, sit beside the others in a merged copy.
- Setup makes each skills folder's copy on each PC, `internal/.generated/skills/<label>/<name>/`,
  from the agents set up there that read that folder, which it works out from the table of agents
  (`internal/shared/agents/`, [0100: Kind first](0100-kind-first.md)) and its own answers. Labels
  name the skills folder: `claude-code` for the `skills/` folder of every Claude Code folder,
  `dot-agents` for `~/.agents/skills`, and one for each agent added later whose own folder wins over
  a shared one, such as `opencode`. A Claude Code folder's `skills/<name>` links to the
  `claude-code` copy, and `~/.agents/skills/<name>` to the `dot-agents` copy.
  - One agent reads the folder on this PC: the copy is that agent's built copy, with the PC
    placeholders filled in, plus the skill's other files.
  - Several do: one merged copy. Text that's the same for all of them appears once. Each
    difference is labeled by agent, with each agent's name as the table of agents writes it, and
    the agents in the table's order. A placeholder inside a line is labeled inline: each different
    wording once, followed by its agents in parentheses, the wordings joined by "or", as
    "`/handoff next` (Claude Code) or `$handoff next` (Codex)", and agents with the same wording
    share a label, as "(Claude Code and Cursor)". A placeholder alone on its line gives each
    different wording a line of its own, starting `<agents> only:`, such as "Codex only:", and an
    agent whose wording is empty gets no line. A command placeholder is labeled the same way, and
    inside a line for some agents only, it takes only their forms. The frontmatter
    merges field by field: a field only some of them have is kept, since the others ignore it; a
    field with the same value for all appears once; two values for one field fail. Setup fills it
    in with the same function `build-skills` uses, which setup needs anyway for end users' own
    skills.
  - Setup records which agents read each folder on this PC in `internal/.generated/skills/`,
    where the scripts read it.
- A skill's description holds no agent text, in any copy: it names every supported agent's
  command form, such as "/handoff or $handoff", so it's the same for every agent.
- Every skill command that runs `prepare.py`, `facts.py`, `sync.py`, or `setup.py` carries
  `--skills-folder <label>`, which `build-skills` writes into each built copy as the label of the
  folder that agent reads, so the commands in a merged copy are the same for all its readers.
  `facts.py` checks the stamp in that folder's copy. The scripts look up the folder's readers on
  this PC: where one agent reads it, they name a skill command in its form, such as
  `/dev-home configure` for Claude Code and `$dev-home configure` for Codex; where several do, or
  with no `--skills-folder`, as when a person runs a script at a console, a line names the forms of
  the agents set up on this PC, or every supported agent's when none is set up yet, labeled as in
  a merged copy, through one helper.
- Agent texts are defined in an `agent-texts.toml` beside a skill's `SKILL.md`, and in
  `templates/skills/_shared/text/agent-texts.toml` for those every skill uses. `build-skills`
  looks a name up beside the template first, then in the shared file, as it does phrases, and
  setup leaves `agent-texts.toml` out of the copies it writes.
- Scope: dev-home-toolkit's skills, and the scripts' lines that name a skill command. The operating
  rules and dev-home's files have no agent differences once dev-home's `AGENTS.md` stops naming
  Codex, which this build changes; one that appears there is decided then.
- End users: once their own skills can be generated, they can use agent texts in the same format,
  defined beside each skill; setup fills those in itself, with the same function (the opt-in
  decides). They can't use dev-home-toolkit's agent texts.
- Tests build every skill for each agent, and the merged copy for every pair of supported agents
  that can share a skills folder, and fail on a placeholder with no agent text, an agent text
  nothing uses, a name in both files, an unknown agent, an agent with neither a wording nor a
  `default`, an agent text in a description, a frontmatter field that two agents able to share a
  folder give different values, and a command that runs one of those four scripts without
  `--skills-folder`. They also fail on a skill command written outside a command placeholder,
  other than in a description; a command placeholder or an agent placeholder inside a code span;
  an inline agent text without a wording for every agent; and a line agent text whose wording holds
  a blank line or starts with a list number, since a label covers one block, and references such as
  "step 7" must match in every copy.

Decided by the developer on 2026-10-23; changed on 2026-12-01, 2026-12-02, 2026-12-03, and
2026-12-17.

**Why:**

- Each agent reads the other's text otherwise: the skills word their differences in asides and
  sections, and fixed text an agent says word for word, such as "`/handoff next` changes it", is
  wrong in Codex, where a skill command starts with `$`. Mixed text also gives an agent places to
  take the wrong branch, and agents added later (decision 0073) add more.
- To be built now, not later, with no hand-written workaround text (the developer, 2026-12-01). The
  2026-11-30 hold weighed only tokens, about 1% of each skill; a command that doesn't work in Codex
  costs a turn.
- At build time (the developer, 2026-12-01): the set of agents is known in the repo, so their
  differences are filled in there, like the differences between skills; the committed copies show
  exactly what each agent reads, which is why built copies are committed; the shipped skills don't
  depend on setup's filling where one agent reads a folder; and a mistake fails a test on the
  developer's PC.
- A built copy per agent, not per skills folder (the developer, 2026-12-03): which agents share a
  folder depends on each PC, since setup asks about each agent (decision 0073), so a folder's copy
  is put together on the PC, where that's known. Each agent's review copy is the whole of what it
  reads, and stays the same when the folder it reads changes, which the agents' docs keep doing. A
  later move to plugins, packaged per agent (decision 0001), would start from them.
- A merged copy where several agents share a folder, measured on 2026-12-03 (Claude Code 2.1.327
  through `claude -p`, Codex CLI 0.170.0 through `codex exec`; three runs of each agent's own copy
  and of a merged copy in each agent; a plain read of the handoff skill with its 26 command forms
  labeled inline, the running-commands sentences and the audit's three agent lines labeled as
  their own lines, and two probes: an agent-only note to read and a sentence to say word for
  word): in all six merged runs each agent read only its own note, wrote only its own marker, and
  named commands only in its own form, and Codex said its own sentence each time. The merged copy
  cost Claude Code about 3% more per command ($0.258 to $0.267, warm cache) and Codex about 2%
  more input in two runs (about 127,800 to 130,500 tokens; a third used 178,600, unexplained),
  against a pointer's 60% and 9% (2026-12-02, below). The merged test copy was about 3.7% longer
  than each agent's own (7,230 words against 6,971), so each extra agent sharing a folder adds
  about that much; up to about three agents sharing one folder on a PC, merging stays cheaper than
  a pointer's extra turn.
- A pointer `SKILL.md` that sends each agent to a file of its own, measured on 2026-12-02 (12 runs
  of a plain read, made from the handoff skill's text, with a stand-in for the start-up command):
  it cost Claude Code about 60% more per command ($0.233 and $0.237 against $0.385 and $0.382 at
  API prices, warm cache, with one or two more turns), likely about 30% with a pointer giving the
  full path, since two of three runs also searched for the file; and Codex about 9% more input
  and 4.5 seconds. Each agent opened its own file before acting, every time.
- Who reads which folder, from each agent's docs: Codex finds personal skills only as the home
  folder joined with `.agents/skills`, with no setting or variable to move it (`host_roots.rs` at
  `rust-v0.170.0` and `main`, 2026-12-02; `CODEX_HOME` doesn't move it); Claude Code reads
  `~/.claude/skills`, or `skills/` in the folder `CLAUDE_CONFIG_DIR` names, and never `.agents`;
  Gemini CLI reads `~/.gemini/skills` and `~/.agents/skills`, the `.agents` copy winning; GitHub
  Copilot `~/.copilot/skills` and `~/.agents/skills`, which wins not documented; OpenCode
  `~/.config/opencode/skills`, which wins, `~/.agents/skills`, and `~/.claude/skills`; Cursor,
  whose docs cursor.com now redirects to docs.grok.com, as "Grok Build", `~/.cursor/skills` and
  `~/.agents/skills`, and `~/.claude/skills` for compatibility, which wins not documented (all
  read 2026-12-03). So a PC with Codex and any of Gemini CLI, Copilot, or Cursor set up shares
  `~/.agents/skills`. The Agent Skills specification defines no install folder, and
  dev-home-toolkit writes no project's `.agents/skills`, so `dot-agents` needs no "home" in it.
  Gemini CLI's docs now say "Gemini CLI was replaced by Antigravity CLI on June 18th, 2026" (read
  2026-12-17); which folders Antigravity CLI reads is unchecked.
- The frontmatter differs by agent (docs read 2026-12-03): Claude Code has about 20 fields of its
  own, such as `allowed-tools` (one entry per command) and `disable-model-invocation`; Codex reads
  only `name`, `description`, and `metadata.short-description` (decision 0094), ignoring any other
  field (its source, `codex-rs/skills/src/parser.rs`), with its own settings in
  `agents/openai.yaml`; claude.ai's upload rejects any field outside the Agent Skills standard;
  Copilot reads `license` and `allowed-tools` (tool names, such as `shell`); OpenCode and Cursor
  read `disable-model-invocation`, and Cursor `paths`. So most differences are fields only some
  agents read, which sit side by side, and a field two agents read differently can't share one file.
- The description names every command form: it's the one field every agent reads, to decide when
  to load the skill. Command forms are `/` (Claude Code, Copilot, Cursor), `$` (Codex), `@`
  (OpenCode), or none (Gemini CLI); an agent with none, or where a form is only text in a prompt,
  as in Copilot, recognizes the request by those words, and any agent then recognizes a command
  typed in another agent's form. Read again 2026-12-17: Codex's docs give `$` or the `/skills`
  picker in the CLI and the IDE extension, and no form for the desktop app; Copilot runs `/name`
  typed in a prompt, OpenCode `@name`, and Gemini CLI has no form.
- Wording true for every agent wherever the agent can apply it itself (the developer,
  2026-12-17): "Other sessions use dev-home", the running-commands sentences, the
  `gh issue create` sentence, and the lines on whether "this chat waits" for a subagent name no
  agent, so agents added later need nothing there. Agent texts stay for what only some agents
  do, such as Codex's escalation request or Claude Code's subagent types.
- A console line, or a line for a folder several agents read, names only the agents set up on
  this PC (the developer, 2026-12-17): each reader sees forms they can use, and a line grows only
  with agents in use, which is the reason above, naming a command "in the reader's own form".
- `allowed-tools` stays in every copy (the developer, 2026-12-17, keeping 2026-12-03): Codex ignores
  it, and what Copilot, which dev-home-toolkit doesn't set up, makes of it in Codex's copy is a
  question of its own. Setup's derivation of Codex's rules (decision 0100's restructure) is one
  function that turns it into a plain list of commands for each agent's module, so agents added
  later don't each parse Claude Code's syntax.
- `--skills-folder` names the copy a session loaded, with one value even when several agents read
  it, so a merged copy's commands stay shared text. The scripts need it to check the right stamp,
  and, with setup's record of the folder's readers, to name a skill command in the reader's own
  form, for the same reason agent texts exist (the developer, 2026-12-02 and 2026-12-03).
- `default` (the developer, 2026-12-03): the project's formats already use the key `default` for
  what applies unless something more specific is given, such as a preference's `default` in
  `dev-home-skill.json`, which end users write, and each setting's in `setting-definitions.json`,
  so phrases and agent texts take the same word.
- One file name at both levels, `agent-texts.toml`, beside the skill and in the shared place, as
  phrases do; TOML, since Python 3.11 and later reads it, and its multi-line strings suit a step.
- Named agent texts, not blocks of agent-only lines: a small difference used in several places is
  one agent text placed several times (the developer, 2026-10-23).
- Command placeholders, filled from the table of agents (the developer, 2026-12-17): the table
  already holds each agent's command form for the scripts' lines, so the forms live in one place; a
  new command, or an agent added later, costs nothing in the skills; the placeholder holds the
  whole command, so a merged copy labels it like any inline difference, and it can write any shape
  of command the table describes, such as a plugin's namespace on dev-home-toolkit's skills
  ([0001: Plugins](0001-plugins.md)); and end users' own skills could use it once the opt-in is
  built, filled by setup with the same function. It's a kind of its own because what follows its
  colon is a command, not a name. On 2026-12-17 the skills named a command 48 times, in 25
  different strings, every one wrong in Codex.
- The fill order: an agent text's wording can hold a phrase, as `commands-outside-sandbox` does,
  and a phrase could one day name a command, so command placeholders come last.
- Merged copies' labels (the developer, 2026-12-17): the labels the 2026-12-03 measurement used
  (above), with rules that keep each label clear: a placeholder's place decides its form; an inline
  label can't show an empty wording; a label covers exactly one block; the skills refer to steps by
  number 18 times (2026-12-17), so no agent text adds or removes a numbered step; and an "or" can't
  sit inside a code span. No PC gets a merged copy while Claude Code and Codex are the only agents:
  Claude Code reads only its own `skills/` folders (its skills page, 2026-12-17), so the first
  merged copy comes with an agent added later that shares a folder.

**Costs:**

- A built copy per supported agent for each skill, so a commit's diff shows each change in each.
- About 26 more words in the three skills' commands, read on each skill command: `handoff` 8,
  `knowledge` 6, `dev-home` 12.
- The generated paths change once: Codex turns back on every skill turned off in its `/skills`, so
  on each PC, turn them off again after the update.
- A merged copy costs each agent reading it the other agents' labeled differences, about 3.7% of
  the handoff skill per extra agent. Its code runs on end users' PCs, and no merged copy is
  committed, so the tests check them.
- A description grows about 2 words per distinct command form; `knowledge`'s gains
  "or $knowledge".
- A frontmatter field that two agents sharing a folder read differently, such as `allowed-tools`,
  has no automatic answer: the build fails, and the developer decides then.
- A fourth kind of placeholder, the command placeholder, beside passages, phrases, and agent texts,
  with its own glossary entry.
- An agent text for some agents only can't stay inside its sentence: it goes on a line of its own.

**Options set aside:**

- Filling in by setup (the 2026-10-23 design): no committed file would show what an agent reads,
  and the shipped skills would depend on setup's filling on every PC.
- One skill folder for every agent, with a file per agent inside and a pointer in `SKILL.md` (the
  developer's idea, 2026-12-02, measured above): every skill command, in every agent, pays the
  extra read.
- A built copy per skills folder (decided 2026-12-02, replaced 2026-12-03): every PC would get a
  shared folder's copy once two supported agents read it, even one where only one of them is set
  up, and covering each mix of agents would take a committed copy per combination.
- A pointer `SKILL.md`, with each agent's steps in a subfolder of its own, where several agents
  share a folder (2026-12-02, replaced 2026-12-03): an extra turn per command, against about 3%
  for a merged copy; and Cursor and OpenCode take any `SKILL.md` they find inside a skill's folder
  as a skill, so no subfolder could hold one.
- A `shared` wording for a copy several agents read (2026-10-23): kept in step by hand each time a
  reader is added, in every skill, and failing end users' skills until they write one; "shared"
  already means used by several skills, as in `_shared`; and no wording gives one field two
  values. Joining the readers' wordings with "or": it reads well only for short text, and
  descriptions would differ by copy.
- Labels by agent for the generated copies (`claude-code`, `codex`): renamed when a folder comes
  to be shared. Labels `agents` (reads as "all agents"; the glossary uses "agent" for the
  products) and `agents-skills`.
- Generated copies under each agent's own tree, `internal/.generated/<agent>/skills/<name>/`:
  agent first, against [0100: Kind first](0100-kind-first.md).
- Naming the option `--agent` (proposed again 2026-12-03: every command of a merged copy would
  become a labeled difference), `--copy` ("copy" is too generic, and means a clone of dev-home in
  the glossary), `--for` (unusual, and its values would still name agents), or `--target` (a link
  target in the `handoff` skill).
- Telling the agent from environment variables: Claude Code documents `CLAUDECODE=1` "in
  subprocesses Claude Code spawns", but also in its IDE extensions' integrated terminals, so a
  person at a console looks like Claude Code; Codex's list of "stable public environment
  variables" names none it sets for commands, though its source sets `CODEX_THREAD_ID` for every
  command (`codex-rs/core/src/exec_env.rs`, 2026-12-02); `AI_AGENT`, set in Claude Code's shells,
  is undocumented. AGENTS.md says to build on what the agents document.
- Checking the stamp against every copy: it can miss a change, and the scripts stay blind to their
  reader.
- Lines that name both forms, or the command without its prefix, or `--skills-folder` only in the
  start-up commands: hedged or indirect wording in some lines.
- Other names for the default wording: `usual` (no format uses it), `other` (fits only agent
  texts, and "the other wording" misreads), `fallback` (AGENTS.md's word for compatibility code),
  and a `"*"` key (needs quotes in TOML, and still needs a word in prose).
- For skill commands (2026-12-17): one agent text per command string, such as
  `{{agent:handoff-next}}` (about 25 entries repeating the table's command forms, one more for
  each new command, and a wording in each for every agent added later whose form isn't `/`); one
  agent text taking the command as an argument, `{{agent:command:handoff next}}` (an argument on
  every agent placeholder that only one uses, and the forms in two places); templates written in
  Claude Code's form, with the build rewriting each code span that starts with `/` and a skill's
  name (implicit, the kind of trigger the opt-in for end users' skills set aside, and it would
  rewrite a literal path such as `/docs` silently in an end user's skill); and a built-in agent
  text for the prefix, `` `{{agent:command}}handoff next` ``, filled from the table (three
  exceptions to agent texts' rules: a name matching no TOML key, a definition outside
  `agent-texts.toml`, and one end users could use; a merge rule for code spans; a fill-order rule;
  and only a prefix, so a plugin's namespace on dev-home-toolkit's skills alone would need a
  second one).
- For merged copies' labels (2026-12-17): "X in Claude Code, Y in Codex" with "In Codex:" lines
  (untested, and "In Codex:" reads as a fact about Codex); a paragraph repeated for each agent (it
  repeats the shared text); a note at the top of each merged copy explaining the labels (words on
  every command for a gain the measurement didn't need); and, for an inline wording that's empty
  for some agents or a wording of several blocks, a "(Claude Code only)" label or a label on each
  block (an untested shape, unclear once a third agent has a wording of its own, and nothing
  planned needs it).
- For `allowed-tools` (2026-12-17): a frontmatter agent text for Claude Code only (Claude Code's
  syntax would still be what every agent's rules are parsed from, only hidden in an agent text);
  and one agent-neutral list in each skill's `dev-home-skill.json`, from which each agent's module
  writes its own form (a new public field, and decisions 0094 and 0073 reopened, before any
  supported agent reads the field differently).
- For lines a console or several agents read (2026-12-17): every supported agent's form, always
  (forms some readers can't use, and longer lines with every agent added); and no form at all
  (nothing to type).
- For the lines on whether this chat waits for a subagent (2026-12-17): an agent text per agent
  (Codex's wording would state behavior nobody had seen these skills produce, and go stale).
- A plain-text convention for differences; markers with every passage kept everywhere; blocks of
  agent-only lines; placeholders keyed by agent alone; a whole `SKILL.md` per agent kept by hand;
  one file of every agent text; definitions in comments inside the template; one Markdown file per
  agent text; no file for all (the 2026-10-23 list).

**Look again if:** an agent follows another agent's labeled lines, or a PC comes to have more than
about three agents sharing one folder, where a pointer's extra turn may cost less; Claude Code
comes to read `~/.agents/skills`; agents sharing a folder come to read one field with different
syntaxes; Codex documents a variable that marks the commands it runs; the cost of an extra read
changes; Codex comes to accept `/` before a skill's name; a supported agent that shares a folder
reads `allowed-tools` differently; or end users' own skills come to declare pre-approvals, when an
agent-neutral list is worth weighing.
