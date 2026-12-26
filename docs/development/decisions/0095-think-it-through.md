# 0095: think-it-through

**Built:** yes.

**Decision:** dev-home-toolkit ships a recommended skill, `think-it-through`, that an end user
types to have the agent think a decision through before recommending, and, with `fresh`, to have
agents with none of the conversation test the recommendation. Decided by the developer on
2026-12-03; `fresh` stopped testing drafts on 2026-12-18.

- **Only when typed:** `disable-model-invocation: true` for Claude Code, and an
  `agents/openai.yaml` with `allow_implicit_invocation: false` for Codex, so neither agent starts
  it on its own, and its description loads in no session. `argument-hint` shows `fresh` in Claude
  Code's `/` menu.
- **The plain command** treats any earlier recommendation as one option among the others, works
  through the decision step by step and shows a line for each step, including who uses the
  project, what relies on what each option changes, and who needs what each option adds, checks
  its reply against a table of thoughts that skip a step, and ends with each option's gains and
  costs, with "(assumed)" after each claim of fact it hasn't checked, a recommendation, the
  Causes, Checked, Still unknown, and Worth revisiting lines, and one question. When the end user
  then asks or adds something, it changes its recommendation, or adds to it, only for something it
  missed, and never on the spot: it starts with "Thinking this through again:" and what it missed,
  and goes through the steps for that first (changed on 2026-12-25).
- **`fresh`** is the first word after the command. Before starting any agent, the skill writes
  down what would change its pick, and tells the end user how many agents, about how long, and
  their tokens, then starts them without asking: typing `fresh` is the go-ahead. When the words
  after `fresh` could start a subject, such as "fresh install", it asks which was meant.
- **Skills' frontmatter** may hold a field an agent documents for its own use, where a skill
  needs it and no other agent reads that field differently, beside `name`, `description`, and
  `allowed-tools`: in [skills.md](../skills.md) for dev-home-toolkit's skills, and in
  `templates/dev-home/AGENTS.md` for an end user's own.

**Why:**

- Agents skip steps of a careful decision in the same ways again and again: counting a fix's
  size, keeping a decision only because it was made, designing for today alone, listing a cost
  every option shares, and defending an earlier answer. A command that redoes the decision in
  view, with those thoughts named, makes the steps hard to skip. Well-known published skills
  work the same way: a table of the excuses agents give with the answer to each, and a required
  opening line (obra/superpowers); facts as the agent's job, never the user's (Matt Pocock's
  `grilling`); and the conditions for revisiting a decision (a `decision-making` skill), each
  read on 2026-12-03.
- An agent can't see its own blind spots, and agents without its conversation can. The fresh
  agents never get its options or its pick, so they find their own, and the bar is written down
  first, so results can't move it.
- **Only when typed:** a skill that's only ever typed gains nothing from loading its description
  in every session, and a `fresh` run costs too much to start by an agent's own choice. Codex
  drops a skill with `allow_implicit_invocation: false` from the model's list.
- **`fresh` as the word:** it says what happens, it matches the docs' "a fresh agent", and it's
  short, with no hyphen: Claude Code completes a skill's name, not what follows it. Typed-only, a
  chat that says "think it through fresh" can't start the costly run, and where an agent starts
  skills from words, the skill starts fresh agents only when other agents are asked for.
- **No go-ahead before `fresh`:** once typed, the word can only mean the fresh run, and the
  notice before starting says what it costs. A question would cost a turn on every run.
- **The frontmatter rule:** it said "only standard fields" because Claude Code's own features do
  nothing in Codex or reach it as plain text. That holds for features in a skill's body, but
  Codex reads only `name`, `description`, and `metadata.short-description` from the frontmatter
  ([0094](0094-pre-approved-commands.md)), and OpenCode and Cursor document
  `disable-model-invocation` too (their skills documentation, read 2026-12-03). The condition
  that no other agent reads the field differently guards agents added later
  ([0073](0073-agents-added-later.md)): GitHub Copilot already reads `allowed-tools` as tool
  names, not as Claude Code's commands.
- Tested with fresh agents on 2026-12-03, with the text revised once and the changed cases rerun:
  [think-it-through tests](../research/think-it-through-tests.md).
- **The Cons step** (added 2026-12-04): an option can lose only because of one con that costs
  little to remove, and an agent comparing options as they were listed, such as in a handoff,
  doesn't ask. In fresh-agent tests
  ([think-it-through tests](../research/think-it-through-tests.md)), it did no harm and made agents
  look for a better version of every option, though in those cases agents without it found the
  same main fixes.
- **More wordings in the table** (added 2026-12-04): an agent told that a change's size never
  counts still counted it, in words the table didn't name, such as "it stays where it is today".
  So the size row names more wordings, and step 3 checks the table in any wording. The rows for
  deferring a design and for picking what's already in use name two other reasons agents give for
  an option.
