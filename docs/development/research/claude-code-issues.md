# Claude Code's GitHub issues

How issues in [anthropics/claude-code](https://github.com/anthropics/claude-code/issues) get closed,
and what a closed one does and doesn't tell you. Decisions and research here rest on some of those
issues. Check again when the scripts below change.

## Using an issue as evidence

- **"Closed as not planned" doesn't mean Anthropic decided against a fix.** A bot gives that reason
  to every issue it closes for inactivity. Look at who closed the issue, and read the comments just
  before that.
- **Closed doesn't mean fixed.** Look for the fix in the changelog, or test the current version.
- **Read the whole thread before citing it.** The reporter may have found another cause since, as
  in [#68318](https://github.com/anthropics/claude-code/issues/68318), whose title blames folder
  links and whose last comment by a person says they aren't the cause.
- **Follow a duplicate to its original, and check that one too.** It may have been closed for
  inactivity since.
- **Search closed issues as well as open ones.** A bug that's still there may have only closed
  reports.
- **Of the labels, only `reproduced` says a bug is confirmed:** its description is "Bug reproduced
  by maintainers on a released build". `has repro` means only that the report gives steps, and an
  automated triage run adds it and `bug`.
- **To keep an issue open,** comment on it at least every 14 days, or get it to 10 thumbs up.

## How issues get closed

**From source** (the repository's
[`issue-lifecycle.ts`](https://github.com/anthropics/claude-code/blob/main/scripts/issue-lifecycle.ts),
[`sweep.ts`](https://github.com/anthropics/claude-code/blob/main/scripts/sweep.ts),
[`auto-close-duplicates.ts`](https://github.com/anthropics/claude-code/blob/main/scripts/auto-close-duplicates.ts),
[`lock-closed-issues.yml`](https://github.com/anthropics/claude-code/blob/main/.github/workflows/lock-closed-issues.yml),
and
[`triage-issue.md`](https://github.com/anthropics/claude-code/blob/main/.claude/commands/triage-issue.md),
at `ff48a07`, read 2026-12-24)

- Twice a day, a script labels open issues with no activity for 14 days `stale`, up to 100 each
  time. It then closes each one whose label has run out with no comment from a person since, always
  as "not planned":

  | Label | Closed after |
  | --- | --- |
  | `invalid` | 3 days |
  | `needs-repro`, `needs-info` | 7 days |
  | `stale`, `autoclose` | 14 days |

- An issue with 10 or more thumbs up is never labeled `stale` or closed this way, and one assigned
  to someone is never labeled `stale`.
- Since 2026-11-27
  ([#112436](https://github.com/anthropics/claude-code/pull/112436)), an issue labeled `has repro`,
  `reproduced`, `data-loss`, or `high-priority` is never labeled or closed as `stale` either.
  Before that, those labels didn't help.
- Another script closes an issue as a duplicate 3 days after a bot's comment names a possible
  duplicate, unless someone comments after it or the reporter gives that comment a thumbs down.
- A closed issue is locked once it has had no activity for at least 7 days. After that, the public
  can't comment there that the bug is still present.

**From an Anthropic reply** on
[#87647](https://github.com/anthropics/claude-code/issues/87647), an open report that this closes
reproducible bugs (2026-12-04): "If an issue was closed as inactive and still happens on the latest
version, please open a new one and link the old one."

## How often

**Measured** (2026-12-24, GitHub issue searches in that repository)

| Closed issues labeled `bug` | Count | Share |
| --- | --- | --- |
| As not planned | 39,380 | 73% |
| As completed | 11,000 | 20% |
| As duplicates | 3,432 | 6% |

- Of those closed as not planned, 28,172 are labeled `stale`: 52% of all closed bug reports. 7,591
  of them are also labeled `has repro`, and 128 `reproduced`, so Anthropic had confirmed the bug.
- Since 2026-11-28, 5,578 bug reports labeled `stale` were closed as not planned, none of them
  labeled `has repro`.
- In 200 of the reports labeled both `stale` and `has repro`, 50 from each of four weeks (from
  March 1, May 1, July 1, and September 1), none had a comment from an account that could be
  recognized as Anthropic's, and 128 had no comment from any person.

To count again, search for
`repo:anthropics/claude-code is:issue is:closed label:bug label:stale reason:"not planned"`.

**Limits:** the 200 were the first the search returned, not a random sample. An Anthropic account
was recognized by GitHub's member, owner, or collaborator mark, or a name ending in `-ant`, so
others were missed. How many of the other closed reports describe real bugs isn't known, nor how
many bugs were fixed without anyone updating the report.

## The issues dev-home-toolkit relies on

**Measured** (2026-12-24)

| Issue | Where it's used | State |
| --- | --- | --- |
| [#79233](https://github.com/anthropics/claude-code/issues/79233) | [0074](../decisions/0074-instructions-in-other-claude-code-folders.md), [its tests](claude-md-excludes.md), and [What setup changes on your PC](../../reference/setup-changes.md) | Open, labeled `reproduced` |
| [#80580](https://github.com/anthropics/claude-code/issues/80580) | [0074](../decisions/0074-instructions-in-other-claude-code-folders.md) | Open, labeled `reproduced` |
| [#80791](https://github.com/anthropics/claude-code/issues/80791) | [0074](../decisions/0074-instructions-in-other-claude-code-folders.md) | Closed for inactivity on 2026-10-21, though labeled `reproduced`, so the close doesn't show that the bug is gone |
| [#88113](https://github.com/anthropics/claude-code/issues/88113) | [Claude Code's attribution setting](claude-code-attribution.md) | Open |
| [#91935](https://github.com/anthropics/claude-code/issues/91935) | [Long paths on Windows](long-paths-on-windows.md) | Closed for inactivity on 2026-12-08 |
| [#98009](https://github.com/anthropics/claude-code/issues/98009) | [Long paths on Windows](long-paths-on-windows.md) | Open |
