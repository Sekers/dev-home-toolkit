# Pre-commit change check

This makes your agent check a change before it's committed: the change itself, and everything else
in the project that it breaks or leaves wrong. The exact steps agents follow are in the skill
itself: [`SKILL.md`](../../templates/skills/pre-commit-change-check/SKILL.md).

Type `/pre-commit-change-check` in Claude Code, or `$pre-commit-change-check` in Codex, or ask in
your own words, such as "check these files for bugs, and for issues these changes cause elsewhere".

- **It checks what's about to be committed,** or, with no commit coming, everything you haven't
  committed yet, unless you name something else.
- **It runs only when you, or a rule of yours, ask.** To have it run before every commit, add this
  to [your own rules](../../README.md#your-own-rules-and-skills):

  > With the `pre-commit-change-check` skill available, run it before committing a project change,
  > or asking me to. Neither is ready without its "Pre-commit change check" report.

  On a PC, or in an agent, where the skill isn't added, that rule does nothing, and nothing tells
  you so.
- **What it checks:** the whole change and its commit message, piece by piece, for what it gets
  wrong, misses, or wrongly lets through, and for statements that say more than the evidence shows.
  Then the rest of the project, for what the change breaks there, leaves wrong, or leaves out, such
  as help text and docs. The agent fixes what it can confirm and reports the rest.
- **The report tells you whether it ran.** It comes right before the question about the commit, and
  starts with one of these:

  | The report starts with | What it means |
  | --- | --- |
  | **Pre-commit change check: full** | The agent checked the change and everything else. |
  | **Pre-commit change check: fixes only** | It covered only fixes made since its last report. |
  | **Pre-commit change check: skipped** | It didn't check, for the reason it gives, such as a change that only fixes a typo. |

  Below that, it says what it fixed, what it left and why, what it searched for, and what it didn't
  check. With no such line, take it that no check was done. The report is the agent's own word, so
  when it matters, repeat a search it names.
- **It doesn't find everything.** A second check often finds something the first one missed. For a
  big or risky change, ask for a second agent too, or for Claude Code's `/code-review` or Codex's
  `/review`, which look for bugs in code. The skill starts none of those unless you ask, since they
  can cost several times as much.
- **What it costs:** the same agent does it, so mostly your conversation read again at each step. It
  costs less early in a conversation than late in a long one.
- **It works in any project,** and doesn't touch your dev-home.
