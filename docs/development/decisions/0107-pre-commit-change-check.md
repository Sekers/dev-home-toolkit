# 0107: pre-commit-change-check

**Built:** yes, except: the built-in rule that makes it automatic.

**Decision:** dev-home-toolkit ships a skill, `pre-commit-change-check`, that has the agent check a
project change before it's committed: the change itself, its claims included, and everything else
in the project that it breaks or leaves wrong.

- It runs only when the end user, or a rule of theirs, asks. No operating rule starts it. The rule
  that makes it automatic is to be a built-in rule ([0067](0067-built-in-rules.md)), which applies
  only with a yes:

  > With the `pre-commit-change-check` skill available, run it before committing a project change,
  > or asking me to. Neither is ready without its "Pre-commit change check" report.

  Until built-in rules are built, the skill's page gives that line to copy, and says it does nothing
  without the skill.
- The same agent does the check, piece by piece. It starts no built-in review and no second agent
  unless the end user asks. It makes only fixes it can confirm, and reports the rest.
- It ends with a report in fixed words, `Pre-commit change check:` and `full`, `fixes only`, or
  `skipped`, with what it searched for, so the end user can tell whether it ran.

Decided by the developer on 2026-12-21.

**Still to discuss, when built-in rules are built:** what a rule does when the skill it names isn't
added. Proposed: a rule can require a skill, as it can an operating system or an agent, so setup
leaves the rule out where the skill isn't added, says so, and offers to add the skill. The developer
wants to weigh it again then.

**Why:**

- Agents asked to commit changes that still had mistakes, after saying they had checked. In one end
  user's sessions, about 80 of the 100 checks they asked for found something to fix, mostly text
  that claimed more than the evidence or that the change had made wrong elsewhere, and in 71 the
  agent had just said it checked something ([the logs and the
  tests](../research/pre-commit-change-check-tests.md)).
- Always checking before a commit is a choice about how someone works, and it costs tokens on each
  commit, so having the skill doesn't decide it.
- The built-in reviews look for bugs in code. Neither Claude Code's `/code-review` nor Codex's
  `/review` is documented to check what docs and commit messages claim, or docs elsewhere that a
  change made wrong (read 2026-12-21). In the same sessions they, and second agents, cost four to
  six times what a check by the same agent did.
- Its wording starts from the sentence that end user typed. A first wording asked for "as few turns
  as you can", to save the conversation being read again, and what breaks. It found none of the
  known mistakes in its tests, with the lines on screen, so the steps now go piece by piece and ask
  what's missing too.
- The report has fixed words because an agent's "I checked" meant so little, and a commit question
  without it is plainly incomplete.

**Costs:** the description's 56 words, in every session where the skill is added; the skill's 404
words, and the check itself, each time it runs; and, with the rule, about 25 words in every session.

**Options set aside:**

- An operating rule for everyone who has the skill: it takes away the choice of having the skill
  without the check at every commit.
- A preference in the skill: preferences are per PC, and setup can't switch an always-on line by
  one.
- Calling the built-in reviews: see Why. They also differ by agent.
- Only a rule, with the steps in it: every session would load them, long before the commit.
- The names "Change check", which doesn't say when it runs, and "Pre-commit check", also a git
  hook's name.
