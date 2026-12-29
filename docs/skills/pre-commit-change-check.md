# Pre-commit change check

This skill starts a quick and cost-effective review of a change before you commit it. It reviews the
code, the comments and the docs.

The code review looks for bugs in the changed code and for other code that the change breaks. It
isn't meant to be as comprehensive as Claude Code's `/code-review` or Codex's `/review`.

The review of comments and docs looks for anything that is wrong or out of date. It covers the text
in the change and any text elsewhere in the project that describes what changed.

Your agent fixes the problems it can confirm. Then it reports what it fixed, what it left and what
it checked. The exact steps agents follow are in the skill itself:
[`SKILL.md`](../../templates/skills/pre-commit-change-check/built/SKILL.md).

Agents run it on their own before each commit. To run it yourself, type `/pre-commit-change-check`
in Claude Code, or `$pre-commit-change-check` in Codex, or ask in your own words, such as "check
these files for bugs, and for issues these changes cause elsewhere".

- **It checks what's about to be committed,** or, with no commit coming, everything you haven't
  committed yet, unless you name something else.
- **You can stop it running before every commit** with [`/dev-home configure`](dev-home.md), such as
  `/dev-home configure stop running the check before every commit`. It then runs only when you, or a
  rule of yours, ask. The setting is "Run before every commit"
  (`skills.pre-commit-change-check.preferences.runBeforeCommit`), and it's on by default. Each PC
  has its own. Restart your agents after a change, so they load it.
- **What it checks:** the whole change, piece by piece, for what it gets wrong, misses, or wrongly
  lets through. It also runs changed code on a few cases its tests leave out, such as empty or
  malformed input, unless the code can't run there or could touch something real, such as a live
  system. Then the rest of the project, for what the change breaks there, leaves wrong, or leaves
  out, such as help text and docs. The agent fixes what it can confirm, runs fixed code again, and
  reports the rest, including any problem the change didn't cause. Last, it goes over the wording,
  for statements that are untrue or say more than the evidence shows. That comes last because a fix
  can make a comment or a docs page wrong. A commit message that's already written is checked too,
  but one the agent writes afterwards isn't. A settings file that a program reads counts as code.
- **The report tells you whether it ran.** It comes right before the question about the commit, and
  starts with one of these:

  | The report starts with | What it means |
  | --- | --- |
  | **Pre-commit change check: full** | The agent checked the change and everything else. |
  | **Pre-commit change check: fixes only** | It covered only fixes made since its last report. |
  | **Pre-commit change check: skipped** | It didn't check, for the reason it gives, such as a change that only fixes a typo. |

  Below that, it says which files it went through, what it fixed, what it left and why, what it
  searched for, and what it didn't check. Its "Code run" line says which cases it ran the changed
  code on, or that it only read the code, and why. Its "The wording, last" line says which files'
  statements it checked, and what it compared them with. With no line from the table, take it that
  no check was done. The report is the agent's own word, so when it matters, repeat a search it
  names.
- **It doesn't find everything.** A second check often finds something the first one missed. For a
  big or risky change, ask for a second agent too, or for Claude Code's `/code-review` or Codex's
  `/review`, which look for bugs in code. The skill starts none of those unless you ask, since they
  can cost several times as much.
- **What it costs:** the same agent does it, so mostly your conversation read again at each step. It
  costs less early in a conversation than late in a long one. On one PC, over eight days, checking
  took an estimated 4 to 6% of all usage, not counting the fixes it led to
  ([how that was measured](../development/research/pre-commit-change-check-tests.md#what-share-of-all-usage-it-takes)).
  Depending on your permission settings, your agent may ask before it runs the changed code.
- **It works in any project,** and doesn't touch your dev-home.
