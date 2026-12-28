---
name: knowledge
description: Private general knowledge base for coding and AI work (languages, programs, extensions, libraries, platforms, and AI agents such as Claude Code and Codex), kept in the private dev-home repo. Check it before researching or testing a general question about these, or asking the user to test one, even partway through other work. Also use when the user runs /knowledge or $knowledge, asks to look something up in or add something to the knowledge base, or {{IF offerCandidates}}when a hard-won general finding comes up during work{{ELSE}}asks what's worth adding to it{{END}}.
allowed-tools: "Bash({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py) Bash({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py *) PowerShell({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py) PowerShell({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py *) Bash({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py) Bash({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py *) PowerShell({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py) PowerShell({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py *)"
---

# Knowledge base

The knowledge base is `{{CONTENT_DIR}}/knowledge`, in the user's private repo, dev-home. Its
`README.md` is the index. The rules for filing notes are in `{{SKILL_DIR}}/filing-rules.md`;
read them before adding or changing anything.
{{passage:running-commands}}

{{passage:dev-home-sessions}}

{{COMMAND_FORMS}}

## Sync with GitHub (plain /knowledge, and before adding)

A lookup reads the local copy and never syncs. Plain /knowledge, with nothing after it, and
adding a note (step 3 of Add or update) sync first, with
`{{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py --skill knowledge --stamp {{SKILL_STAMP}} --fetch auto`.
When dev-home is in active use on several copies, such as two PCs, it checks GitHub every time,
so the list of subjects and the note you add are up to date; with one, only every few hours,
since nothing else changes it.

1. Run the command. It syncs dev-home and runs setup, then checks that this skill hasn't changed
   since you loaded it.
   {{passage:missing-python}}
   Pass on anything it prints beyond `OK`:
   {{passage:reload-line}}
   {{passage:sync-lines}}
   {{passage:repeating-lines}}
   - `PROBLEM`: show it to the user.
2. Tell the user in one line where things stand: up to date, pulled, pushed, or not checked and
   why.

## With no request

Sync (see above), then list the subjects in the index and ask what to look up or add.

## Look something up

1. Read the index, `{{CONTENT_DIR}}/knowledge/README.md`.
2. Open only the file the index points to.
3. For fast-moving subjects such as `ai-agents`, re-check anything last verified more than about
   three months ago before relying on it, and offer to update the note.

## Propose

{{IF NOT offerCandidates}}
The user has turned off knowledge candidates on this PC: offer one only when they ask what's worth
adding.

{{END}}
Offer a candidate only when it qualifies; most sessions have none. It qualifies in one of two
ways:

- **Finding:** a general fact that took real digging and was checked in this session, by a test
  you ran or documentation you read. Reasoning, memory, and general know-how don't count.
- **Pitfall:** a mistake AI agents make regularly and are likely to make again in the user's
  setup (their operating system, shells, and agents), with a fix checked in this session. It
  recurs if the user says so, if it happened more than once this session, or if it's a known,
  documented problem. One slip isn't enough.

Either way, it must pass the general test (Add or update, step 1) and be worth its token cost: a
future session is likely to need it, and reading it costs less than working it out again. Never
offer:

- anything already in this knowledge base, in the instructions every session loads, such as the
  user's own rules, or in this skill or one made to work with it, such as one that tells agents
  to look things up in or add them to this knowledge base (offer to fix that file instead, if
  it's wrong or incomplete). A copy in any other skill, or in one project's instructions, doesn't
  stop an offer, since a later session may not have that skill or be in that project; but reading
  it there doesn't check it (it still has to qualify above),
- well-known basics: facts an agent starting a fresh session would already apply correctly, such
  as that `git add` stages files. It doesn't matter whether the user knows it, or whether you know
  it now: if an agent got it wrong this session, it isn't a basic (it still has to qualify above),
- your own reasoning or design choices.

Offer it in one line at a natural stopping point, and wait for a yes:
`Knowledge candidate: <folder>/<file>: <what we learned>. Evidence: <the test we ran or the page
we read; for a pitfall, also how we know it recurs>. Add it, commit, and push?`
If you can't fill in the evidence from this session, don't offer it.

Docs first: when the finding is about a project whose docs the user can change, such as their
own or one they contribute to, and it's a normal docs item, end the line with
`It may belong in <project>'s docs instead. Docs, or add it to the knowledge base, commit, and push?`
in place of `Add it, commit, and push?`. A minor note that would clutter the docs and confuse
readers goes in the knowledge base without asking. If the user picks the docs, edit them only in
a session in that project, after a yes to the exact text; this skill never commits them. In any
other session, tell the user, so it can be done there.

## When to change, commit, and push

{{passage:commit-rules-opening}}
Any other file, such as a skill or an instructions file you offer to fix (see "Propose"), is
edited only after a yes to the exact text. This skill never commits it: committing it follows the
rules that cover that file: the skill that looks after it, if there is one, that repo's own rules,
and the user's own rules.

{{passage:commit-rules}}

## Add or update

The typed command is `/knowledge add <what you learned>`. Go ahead only as "When to change,
commit, and push" says, or after a yes to a candidate you offered.

1. Apply the general test: it helps any project that uses the same language, platform, program,
   extension, library, or service, whoever makes it, the user's own included, and it names no
   tenant, personal path, or other private detail. Judge the fact, not the project where it came up.
   What only helps work on one project's own code, such as its internals or why it was built that
   way, fails: it goes where that project's AGENTS.md says research goes. If it fails, it doesn't
   belong in the knowledge base: tell the user why, and add nothing.
2. Read `{{SKILL_DIR}}/filing-rules.md`, unless you already did this session.
3. Sync (see above), unless that already ran this turn.
4. Add the finding to the matching topic file, or create one by the rules. Label its evidence
   and date it, with versions. Keep it short, because every line costs tokens each time the file
   is read, and prefer adding to an existing file over creating one. When changing an existing
   fact, follow the rules under "When facts change".
5. If you added, renamed, or split a file, update the index table in
   `{{CONTENT_DIR}}/knowledge/README.md`.
6. Run
   `{{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py --message "knowledge: <folder>/<file>" "<path>" ...`,
   naming every file you created, changed, or deleted (a rename is its old and its new path),
   plus `knowledge/README.md` if the index changed. It commits only those, then syncs.
   {{passage:after-commit-lines}}
7. Show the user what changed.

{{passage:unsigned-commits}}

Never store secrets, credentials, tenant or account IDs, or personal information about anyone
other than the user, such as customer or colleague data. Never copy knowledge-base text or
dev-home paths into project files, commits, PRs, or issues.
