# Research

Two kinds of page, as [Writing the docs](../writing-docs.md) says: subject pages, kept current, for
how an outside program treats dev-home-toolkit, and investigation pages, for tests of its own
designs. A decision links the research it rests on.

## Subjects

| Page | What's in it |
| --- | --- |
| [Agents' permission modes](agent-permission-modes.md) | How Claude Code's and Codex's permission modes, auto mode and "Approve for me" included, treat dev-home-toolkit's pre-approved scripts and `gh issue create`, with a test of an `ask` rule in auto mode. |
| [Claude Code's GitHub issues](claude-code-issues.md) | Why an issue in Claude Code's repository closed as "not planned" may still be a real bug: the scripts that close inactive ones, how often they do, how to use an issue as evidence, and the state of each one dev-home-toolkit relies on. |

## Investigations

| Page | What's in it |
| --- | --- |
| [Skill requirements](skill-requirements.md) | What keeps a skill off a PC: why a missing program can't decide it reliably, the options weighed, and a recommended design, with the words "tool", "agent", and "program". |
| [Pylance comparison](pylance-comparison.md) | Pylance's standard and strict type checking compared on this repo's code, with the data, so it needn't be run again. |
| [claudeMdExcludes for another Claude Code folder](claude-md-excludes.md) | Tests of which `claudeMdExcludes` patterns keep `~\.claude`'s instructions out of another account's sessions on Windows, and which fail. |
| [Long paths on Windows](long-paths-on-windows.md) | Windows' 260-character path limit across every path dev-home-toolkit creates: tests of git, `gh`, Python, PowerShell, `cmd.exe`, Claude Code, and Codex with long paths, with Windows' long-path setting on and off, where each path's length comes from, the cost of checking paths at a sync, and the options for handoff paths and cloning, with what decision 0088 took. |
| [Syncing at session start](syncing-at-session-start.md) | A test of whether a session sees the rules its own start-up hook brings in, and how similar projects keep a second PC current. |
| [Handoff further files](handoff-further-files.md) | How handoffs are read and what a long one costs, tests of five ways to split a handoff into `HANDOFF.md` and further files, and the fresh-agent tests of the skill text that came out of it. |
| [Claude Code's attribution setting](claude-code-attribution.md) | What Claude Code does with `"attribution": false` when it saves another setting: a test of its CLI in two versions, what its VS Code extension and the desktop app do, and what Anthropic's changelog and settings schema say the forms mean. |
| [think-it-through tests](think-it-through-tests.md) | Fresh-agent tests of the `think-it-through` skill's text: the first draft's two critics and six cases with a control, the tests of each later change, and the limits. |
| [Test suite timings](test-suite-timings.md) | Where the tests spend their time, measured on one worker and again with the groups ignored, what setup and starting programs cost on Windows, why neither more workers nor splitting the groups shortens a run on the PC measured, and what does. |
| [Why handoffs grow](handoff-growth.md) | Why handoffs keep records of finished work and earlier checks: one dev-home's handoffs measured, and five causes in the handoff skill's text. |
| [Tests of what an update keeps](handoff-keeping-tests.md) | Fresh agents updating excerpts of two real handoffs under two drafts of the rules, an audit's sweep of the same excerpts, and cold reads of the skill text, with what each found. |
| [Moving work to another PC](moving-work-to-another-pc.md) | Fresh agents reading a handoff as one PC under five wordings, and updates writing and removing the steps a PC needs, and those it may not, under seven more, in Claude Code and Codex, and the git calls that find work a new session elsewhere won't have, with what they flag and cost. |
| [Handoff skill loads](handoff-skill-loads.md) | What each handoff command loads and costs in one PC's Claude Code logs, how updates reread `further-files.md`, and how often an update ran with background work still going, with the method. |
| [Tests of how agents write skill commands](command-form-tests.md) | How to test the paragraph that tells agents how to write a skill command, with the scenarios and the results in Codex. |
| [Tests of the handoff steps file](handoff-steps-file-tests.md) | A fresh agent's read of the handoff skill's update, audit, and issue steps in their own file, and behavior runs in Claude Code and Codex of when agents read the file, reuse a read, and list what a new session won't have, under a fingerprint in the facts and under the skill's stamp. |
| [pre-commit-change-check tests](pre-commit-change-check-tests.md) | What an end user's own requests for a check before a commit found and cost in one PC's Claude Code logs, against `/code-review` and second agents, and tests of the skill's wordings on past changes with known mistakes, up to running the changed code and a second look at the wording. Also what share of all usage the checks took. |
| [Fresh agents' reads and reviews](fresh-read-cases.md) | What fresh agents' reads of a change, bug reviews, and an audit's second agent cost and found in this repo, case by case, as evidence for when to offer one. |
