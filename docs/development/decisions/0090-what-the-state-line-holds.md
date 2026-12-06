# 0090: What the State line holds

**Built:** yes.

**Decision:** a handoff's State line is one line: the date of the last `/handoff update` and the
commit it brought the handoff up to date with. Work not pushed yet goes in Work in progress, which
says what's done in a few words rather than commit by commit. The latest result of each kind of
check goes in a section of its own, Check results, right after Next up: one bullet per kind,
starting with the kind's name, with the result, where it ran when that matters, its date, and its
commit, or `uncommitted, on <commit>`.

- **A kind** is one check against one target, which is what the code runs on or beside, such as
  CI, an operating system, or another program. Another branch, setting, part of the check, or
  version of the target is the same kind, unless the project supports both versions.
- **A run of part of the check,** such as of what changed since the last run, or on another
  branch, never replaces a full run's result: it updates what the bullet says is covered.
- **A run made once to show a change works,** such as a test failing on a broken copy of the code,
  or a fix tried once, adds no bullet and replaces none, and an update converting an old State
  line drops such runs. A check of how another program handles the project, such as an agent
  product running its commands, is a kind when a later session would rely on its result, or run
  it again after that program or the project's use of it changes. One bullet holds one kind.
- A kind the project stops running is removed. Results go there even when they ran in one
  environment, and a failure's work goes in Bugs or Work in progress.

Each update sets the State line's date and commit, updates the bullet of each kind its session
ran, keeps the others, and adds one for a new kind. Decided by the developer on 2026-11-04, and
changed on 2026-12-05 (Check results, and what a kind is).

**Why:**

- The skill said to set the line "to what you actually checked this session; if you checked
  nothing, leave it", and to keep what's still true word for word. A session that runs only some
  checks can't follow the first without losing the other checks' latest results, and an earlier
  result stays a true sentence, so updates kept each earlier result and added their own, along
  with what each session did. In one handoff on 2026-11-04, the State line had grown to 1,345
  words, and a Work in progress item listing every commit to 931, of the handoff's 26,509, all
  read on every handoff command.
- The commit an update brought the handoff up to date with is the one `facts.py` needs
  ([0007: The State line's commit](0007-the-state-lines-commit.md)). With only the last check's
  commit, a session that commits without running a check leaves the next read warning that the
  handoff may not reflect a commit that it does.
- Each result has its own date because the line's date moves past the results it keeps.
- By 2026-12-05 three State lines had passed 1,000 words (4,181, 2,850, and 1,558): nothing
  bounded a kind, so each other PC, setting, stress run, or check on a broken copy counted as a
  kind of its own ([research](../research/handoff-growth.md)). A target bounds the kinds, and a
  check against another target stays a kind of its own: a draft that counted another environment
  as the same kind dropped a CI result and builds beside other programs in both tests of it
  ([tests](../research/handoff-keeping-tests.md)).
- A bullet per kind, starting with its name, makes replacing the same kind a lookup, and a second
  bullet for one kind, or one running past a line, stands out. GitHub's status checks show one
  latest result per named check in the same way.
- A section of its own keeps the State line one line, so the handoff skill's references to "the
  State as of line" stay true, and keeps Next up the first thing a session reads, as the skill
  intends.

**Tested** on 2026-11-04 with fresh agents on Sonnet 5.5, at Claude Code's default effort. Each
read only the skill's passages about the handoff's content, a made-up handoff whose State line had
grown into a log, and four sessions in a row (the tests pass, a docs-only commit, a run on a
staging server, a failing test), and gave the State line and the changed items after each update:

- The old wording: the agent replaced the whole line each session, losing the staging run's
  result and a release zip's SHA-256 that nothing else held, and added each commit to Work in
  progress.
- A draft without the update's commit: the line stayed short, but after the docs-only session
  `facts.py` would have reported a newer commit that the handoff reflected. A later draft without
  the change to Work in progress: its commit list grew again.
- The final wording: the line held the update's commit and three results throughout, `facts.py`
  would have reported no newer commit after each session, and Work in progress kept a one-line
  summary of what's done.

On 2026-12-05, the rules for kinds and Check results were tested with the rest of
[0096: What a handoff keeps](0096-what-a-handoff-keeps.md)
([tests](../research/handoff-keeping-tests.md)). The first real update under them that day
carried an old State line's one-off checks into Check results and put several kinds in one
bullet: the conversion said only to keep each kind's latest, and the only example of a one-off
was a broken copy of the code. So the wording names a fix or new feature tried once too, the
conversion drops such runs, and one bullet holds one kind. The first audit then called checks of
how agent products handle the project one-offs too, so the wording says when such a check is a
kind.

**Costs:** a section in every handoff, empty where a project runs no checks. The words the skill
gained are counted in [0096](0096-what-a-handoff-keeps.md).

**Options set aside:**

- Replacing the whole line with each session's checks, as the old wording read literally: it
  loses the latest results of the checks that didn't run.
- Leaving the line alone when a session runs no check: the next read warns about commits the
  handoff reflects.
- Dropping a result once the code has changed after it: most results would go at the next commit,
  and a result's commit already shows how old it is.
- Results as bullets under the State line (2026-12-05): Next up would sit below them, and "the
  State line" would mean a block.
- The rules for kinds alone, with the results in one paragraph: a second result for a kind
  doesn't stand out.
- A word limit for each result: agents squeeze needed text out to fit a number, as
  [0091](0091-further-files.md)'s tests showed.
- Counting a check in another environment as the same kind: CI results and builds beside other
  programs were lost in the tests.

**Look again if:** State lines or Check results grow again, bullets for one kind multiply under
different names, or updates drop a result a later session needed.
