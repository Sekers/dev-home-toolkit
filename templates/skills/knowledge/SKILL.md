---
name: knowledge
description: Private general knowledge base for coding and AI work (languages, programs, extensions, libraries, platforms, and AI agents such as Claude Code and Codex), kept in the private dev-home repo. Check it before researching or testing a general question about these, or asking the user to test one, even partway through other work. Also use when the user runs /knowledge or $knowledge, asks to look something up in or add something to the knowledge base, or {{IF offerCandidates}}when a hard-won general finding comes up during work{{ELSE}}asks what's worth adding to it{{END}}.
allowed-tools: "Bash({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py) Bash({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py *) PowerShell({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py) PowerShell({{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py *) Bash({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py) Bash({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py *) PowerShell({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py) PowerShell({{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py *)"
---

# Knowledge base

The knowledge base is `{{CONTENT_DIR}}/knowledge`, in the user's private repo, dev-home. Its
`README.md` is the index. The rules for filing notes are in `{{SKILL_DIR}}/filing-rules.md`;
read them before adding or changing anything. Run the commands below exactly as written.
Claude Code and Codex both run them without asking. In Claude Code they're pre-approved, and
Codex runs them outside its sandbox, where git can use the user's sign-in. Keep double quotes,
`$`, and backticks out of any text you fill in, such as a commit message, because shells and
Codex read them as syntax.

Sessions in other projects, and Codex, use dev-home at the same time, so a file there that you
didn't change may be someone's work in progress. Except for read-only commands, run git in dev-home
only through `{{TOOLKIT_DIR}}/sync.py`, which commits only the files you name and runs one sync at a
time. Never stage, commit, stash, or discard a file yourself.

{{COMMAND_FORMS}}

## Sync with GitHub (plain /knowledge, and before adding)

A lookup reads the local copy and never syncs. Plain /knowledge, with nothing after it, and
adding a note (step 3 of Add or update) sync first, with
`{{PYTHON}} -I {{SHARED_SKILL_SCRIPTS_DIR}}/prepare.py --skill knowledge --stamp {{SKILL_STAMP}} --fetch auto`.
When dev-home is in active use on several copies, such as two PCs, it checks GitHub every time,
so the list of subjects and the note you add are up to date; with one, only every few hours,
since nothing else changes it.

1. Run the command. It syncs dev-home and runs setup, then checks that this skill hasn't changed
   since you loaded it. If it can't start because `{{PYTHON}}` doesn't exist, tell the user that
   dev-home-toolkit needs Python 3.12 or later: to install it if they have none, then run
   `py {{TOOLKIT_DIR}}/setup.py` in a terminal. Then stop. Pass on anything it prints beyond `OK`:
   - `RELOAD`: this skill has changed since you loaded it, so these steps are out of date. Show
     the line, and stop: the user runs the command again to load the new steps.
   - `OFFLINE`: GitHub couldn't be reached. When the line says dev-home may be behind, say the
     knowledge base may be stale too. With one active copy, it says nothing should be missing
     instead, so don't call the knowledge base stale. When the line is about dev-home-toolkit, say
     its updates weren't checked. Then continue.
   - `SETTING`: dev-home is set to one active copy, but the sync brought in commits from
     another. Pass the line on, with its advice to run `/dev-home configure` if another copy is
     in use, and never change the setting yourself. Then continue.
   - `LEFT`: leave the file alone. Another session may be editing it.
   - `STALE`: nobody has touched the file for 15 minutes. Say what changed in it, then ask "Commit
     and push it?". On a yes, run
     `{{PYTHON}} -I {{TOOLKIT_DIR}}/sync.py --message "sync: <what changed>" "<path>"`.
   - `UPDATE`, `NEW`, `LARGE`, and `LONG`: tell the user each such line once per session, as its
     own line, and continue.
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
{{IF offerCandidates}}
Just before the candidate, put this line: `You can stop knowledge candidates with /dev-home configure
(the "Offer knowledge candidates" setting).`
{{END}}

Docs first: when the finding is about a project whose docs the user can change, such as their
own or one they contribute to, and it's a normal docs item, end the line with
`It may belong in <project>'s docs instead. Docs, or add it to the knowledge base, commit, and push?`
in place of `Add it, commit, and push?`. A minor note that would clutter the docs and confuse
readers goes in the knowledge base without asking. If the user picks the docs, edit them only in
a session in that project, after a yes to the exact text; this skill never commits them. In any
other session, tell the user, so it can be done there.

## When to change, commit, and push

These rules say when you may change a file, and when you may commit and push it. They apply to
the files this skill works on in dev-home: the knowledge base's notes and its index, and any file
a sync lists as `STALE`. For those, follow these rules rather than any rule written for the
user's project repos. Committing and pushing happen together, in one run of `sync.py`, so
they're approved together. Any other file, such as a skill or an instructions file you offer to
fix (see "Propose"), is edited only after a yes to the exact text. This skill never commits it:
committing it follows the rules that cover that file: the skill that looks after it, if there is
one, that repo's own rules, and the user's own rules.

- A command the user typed is the go-ahead for that one change: make it, commit it, and push it.
- A request in plain words works the same way only when it's a direct instruction to do exactly
  what one command does, such as "add this to the knowledge base: ...". Say which command you're
  treating it as, then act. None of these is a direct instruction: hedged wording ("we should",
  "maybe", "I wonder"), a question, several requests at once, or anything you're unsure about.
- Any other request for a change gets a draft first: the exact text you'd add, change, or remove,
  and where, ending with one question: "Save, commit, and push this?". A plain yes covers all
  three, for that draft only. If you change the draft, show it again and ask again.
- If the reply names only some of the three, such as "save it", do only those, and say what you
  left undone. `sync.py` pushes every commit it makes, so for "commit, but don't push", say so
  and leave the change uncommitted.
- When a request could be a read or a change, treat it as a read and ask.
- Not a request at all, so change nothing: a remark, or a plan the user approved that mentions
  the knowledge base. Say what you'd add, and name the command that would do it.
- When you offer a change yourself that would be its own commit, such as adding a finding, say
  in the same question that it will be committed and pushed: "Add it, commit, and push?".
- One command or one yes covers only the change it was given for, never a later one, even in the
  same session or for the same file. An earlier "commit everything" doesn't cover changes made
  after it.
- A plain sync, `sync.py` with no `--message`, needs no yes, because it never commits a changed
  file. It brings in other PCs' commits, merging them when both PCs have new ones, and pushes
  commits already made on this PC.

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
   - `OFFLINE` or `PENDING`: the commit is safe on this PC, and a later sync pushes it.
   - `PROBLEM`: stop and show it. The files are safe on this PC.
7. Show the user what changed.

Commits in dev-home are unsigned on purpose: setup turns signing off in that repo's own git
config. That is not bypassing signing, and the project repos keep signing as usual.

Never store secrets, credentials, tenant or account IDs, or personal information about anyone
other than the user, such as customer or colleague data. Never copy knowledge-base text or
dev-home paths into project files, commits, PRs, or issues.
