# 0105: What a PC needs before work there

**Built:** yes.

**Decision:** a step that an environment must take before work goes on there, such as rebuilding a
program after a change made elsewhere, gets its own bullet in that environment's subsection under
Environments, starting `Before work here:`.

- **Reading.** A read there gives each such bullet right after Next up, and no other
  environment's.
- **Writing.** When its session's work, or a commit newer than the handoff's State line, leaves such
  a step for another environment, an update writes the bullet at the end of that environment's
  subsection, for each environment that needs the step or may need it and has a subsection. When the
  environment's notes don't say whether it's needed, the step starts with what to check there. That
  work or commit is the evidence [0008](0008-environment-notes.md) asks for, but only to add these
  bullets and to fix or remove older ones it makes wrong: the update leaves the facts the step will
  change, such as where a program is, as they are until the step is done there.
- **Finishing.** Once the step is done there, or found not needed, on the evidence 0008 asks for, an
  update removes the bullet and corrects the facts the step changed or showed. A finished step's
  bullet stays only when every session there needs the step, such as in a cloud environment made new
  each time.
- **Further files.** When an environment's subsection has moved to a file of its own
  ([0091](0091-further-files.md)), its bullets stay under its heading, whole, after the summary, and
  never go in the file.
- **Several environments.** A step that several need is a bullet in each.
- **A subsection for each.** An update adds the heading of the environment it runs in when it's
  missing, even with nothing under it, unless its name won't last, such as a container's ID.

Decided by the developer on 2026-12-19, and changed on 2026-12-21 (what evidence lets an update
write a step or fix an older one, where the bullet goes, the facts a step changes, which steps
stay, a step that may not be needed, and a subsection for each environment).

**Why:**

- A session on another PC didn't learn what that PC needed first. On 2026-12-19 one PC's worktree
  still needed its development environment rebuilt after `29ee620`, and the step sat in a To do
  item and that PC's own file, while a read summarized Next up and the commit counts and never
  looked at the current environment's subsection. The docs tell end users to start with `/handoff`
  after switching PCs ([0076](0076-a-pc-catching-up.md)), so the read is where the step is seen.
- In the read tests, fresh agents gave the step right after Next up, whole and alone, in 4 of 4 runs
  on Sonnet 5.5 and 4 of 4 in Codex once the instruction sat in the sentence after "Start with Next
  up" and said "and no other environment's". As a bullet among the facts, Sonnet gave it there in
  only 1 of 4.
- In the update tests, the wording built passed all 28 of its runs, 25 on Sonnet 5.5 and 3 in Codex:
  writing a step for another PC, from the session's own work or a newer commit, fixing an older
  step, removing one once done, and keeping one every session needs. In the first 20, its two
  examples said "tool" where they now say "program". Each part of it answers a failure an earlier
  wording had there, or a gap a fresh agent's read found. The methods and results of both tests are
  on [Moving work to another PC](../research/moving-work-to-another-pc.md).
- In the environment's own subsection: the update there that finishes a step removes only that
  environment's bullet, so two environments finishing their parts don't edit the same lines, which a
  sync can't merge (it undoes the merge and asks the end user, `internal/shared/sync.py`); the step
  sits beside the facts it relies on; and a cloud environment's standing first steps stay there for
  good. Rule 6 already puts one environment's facts there.
- The evidence: rule 6 lets a session edit another environment's subsection only with evidence
  about it, and says never to infer one environment's state from another, so without the clause an
  update could hold back another PC's step. It covers newer commits because the update moves the
  State line past them, so no later update would look at them for a step. It covers older steps
  because one that a change made wrong, such as by moving the script it runs, sends that PC to a
  command that fails. Without its limit to these bullets, 3 of 8 Sonnet updates also wrote that the
  other PC's development environment had already moved.
- A step that may not be needed: "for each environment that needs it" alone, read literally, has an
  update that can't tell write nothing, so the other PC never learns of the step. A check costs that
  PC a moment, and guesses at nothing, as 0008 asks. In five test cases, one run each, updates
  wrote another PC a check only where its notes didn't say, and removed one found not needed (the
  research page above).
- A subsection for each: a step needs one, and facts of its own alone gave an environment one, so an
  ordinary PC could never be left a step. Of 22 handoffs in one dev-home on 2026-12-21, one had no
  subsection at all. Another 12 had only one, and no commit that names its PC showed work on them
  from a second PC. So that end user hasn't missed a step this way, but someone whose PCs have
  nothing to note would miss every one.

**Costs:** 52 words in the part of the handoff skill every command reads, and 258 in the update
steps. Some subsections are only a heading. A step several environments need is written once for
each. A read syncs, and installs any dev-home-toolkit update, before it reads the handoff, so a
bullet can't warn about a step needed before that sync, such as one an update of dev-home-toolkit
itself needs; before 1.0.0 those stay hand steps.

**Options set aside:**

- Every step written as a check: longer steps where the need is certain, and rule 4 already has a
  session verify a fact before acting on it.
- Asking the end user whether the other environment needs a step: a question on every such update,
  and they may not know either.
- An update telling the end user about a step for an environment with no subsection: it would come
  up in every handoff worked on from one PC, and be lost with the chat.
- A subsection for any other PC: nobody can tell when its steps are done, and every read would have
  to give them.
- Finding other PCs from dev-home's commits, which name the PC: another git call on every update,
  and all it adds is a PC with no subsection that hasn't updated since this was built.
- `facts.py` printing the steps as fact lines: code and tests, and an opening the update must write
  exactly, for no gain in the read tests, where it matched the skill text on Sonnet (4 of 4).
- A Needed section under Next up, each need numbered and naming the To do items that need it (the
  developer's idea): the read gave it as well on Sonnet (4 of 4), but it adds a section to the
  template, the layout list, the docs, and every end user's handoff, needs an exception to rule 6,
  and its links must be kept current by updates, with no case showing a session missing a to-do's
  prerequisite. Without the links it still adds the section, and environments finishing their
  parts edit one item.
- To do items starting `Before work on <environment>:`, naming each: the read gave them as well on
  Sonnet (4 of 4), and one item covers several environments, but environments finishing their parts
  edit the same item, a step with different details per environment needs rewriting as each
  finishes, and a cloud environment's standing steps would sit in To do as work that never ends.
- A `Before work here` subheading in each subsection: it changes the read's tested sentence, and
  adds a heading for what is usually one line.
- An update offering the steps as a Next up line: a question on every update while a step waits,
  and one environment's steps in Next up when work goes on elsewhere.
- A read giving the environment's whole subsection: standing facts the agent needs, but the end user
  doesn't, on every read.
- No change: the end user relays each step on every switch.
- Rule 6 naming the session's own work as evidence: about 10 words in the part every command reads,
  for a clause only updates use, and rule 6 and 0008 would need changing together.
- The update steps' earlier wordings (2026-12-21): calling the step "an item" let an update fold it
  into the subsection's summary or copy it into the environment's file; removing it once it "won't
  be needed again" made one update keep a finished step; saying nothing about the facts a step
  changes left the old ones in the environment's file; and naming only this session's work, as
  evidence only for the new bullet, told an update to leave out a newer commit's step and to leave
  an outdated older one alone (from a fresh agent's read, not a run).
- The last of those wordings cut by 22 words: it left unclear whose file and whose subsection it
  meant, and the saving was about 0.4% of the update steps.

**Look again if:** reads miss these steps or give them late, updates don't write or remove them,
steps with the same text for several environments become common, or a session misses a to-do's
prerequisite.
