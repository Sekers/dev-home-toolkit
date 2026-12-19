# 0102: A skill for testing drafts

**Built:** not yet.

**Decision:** dev-home-toolkit gets one skill for testing drafts that agents follow, starting
with skills, rules, and other instructions, and open to more kinds of text if creating it shows a
benefit. When the text is something other people will use, its test agents run without the
tester's own always-on rules. It's created later, and its name, commands, whether agents may start
it, its test plan, and each agent's way to run clean test agents are decided then. Decided by the
developer on 2026-12-19.

**Why:**

- `think-it-through`'s `fresh` used to test drafts, which went beyond what that skill is for, and
  it stopped on 2026-12-18 ([0095](0095-think-it-through.md)). Testing drafts still needs a home:
  the developer tests skills and rules with fresh agents often, as two research pages record.
- A test of something other people will use should run without the tester's own rules, since
  those people don't have them. Agents started with an agent product's own subagent tool load the
  user's always-on rules (Claude Code 2.1.352, measured 2026-12-18), so the skill sets up clean
  test sessions itself: in Claude Code, a `claude -p` session that loads only the text under test
  ([think-it-through tests](../research/think-it-through-tests.md), its 2026-12-18 method).
- dev-home-toolkit supports more than one agent, now and later
  ([0073](0073-agents-added-later.md)), so each agent's way to run clean test agents lives in the
  skill and its script, not in an end user's rules or a page in `docs/`.
- Anthropic's `skill-creator` tests skills, running test cases with and without the skill and
  grading the results, and Claude Code's `claude plugin eval` runs a plugin's own eval cases.
  Neither covers rules, and `skill-creator` starts ordinary subagents.
- One skill for every kind: the method is the same, and only how the text reaches a test agent
  differs.

**Costs:** a new skill: its design, a script, a docs page, README rows, and about ten setup tests
to edit, unless the setup-menu tests stop depending on which skills are built in first; and, if
agents may start it, its description in every session.

**Options set aside:**

- **One skill per kind** (skills, rules, instructions): the method repeated in each, up to three
  descriptions loaded in every session if agents may start them, and three sets of setup tests.
- **An always-on rule in the end user's own rules, pointing to a method:** in the user's
  knowledge base, it works only for that user; written into the rule, it costs words in every
  session of every agent for steps only one agent can use; on a page in `docs/`, it puts method
  knowledge in the toolkit, which the developer doesn't want it to hold.
- **A custom Claude Code subagent type with `omitClaudeMd: true`, installed by setup:** Claude
  Code only, and untested whether it leaves out the user's `rules/` folder. It may still be how
  the skill runs clean test agents in Claude Code.
- **Testing drafts inside `/think-it-through fresh`:** see 0095.

**Look again if:** an agent product gets subagents that can leave out the user's own
instructions, so the skill no longer needs to start sessions itself there.
