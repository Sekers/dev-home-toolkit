# 0092: Decision drafts

**Built:** yes.

**Decision:** a design goes into the project's own files as soon as it's decided, built or not,
where the project's AGENTS.md says decisions go, marked not built yet as that project's format
does, such as dev-home-toolkit's `not yet` or `yes, except: <what isn't built yet>`. An update
offers its exact text, and edits the project only after a yes; committing follows the project's
own rules. Wording the end user approved goes into its file then too, unless there it would take
effect or read as built at once: such wording waits, word for word, in the design's To do item.

Until a design is in the project, its reasons and the options set aside stay in the handoff. In a
project whose AGENTS.md says where it records its decisions, they go into a further file beside the
handoff ([0091: Further files](0091-further-files.md)), whatever its length, written in that
project's decision format, so it can move there with only its number to add, followed by any notes
the work needs, such as approved wording, under a line saying they aren't part of the decision. A
decision is in the project once its file is on the project's default branch, as the checkout an
update runs in last fetched it. The draft names that file in a `Project file:` line on the end
user's yes, and the branch in a `Default branch:` line where they name one, and the decisions topic
of `facts.py`, which every handoff command's start-up runs, tells. The To do item records only the
end user's answers: none yet, which means an offer is open; their no; their yes; where they say it's
waiting, such as a pull request; or a plan they asked to keep out for now. Each update offers it
unless the item records a no, a plan kept out for now, or where it waits; once it's built, the item
says so in place of those answers, and the offers start again:

- On a yes, the project is edited, the yes is recorded, and getting the file onto the default branch
  is asked for at once, by the project's own rules and the end user's. An update in a checkout that
  has the file, uncommitted or on another branch, asks for that again; one whose checkout lacks it
  asks whether it's waiting somewhere before writing it again. Once an update finds it on the
  default branch, the draft is deleted, and the item is removed if the design is built, or else
  kept, with the draft's notes, naming the decision's file in the project.
- On a no before it's built, its item says so. On a no once it's built, the draft stays, and its
  item moves to Private notes, starting with the design's title, saying it's built and the end user
  chose to keep its decision out of the project, with any issue link after "See also:", so the
  closed issue doesn't bring the offer back.
- With no answer, nothing changes, and the next update asks again.

Each of these questions says that any change the answer makes to the handoff will be committed and
pushed, and each is committed.

A decision not to build never gets a draft: its reasons wait in Private notes
([0096](0096-what-a-handoff-keeps.md)). An item filed as a GitHub issue keeps its draft whole, and
when that issue closes as completed, the item stays, saying the design is built, until the offer
is answered. Reasons that must stay private go into the handoff, not the project. Decided by the
developer on 2026-11-07, changed on 2026-12-15 (into the project when decided, not when built).

**Why:**

- A design in the project as soon as it's decided keeps the project's records current. While
  designs waited beside the handoff until built, the project showed designs the developer had
  replaced, such as 0012's markers and copy script and 0094's hand-written Codex rules, to every
  agent and developer reading it, with nothing saying they'd been replaced.
- The decision format already holds designs not built yet: [0081](0081-writing-decisions.md) gave
  the Built line `not yet` and `yes, except:` because decisions recorded changes decided but not
  built. And the operating rules say lasting decisions go in the project's own files.
- The approval round the drafts avoided was paid anyway: it came at build time, as the offer to
  move the draft, and a design discussion approves the text as it goes.
- Drafts beside the handoff skipped the docs tests every decision gets, and every audit's second
  agent read them: on 2026-12-15, seven drafts in one handoff held about 13,000 words.
- Written once, in its final form: a draft beside the handoff still moves with only its number to
  add.
- The exceptions keep what the drafts were for: a plan the end user wants kept out for now,
  private reasons, and projects with no place for decisions.
- The test reads the project itself, on the branch every checkout and PC shares, and the item
  records only the end user's answers, which stay true. Notes about the state of an uncommitted
  change, tried first, went stale across checkouts and PCs: committed or not, on which branch,
  pushed or not. Recording where the end user says a decision waits asks them once per wait, not
  once per update.

**Costs:** a plan is public before it's built unless the end user keeps it out, and each change to a
decided design is a project commit the end user approves. A decision on a branch other than the
default one isn't in the project until it's merged, so its draft stays until then, and until it's
there each update asks about it, unless the end user has said where it waits. An update on a PC that
hasn't fetched recently may offer again. Every handoff command reads the files beside the handoff
for `Project file:` lines, about 17 milliseconds with 71 of them, and while a draft has one, asks
git once more, about 0.1 to 0.2 seconds. With the change to [0096](0096-what-a-handoff-keeps.md)
made with it, 278 more words in the handoff skill's `SKILL.md`, read on every handoff command, and
473 more in its `further-files.md`.

**Options set aside:**

- Drafts beside the handoff until built, as decided on 2026-11-07: see Why.
- Only designs that change a decision already in the project going in at once: designs built
  together would be split between the project and the handoff, and the drafts' other costs stay.
- A branch holding the decision until the build: the main branch keeps showing a replaced design
  until the merge, and designs built one after another need branches stacked on each other. The
  Built line already says what's built.
- Keeping the design in the handoff's own words until built, as before 2026-11-07: it gets written
  twice.
- Deleting the draft on a yes, with Work in progress naming an uncommitted project change: a
  change discarded, or never pushed from its PC, loses the reasons, and agents can't read a
  deleted draft back from dev-home's history.
- Keeping the draft after a yes until the project's git history has the decision, checked from
  any PC: no update can tell a change waiting on another PC from one discarded, so the draft could
  wait for good.
- Keeping the draft as a backup until the design is built: two copies of the decision for as long
  as the build waits, and every audit reads both.
- Tracking a yes whose commit waits, with the item naming the environment and folder that hold the
  change: a removed checkout leaves the item waiting for good, the note is a fact about one PC,
  which the skill's rule 6 puts elsewhere, and testing whether the decision is in a checkout's
  history needs rules of its own.
- Counting a decision as in the project once it's committed, or committed and pushed: a commit on a
  worktree's or feature branch, or one not yet merged, leaves other checkouts and PCs pointing to a
  file they don't have.
- Asking about a waiting decision at every update: the same question again each time while a pull
  request waits.
- Offering only when a design is decided, when it's built, or when the end user asks: an ignored
  offer leaves the decision out of the project until it's built.
- The agent running git for the check itself: no skill pre-approves git, so Claude Code would ask
  permission at every update with a draft.
- Pre-approving the git commands for it: the fallbacks for the default branch would stay in steps
  agents applied wrongly in tests, where `facts.py` can test them as code.
- A script of its own, run at an update like `issue_status.py`: a new script, its pre-approvals, a
  rule in Codex's command rules, and another process per update, where `facts.py` already runs in
  every command's start-up.

**Look again if:** commits for decided designs become a burden during design discussions, or a
project's decision format can't mark a decision not built yet.