- **An earlier recommendation as one option** (reworded 2026-12-04): step 1 said to set it aside,
  words the skill and the decisions use elsewhere for a rejected option, so an agent could drop an
  earlier pick that was right. The tests couldn't show it: in each case with an earlier pick, that
  pick was wrong.
- **What relies on a change, and evidence for each claim** (added 2026-12-18): in a real
  session, an agent choosing which of two copies of a function a change should go into moved
  its pick over four rounds, two of them typed runs of this skill, as each new check turned up
  something it had missed. It said how a program that reads the function would behave without
  reading that program, from a test that had made a different change; gave pros and cons with
  nothing behind them; and put off a whole check when only part of it needed the end user's
  OK. The run that ended it was the one where the agent told itself to list everything that
  relies on the function and to back every claim. A fix in another program, right whichever
  copy was picked, also became an option of its own, so the pick seemed to move when the change
  didn't. So the steps search for what relies on each option's change and read it before saying
  what the option does to it; the Assumptions step covers every claim of fact, and says a test
  shows only what it did; the Checked line covers the checked claims the reply rests on, and an
  unchecked one is marked "(assumed)"; only the part of a check that needs the OK waits; and a
  fix right for every option, which leaves each option still needed, is a separate decision. A
  typed run in the same session caught the claim from a different test through step 1, so no
  table row was added for it. In a fresh-agent test
  ([think-it-through tests](../research/think-it-through-tests.md)), it did no harm and agents
  showed its new habits, but agents without it found the same readers of the changed code.
- **`fresh` tests recommendations only** (changed 2026-12-18): it also tested drafts that agents
  follow, such as a rule or a skill, with critics and scenario agents. That was beyond what the
  developer meant the skill for, and none of the developer's sessions checked had used it. The
  two jobs also need opposite things: a recommendation is tested with the end user's own rules
  loaded, since they apply to it, while a draft of something shared needs them left out, since
  the people who use it don't have them. Skills have better-established tests: Anthropic's
  `skill-creator` runs a skill's test cases with and without the skill and grades the results,
  and Claude Code's `claude plugin eval` runs a plugin's own eval cases, three times each by
  default, against a run without the plugin. Dropping drafts took about 370 words out of the
  skill.
- **Who uses the project, and the need for what an option adds** (added 2026-12-19): in a real
  design session in another project, an agent following this skill recommended, three times, a
  way to keep what a test changed: once in a typed run and twice in later replies in the skill's
  format. It had carried a need the end user stated for one file over to a similar folder,
  "matching the settings file", then to a command matching the shape of an earlier choice, and
  it walked a case it made up, someone wanting to keep a setting a test changed, as if it
  happened. Nobody needed it: when the end user asked whether anyone would, the docs of the
  projects that use the one being designed showed none did. Earlier in that session, it counted
  a cost for people who don't use the project, though its README says who does. No step asked who uses a project or whether anyone
  needs what an option adds: the step for the people who use it asks only which option serves
  them better, and the Assumptions step's claims of fact didn't catch a case the agent made up.
  So the Direction step names who uses the project, a step asks for evidence of the need for
  each thing an option adds, a need shown for something else doesn't carry over, and a table row
  names the thoughts that bring one in. In a test
  ([think-it-through tests](../research/think-it-through-tests.md)), the old skill made the same
  miss in a fresh session, and the new one didn't; where only the roadmap showed a need, both
  counted it.
- **What a follow-up adds** (added 2026-12-25): in one design session, the end user ran this skill
  four times. Three times, a question between two runs added a need, an option, or a case, such
  as whether the plan would also save disk space. Each time, the agent changed its plan on the
  spot, and a later run overturned the change: it hadn't looked for what used the space, or tried
  the new part on real cases. Step 5 already said to change the recommendation only for a fact or
  case it had missed, and to redo the whole comparison. In one PC's logs of 147 runs, though, when a
  follow-up changed the recommendation, the agent redid the comparison 3 times out of 17, in
  shorter and longer sessions alike, while all 147 runs gave the skill's fixed opening line and 145
  its Checked and Still unknown lines
  ([think-it-through tests](../research/think-it-through-tests.md)). So step 5 now has a fixed
  opening line of its own, and covers adding to the recommendation as well as changing it. The
  line also shows the end user whether the steps were done.

**Costs:**

- About 2,200 words, read on each command, and only then.
- A `fresh` run starts 2 or 3 agents, roughly 75,000 tokens each, on top of the session's.
- `disable-model-invocation` and `argument-hint` are Claude Code's fields: each agent added later
  needs checking for what it does with them, as 0073 says for every skill.
