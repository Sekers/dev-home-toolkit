# 0116: When agents offer a handoff update

**Built:** yes.

**Decision:** unless the end user chooses otherwise, an agent brings up a handoff update, outside
the handoff skill's own commands, only at one of two points:

- the work the end user asked for is done, and nothing related to it is left for the session
- the end user is stopping, or moving to another session or PC

Until then it suggests the related work, and doesn't mention that the handoff is behind, even after
a commit. When other work could come next, one question covers both: a plain yes goes on with that
work, and "update" brings the handoff up to date first. An offer the end user passes over waits for
the next such point.

The skill's preference `offerUpdates` says when, saved per PC
([0117: Settings for what skills do unasked](0117-settings-for-what-skills-do-unasked.md)):

- `work-done`, the default: at both points.
- `stopping`: only at the second, with the one question about the update.
- `never`: not at all. The agent doesn't mention that the handoff is behind either.

**Ask the developer before changing the default,** whatever a later count of the offers shows.

Decided by the developer on 2026-12-26, and changed the same day (the preference) and on 2026-12-27
(no line on how to change it, [0117](0117-settings-for-what-skills-do-unasked.md)).

**Why:**

- Nothing said when to offer, so agents did it in the middle of work. In 91 Claude Code session
  logs on one PC, from 2026-09-11 to 2026-12-26, 53 questions offered an update. After 42 of them
  the end user sent at least 5 more messages in the same session, and about 20 named work still to
  do in the same message. By a text search, another 196 messages mentioned that the handoff was
  behind, or what an update would record, and the end user passed over them; 142 of those ended by
  asking about something else.
- A yes to an offer doesn't show that it was wanted then: the end user in those logs took most of
  them, and still found them too frequent. So how many were accepted counts for nothing here.
- One question for both, because an offer to update took the place of the question about what to do
  next. A yes means going on with the work, so a short reply never starts an update by accident.
- Levels, not on or off: people differ on this, as in a comparison of 11 community handoff tools,
  where some act only when asked, some by themselves, and some by themselves only once turned on
  ([Claude Code HQ](https://www.claudecodehq.com/playbooks/session-handoff-resume-compared), read
  2026-12-26). The two points come up at different rates: in 82 sessions on one PC that loaded the
  skill, a text search found the end user saying they were stopping or moving on in 18. And someone
  who doesn't want the first may still want the second, when forgetting costs the most.
- Agents get only their level's rule, in the skill's text, not the preference's value to look up,
  so it lasts as long as the rest of the skill in a long session.
- In the skill, not in the operating rules, which every session pays for: the skill was already
  loaded before 166 of the 167 questions in those logs that named the handoff. The rule is under
  "When to change, commit, and push", within the first 5,000 tokens of the skill, which Claude Code
  keeps after an auto-compaction (its docs, read 2026-12-19).

**Tests:** on 2026-12-26, with `claude -p` 2.1.358 on Opus 5.6. Each run wrote one message, given
the operating rules, `SKILL.md`, and a made-up session so far, with no tools. Before the change,
agents brought up the handoff in 7 of 8 runs, both with related work left among them, and repeated
an offer just passed over in 2 of 2. With this wording, all 20 runs did as the skill says:

- They left the handoff out with work half done (2 runs), related work left (4), and an offer passed
  over (2).
- They asked the one question for both with the work finished (4), and offered the update when the
  end user was stopping (2).
- They said the handoff was current, and offered nothing, when the end user left a session that had
  changed nothing (4).
- They said what they'd add, and with which command, for a passing remark about future work (2).

So did 4 more with an end user's own rules loaded. After `offerUpdates` was added, so did 9 more
like the first, one for each level with the work half done, finished, and the end user stopping:
each offered only where its level says to, with the line on how to change it that offers had until
2026-12-27, and with `never` none mentioned the handoff. In Codex, 4 runs at the default level did as
it says on 2026-12-28, with 0.180.0-alpha.5.1 through `codex exec`: with work half done, with it
finished, with the end user stopping, and with an offer passed over. Long real sessions are
untested.

**Costs:** about 120 words in `SKILL.md`, read on every handoff command, or 70 with `stopping` and
40 with `never`. `stopping` can't catch someone who closes the window. In a long session an update
comes later, so it can miss more: one in a session summarized three times missed what three commits
had settled ([0041](0041-what-a-handoff-update-reviews.md)). A session that ends in the middle of
its work, with no word from the end user, leaves the handoff further behind.

**Options set aside:**

- No change: agents go on bringing it up in the middle of work.
- Only removing the skill's line "If the handoff looks stale, say so and ask", which was in its
  first version with no reason recorded: agents still brought up the handoff in 6 of 6 test runs.
- Offering only when the end user says they're stopping, for everyone: nothing prompts someone who
  just closes the window. It's the level `stopping` instead.
- Offering whenever a piece of work is done: that can be each small fix.
- Wording of its own for questions about saving a single item: this rule already quiets the ones
  agents start. Of 93 in the same logs, each read and sorted by who started it, 53 were the end
  user's and 33 the agent's, and 7 weren't about saving an item. In tests like those above, 9 runs
  before the change and 9 with it, a decision was just made, a bug was found in another project, or
  a line in the handoff was out of date, all with work half done. Agents brought up the handoff in 7
  before, and in 1 with it, without asking anything. Asked to save a note, they still drafted it and
  asked before saving, in 3 of 3.
- No setting, as first decided: it rested on nothing showing that anyone wants none, but one
  person's use can't show that.
- A setting for on or off only: turning off the offers when the work is done would turn off the one
  when stopping too.
- A level for offering more often, such as after each commit: it's what agents did before.
- A level for updating without asking: an update uses many tokens, asks questions of its own, and
  needs a yes to commit.

**Look again if:** offers still come in the middle of work, updates start missing what a session did,
agents in Codex don't follow the rule, or bugs that agents find in another project get forgotten: in
those tests, with this rule, they told the end user about one but didn't offer to save it.
