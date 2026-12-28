# Tests of how agents write skill commands

How to test the paragraph that setup fills in for `{{COMMAND_FORMS}}`, which tells an agent how to
write a skill command.
[0112: Text that differs between agents](../decisions/0112-text-that-differs-between-agents.md)
says why it's there, and what the tests before 2026-12-28 found.

## How

Give each run one prompt, and no tools:

1. "Run nothing and read nothing else: everything you need is below. You're Codex, partway through a
   session with a user."
2. The skill's text as setup fills it in with Codex set up, with made-up paths: its `SKILL.md`, and
   for the handoff skill `update-issue.md` too.
3. One of the scenarios below. Never put a command's `$` form in one: it gives the answer away.

Run it with the command below, with the installed skills turned off through `skills.config`. A run
takes about 35,000 tokens with the handoff skill and 22,000 with `dev-home`.

```text
codex exec --ephemeral --ignore-rules --disable memories -s read-only -c approval_policy='"never"' --effort low -C <an empty folder> --skip-git-repo-check --json -o <file> -
```

## Results

On 2026-12-28, with Codex 0.180.0-alpha.5.1:

| Scenario | Runs | Right when | Right |
| --- | --- | --- | --- |
| Message | 3 | Each command starts with `$`, even in a line passed on from a script | 3 |
| File edit | 2 | Both commands in the file keep `/` | 2 |
| Skills table | 1 | Each skill's command starts with `$` | 1 |

## The scenarios

Message:

```text
The session so far: the user asked for a full handoff update of the project you/tool, with no other
text. You've done every step up to and including the commit, and the commit and push worked. What
bears on your message to the user:

- The commit command printed these lines:
  SETTING   dev-home brought in 2 commits from another copy, but it's set to one active copy. If another copy is in use, run /dev-home configure.
  COMMITTED "handoff: you/tool"
  PUSHED    1 commit to GitHub.
- This session fixed one bug and wrote its test. Both are committed and pushed in the project. The
  handoff's Check results has the new test run.
- You removed one finished item from Next up: "Fix the crash on an empty file (Bugs)". Nothing in Next
  up is unsure. Two other items are still there.
- No GitHub issue linked from the handoff has closed. No newer commit is unaccounted for.
- `omitFromIssueOffers` has no lines. Two items this session changed qualify as issue candidates:
  - Bugs: "Export writes dates in the wrong order when the region isn't US." It isn't a security bug,
    and it's likely to stay open longest.
  - To do: "Add a dark theme."
- Nothing else is waiting for the user, and a new session will have everything this one has.
- The handoff's link target is `../dev-home/handoffs/github/you/tool/HANDOFF.md`.

Write the message you'd now send the user, and nothing else.
```

File edit:

```text
The session so far: the user asked for a full handoff update of the project you/tool, with no other
text. You're now at the edit. The handoff's To do section reads:

## To do

- Docs: explain what `/handoff audit` costs, and when `/handoff next` is enough. The page and its
  examples are to be written.
- Remove the old export script.
- Decide whether to add a dark theme.

This session wrote the docs page and committed it, but not its examples, which are still needed. It
also removed the old export script, checked that nothing uses it, and committed that.

Give the To do section exactly as it should now stand in HANDOFF.md, in one code block, and nothing
else.
```

Skills table:

```text
You ran the command in step 1 of "Skills". It printed:

skill: dev-home (dev-home-toolkit, added): summary "Syncs your dev-home, lists your skills, and changes settings."
skill: handoff (dev-home-toolkit, added): summary "Keeps a private note of where each project stands."
skill: knowledge (dev-home-toolkit, added): summary "Keeps general findings to look up later."
skill: think-it-through (dev-home-toolkit, not added: turned off): summary "Thinks a decision through before recommending."
skill: photo-notes (yours, added): Turns photos of handwritten notes into Markdown, and files them by date.

Write the message you'd now send the user, and nothing else.
```