- claude.ai's upload, the way to use a skill in Cowork and cloud sessions, rejects
  `disable-model-invocation` and `argument-hint`, so an end user who wants the skill there
  uploads a copy without those two lines (Claude Code's skills documentation, read 2026-12-03).

**Options set aside:**

- **Other mode words:**
  - `test`: often the start of a subject in a coding project, and it doesn't say that fresh
    agents do the work.
  - `stress-test`: in published agent skills it means the same agent questioning the user, and
    it's long to type with a hyphen.
  - `fresh-test`: says both, but it's made up and hyphenated, and outside Claude Code no hint
    shows it as it's typed.
  - `audit`: `/handoff audit`'s word for an update and one fresh read, and it doesn't say fresh
    agents do the work.
  - `cold`, `clean`, `panel`, `peers`, `vet`, `challenge`: words people wouldn't reach for, or
    that read as "start over".
- **A separate `/stress-test` skill:** the developer chose one skill.
- **Keeping draft testing in `fresh`** (2026-12-18): it tested what the developer didn't mean the
  skill for. Testing drafts of skills, rules, and other instructions gets a skill of its own
  instead ([0102: A skill for testing drafts](0102-a-skill-for-testing-drafts.md)).
- **A sentence in step 5 sending the agent back to the steps for a new need, option, or case, with
  no fixed line** (2026-12-25): the old step 5 already asked for the same work in plain words, and
  mostly wasn't followed.
- **A second `fresh` word that keeps the end user's rules out of a test** (2026-12-18): only a
  draft of something shared needs that, and `fresh` no longer tests drafts.
- **A go-ahead before each `fresh` run:** only needed while a chat's "think it through fresh"
  could start it, which typed-only rules out.
- **Letting agents start it on their own:** its description would load in every session in both
  agents, and each load costs about 2,500 tokens and a long reply, including on small choices an
  agent picks it for. Its gain, plain words such as "think this through" loading the skill, is
  small next to that cost, since typing the command does the same; and agents starting it
  unasked isn't what it's for.
- **Other names:** `decision-time` doesn't say what the agent does, `pros-and-cons` undersells it,
  and `rethink` suggests the agent already got it wrong.
- **Typed-only through Claude Code's `skillOverrides` setting** (`"user-invocable-only"`), with
  only standard fields in the skill, so it uploads to claude.ai unchanged: setup would add an
  entry for each such skill to every Claude Code folder's `settings.json`, splitting the skill's
  behavior across two places, and the `/` menu would show no hint.
- **Keeping the frontmatter rule:** the description would load in every Claude Code session,
  Claude could start a `fresh` run on its own, and the menu would show no hint.
- **Changing the rule only for dev-home-toolkit's skills:** end users' agents would still refuse
  a typed-only setting for their own skills, for a reason that doesn't hold.
- **The Cons step for only the cons that keep an option from being best:** it would cut the work
  on small decisions, but the developer asked for each con of every option.
- **A line in the Cons step pointing to the workaround paragraph:** the paragraph applies anyway,
  and in the tests the agent with the step called a workaround one and chose the fix.
- **Steps to walk each option through every kind of thing it must handle, and to check an
  assumption whose answer could open a better option:** in the tests, agents without them did
  both.
- **A list of kinds of assumption to check before replying:** the step for what relies on a
  change and the Assumptions step's claims of fact cover them, apart from the need for what an
  option adds, which got past them and has a step of its own (2026-12-19).
- **Cases only from what's shown to happen, with a made-up case unable to decide the pick**
  (2026-12-19): the cases the step names, such as a failure partway or someone changing their
  mind, are ones nothing shows will happen but every option must handle, so an agent reading it
  literally would mark them "(assumed)". It would also take one kind of claim off the path every
  other unchecked claim takes: check it now, or ask whether to settle it first. The step for the
  need covers the made-up cases seen.
- **The table row alone, or the need named among the Assumptions step's examples**
  (2026-12-19): the row comes after the reply has taken shape, and no wording in it catches
  getting a project's users wrong; among the Assumptions step's examples, the need gets no line
  of its own, so the end user can't see it was checked.
- **Table rows for "I saw it in my test" and "this would break X":** step 1 caught the first in
  the real session, and the step for what relies on a change covers the second.
- **Evidence beside every pro and con:** the run that ended the session's back-and-forth backed
  its claims through its Checked line, and marks on unchecked claims alone keep the pros and
  cons readable. A claim that follows from an option's own design has nothing to check.
- **A hook that checks each reply for the Causes, Checked, and Still unknown lines:** a script
  can't tell a decision's question from a go-ahead, such as for a commit.

**Look again if:**

- the agent often asks which was meant after `fresh`, or end users start `fresh` by mistake,
  which would point to `fresh-test`
- Claude Code starts completing what follows a skill's name
- an agent added later reads `disable-model-invocation` or `argument-hint` differently
- a recount of the logs still shows most follow-ups changing a recommendation without "Thinking this
  through again:"
- agents with the Cons step still miss an option that removing a con would have made the best
- agents still give one of the table's reasons in words it doesn't name
- an agent still says how something that relies on a change behaves without reading it, or
  marks so many claims "(assumed)" that they get skimmed
- an agent still lets a need nothing shows decide a pick, or turns down what a project's
  direction needs as unneeded
