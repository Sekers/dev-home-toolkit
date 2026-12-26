# 0041: What a handoff update reviews

**Built:** yes.

**Decision:** before editing, `/handoff update` lists what the session decided, built, changed,
and learned, and what it left unfinished, from the conversation and the commits since the State
line's. For each, it checks that a new session would find it: a decision's reasons in the
project's files, built or not (offering the text when they're missing;
[0092](0092-decision-drafts.md) says where they wait until then), a finding where the project
keeps research, unfinished work with its next step, and a step the session's work leaves for
another environment, in that environment's notes
([0105: What a PC needs before work there](0105-what-a-pc-needs-before-work-there.md)). It fixes
every item the session's work made wrong, and after committing lists each entry with where it went.
[0114: Whose idea an item is](0114-whose-idea-an-item-is.md) says which entries become items: an
agent's own ideas don't, nor do preferences the person shows about how they work. Files the session
left where git ignores them don't go in the handoff either: the update asks what to do with them
([0115: Leftover files](0115-leftover-files.md)).

Each commit since the State line's gets the same check before the State line moves past it, even
one the session doesn't remember making: the update fixes the items it finished or changed,
looking in the project's git history when a commit's subject doesn't say enough or there are more
than the ten `facts.py` lists. After committing, apart from the session's own list, it says which
items each commit changed, in one line for those that changed none. A decision found only in a
commit the session doesn't remember isn't recorded as the session's without asking. Its report
starts by saying whether the end user can start a new session ([0103: What a new session won't
have](0103-what-a-new-session-wont-have.md)), and
[0106](0106-questions-from-an-update-or-audit.md) says how it asks its questions. Changed on
2026-12-05 (commits the session doesn't remember), 2026-12-15 (decisions not built yet),
2026-12-19 (what a new session won't have), 2026-12-21 (steps another environment needs),
2026-12-24 (which entries become items), and 2026-12-25 (leftover files).

**Why:** the update's steps went through the handoff's own sections, so something a session did
that no item mentioned had no step looking for it. Two updates in one session missed the same
three things: a built decision with no entry here, a to-do still describing what that session
had changed, and preferences the person showed. The person found them only by asking. An agent
reading the handoff cold can't find these, since it never saw the session (see
[0042: /handoff audit](0042-handoff-audit.md)).
Across 13 updates measured on one PC from 2026-10-03 to 2026-10-08, an update averaged 7.6 model
calls; the review adds a few thousand tokens and at most one more call, about a tenth.

On 2026-12-05, an update in a session summarized three times was shown three commits from the day
before, one titled "... and leave it as it is", but searched only for the items its remembered work
touched. It moved the State line past them, so later updates no longer listed them, and a bug and
two to-dos stayed open for work already decided. Moving the State line is when a commit drops out
of `newer` ([0007](0007-the-state-lines-commit.md)), so the check comes before it.

**Options set aside:**

- An audit by a second agent on every update: it misses what only the session knows, and adds
  minutes and cost to every update.
- Showing the list for a yes before committing: a second round on every update, though the typed
  command is already the go-ahead.
- No change: the person had to ask what was missing.
- Listing the newer commits for the person to match against the items (2026-12-05): the State line
  still moves past them, so a missed match is lost as before.
- `facts.py` printing the files each newer commit changed: more output on every handoff command
  with newer commits, plain reads included, while the subjects were enough in the case found.

**Look again if:** updates still miss what a session did, such as after a long conversation is
summarized.
