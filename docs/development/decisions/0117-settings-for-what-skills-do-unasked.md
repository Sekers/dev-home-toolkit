# 0117: Settings for what skills do unasked

**Built:** yes.

**Decision:** something one of dev-home-toolkit's skills does without being asked gets a setting, a
preference of the skill's, when different people would want different things. What a skill is for,
which anyone who adds it wants, gets none, so the settings stay few. Decided by the developer on
2026-12-26, and changed on 2026-12-27 (no line on how to stop an offer) and 2026-12-29 (the check
before a commit on by default).

- Three came with this decision, beside `handoff`'s `offerIssues`
  ([0108](0108-which-items-to-offer-as-issues.md)), each saved per PC, as every preference is
  ([settings.md](../settings.md)):

  | Skill | Preference | Default | What it decides |
  | --- | --- | --- | --- |
  | `handoff` | `offerUpdates` | `work-done` | when agents offer to update the handoff, if ever ([0116](0116-when-agents-offer-a-handoff-update.md)) |
  | `knowledge` | `offerCandidates` | yes | whether agents offer to add what they learned to the knowledge base |
  | `pre-commit-change-check` | `runBeforeCommit` | yes | whether agents run the skill before committing a project change |

- A yes-or-no preference can switch the skill's always-on lines. The skill's block in the operating
  rules names it, and setup writes the block only where the skill is added and the answer is yes
  ([0058: Skills' always-on lines](0058-skills-always-on-lines.md)).
- Where the skill's own text has agents do the same thing, the answer picks that text too, with
  `{{IF <preference>}}` ([skills.md](../skills.md)). With `offerCandidates` off, `knowledge` tells
  agents to offer a candidate only when asked, and its description names that in place of findings
  that come up during work. `handoff`'s update offers one only when the always-on rules say to, so
  it follows the same answer. `handoff`'s own rule has a version for each level of `offerUpdates`.
- An offer never says how to stop it. The skill's page in `docs/skills/` does.
- `handoff` keeping a project's status, and `knowledge` looking things up before research, get no
  setting: they're what those skills are for.
- So a rule about one of dev-home-toolkit's skills goes in that skill's block, with a preference if
  it's optional. Built-in rules ([0067](0067-built-in-rules.md)) are for rules that stand on their
  own.

**Why:**

- One way for every skill dev-home-toolkit ships (the developer): the line comes and goes with its
  skill, so it never sends an agent to a skill it doesn't have, and the skill and what it does
  unasked are answered in one place.
- Knowledge candidates come up often: a text search of one PC's Claude Code session logs, from
  2026-09-11 to 2026-12-26, found 86 in 44 of 93 sessions, some of them about dev-home-toolkit
  itself. One person's logs can't show how many people want none, but other products let people
  choose. Codex has one setting for using memories and another for making them
  (`memories.use_memories` and `memories.generate_memories`; its memories page, read 2026-12-26),
  and Claude Code's auto memory can be turned off (`autoMemoryEnabled`; its memory page, read the
  same day), which people asked for (its issue #23544). Both save without asking, so they're close
  to an offer, not the same.
- Whether reviews run by themselves is a choice in Cursor's Agent Review and in CodeRabbit too
  (their docs, read 2026-12-26).
- The defaults: a candidate asks before it adds anything, and candidates are how the knowledge base
  fills. The check costs tokens at every commit, but its report shows the end user what it does,
  while nothing shows what they'd miss with it off ([0107](0107-pre-commit-change-check.md)).
- The text a preference picks stays in the skill's file, where it's read and reviewed with the rest
  of the skill, not in setup's code.
- The docs are enough to say how to stop an offer (the developer). Beside the offer, people who want
  it read it every time: a text search of 117 session logs on one PC, through 2026-12-27, found
  about 79 of 99 candidates taken.

**Costs:**

- Three more settings in setup's list and menu.
- An end user who hasn't read the docs may not know an offer can be turned off. One Enter at setup's
  first run keeps every default.
- Agents load the operating rules when they start, so a change needs a restart. A change to
  `offerCandidates` also changes the skill's stamp, so a session that has it loaded loads it again.

**Options set aside:**

- A built-in rule for each, planned for the check until 2026-12-26: one answer would cover every PC,
  but no built-in rule applies without a yes, so candidates would stop until each end user gave one;
  a rule could load where its skill isn't added; and they wait for version numbers.
- The lines always there with the skill, and no setting: nobody could have the check without it
  running at every commit.
- A setting for the check only: anyone who wants no candidates has to turn each one down, or give up
  the skill.
- One switch per skill, yes, only when asked, or no: it can't keep `knowledge`'s lookups without its
  candidates, and it repeats Claude Code's own `user-invocable-only`, so the two could disagree.
- Saving the answers once for every PC, in `dev-home.json`: preferences would work two ways, and
  each change would be a commit.
- One list of everything skills may do unasked: a saved list leaves out what's added later, without
  the end user knowing.
- A line beside each offer on how to stop it, as until 2026-12-27: people who want the offer read it
  every time.
- That line only until the end user answers the setting: one Enter at setup's first run answers them
  all, so new end users would never see it.
- Saying it only after someone turns an offer down: the docs are enough.
- The names `offerFindings`, since a finding is one of the two kinds of candidate, and
  `checkBeforeCommit`, since "check" in the settings means checking GitHub.

**Look again if:** people want different answers in different projects, many people change a
default, or there are more than about five such settings (four now).
