# 0112: Text that differs between agents

**Built:** yes, except: a line a person reads at a console still writes every skill command with
`/`.

**Decision:** each of dev-home-toolkit's skills has one text, which every agent reads. What differs
between agents is handled in four ways, the first that fits:

1. **By what an agent can do, not by its name,** such as "in the background where your agent
   product allows it", wherever an agent can tell for itself.
2. **Skill commands are written with `/`,** as in `/handoff next`. Each skill that names one holds
   `{{COMMAND_FORMS}}` as a paragraph of its own. Setup fills it in for the agents set up on that
   PC that write commands another way, and leaves it out when there are none. For Codex it reads:
   "In Codex, skill commands start with `$`: `/handoff next` is `$handoff next`. Tell the user that
   form, even where the words to say, or a line you pass on, have `/`. In files, keep `/`." Each
   agent's form is in the table of agents ([0100: Kind first](0100-kind-first.md)).
3. **A short difference is labeled where it applies,** such as "In Codex, request escalation for
   it."
4. **Longer steps that only one agent needs go in a Markdown file of their own** in the skill's
   folder. The step that needs them tells that agent to read it, so no other agent does.

What an agent product already tells its own model is left out, since every agent would read it.

A skill's description names every supported agent's form, such as "/handoff or $handoff", since
agents read it to decide whether to load the skill. A line a person reads at a console names the
forms of the agents set up on that PC.

Decided by the developer on 2026-12-24, and changed on 2026-12-28 (what's left out). It replaces a
copy of each skill for each agent, decided on 2026-10-23 and never built.

**Why:**

- **What the copies were for.** A copy per agent was chosen on 2026-10-23, when 3 to 5% of each
  skill was text for the other agent. It was put on hold on 2026-11-30, once trimming had left
  about 1%, and taken up again on 2026-12-01, because the commands the skills gave were wrong in
  Codex and the other choice was to reword each by hand. Telling each agent how to write a command
  wasn't among the options recorded, and hadn't been tested.
- **The problem was real, and a paragraph fixes it.** Codex runs a skill only as `$name`, and
  answers `/name` with "Unrecognized command". The skills noted that as "(`$handoff` in Codex)",
  and Codex still told the user the wrong command 12 times out of 12 (3 runs on 2026-12-24, Codex
  0.180.0-alpha.5.1 through `codex exec`). With an earlier, longer paragraph, it was right 142
  times out of 142, in 33 runs: at low effort, after 10,000 words of other reading, and from a
  summary of the session.
- **The copies wouldn't have fixed it everywhere.** A skills folder holds one copy, so agents that
  share a folder, as Codex, Copilot, Cursor, and Gemini CLI can, would have read one text with every
  form labeled. Codex gave the user both forms from such a text, in 4 runs out of 4.
- **It holds as agents are added.** Claude Code, Copilot, Cursor, and Antigravity take `/`, Codex
  `$`, and OpenCode `@`, and Gemini CLI has no typed form (their docs, read 2026-12-24). A paragraph
  for six agents was right in all 11 runs in Codex and all 4 in Claude Code, and each agent adds
  about 10 to 15 tokens to it. Copilot, Cursor, and Antigravity can already read the skills in
  `~/.agents/skills`, and one text suits them before dev-home-toolkit supports them. A copy written
  for Codex wouldn't.
- **Few differences are left, and few are likely.** Sentences that name an agent are 2.8% of the
  skills' words, down from 3.8% on 2026-10-10. In five public projects with 15 to 98 skills each,
  lines that name an agent hold 0% to 1.5% of the words. gstack and spec-kit do build a version for
  each agent, but only 3 of gstack's 14 need any words changed, half of them about starting
  subagents (counted 2026-12-24).
- **Codex needs no telling that the skills' commands run outside its sandbox,** as three skills said
  until 2026-12-28. Its own instructions say that a command an `allow` rule matches does, and list
  those rules whenever it may ask the end user
  ([its source](https://github.com/openai/codex/blob/main/codex-rs/prompts/templates/permissions/approval_policy/on_request.md),
  read 2026-12-28). It ran the commands outside the sandbox on 2026-11-18 and 2026-11-19, before the
  skills said so ([0094](0094-pre-approved-commands.md)), and again once they no longer did: in a
  real session on 2026-12-28, `$handoff` pulled commits from a private dev-home and asked for no
  approval.
- **Agents leave each other's files alone.** Told to read a file only Codex needs, Codex read and
  followed it in 3 runs out of 3, and Claude Code skipped it in 4 out of 4.
- **The wording** was chosen by tests on Claude Haiku told it was Codex. Without "In files, keep
  `/`", it also changed the commands inside the handoff, which every agent shares, in 5 runs out of
  5. A line passed on from a script was the one missed most, so the paragraph names it. In Codex,
  the chosen wording was right in 6 runs out of 6: all 15 commands in messages and in a table of
  the skills began with `$`, one of them in a line passed on in each of 3 runs, and all 4 in the
  handoff's own text kept `/` (2026-12-28, 0.180.0-alpha.5.1 through `codex exec`, low effort).

**Costs:**

- Getting a command right depends on the agent following the paragraph.
- The paragraph is 35 words on each load of the four skills that name a command, on a PC where Codex
  is set up. Each agent also reads the short lines labeled for the others.
- Setting up Codex, or removing it, changes those skills' stamps, so open sessions load them again.

**Options set aside:**

- **A copy of each skill for each agent.** Its best points: an agent with its own copy can't pick
  the wrong form, a skill could differ all the way through, and end users would have had a format
  for agent-specific text in their own skills. But setup would build and track a copy per skills
  folder on every PC, each change to a skill would be reviewed once per agent, and shared folders
  would still need the paragraph. No skill differs that much, and end users can do what the four
  ways above do. Moving to copies later stays possible: every command is written one way, so a
  script can find them all.
- **One text that shows every form, labeled by agent:** the user gets every form (above).
- **A `SKILL.md` that only points each agent to a file of its own:** measured on 2026-12-02, the
  extra turn on every command cost Claude Code about 60% more.
- **Wording that names no form,** such as "the handoff skill's next command": it gives the user
  nothing to type.
- **Scripts that print the right form themselves:** they can't tell which agent runs them. Codex
  documents no variable that says so, and Claude Code sets its own in its editors' terminals too, so
  a person there looks like an agent (read 2026-12-02). Saying it in every command would add about
  26 words across three skills.
- **The paragraph in Codex's own rules file:** every Codex session would pay for it, with or without
  a skill, and each skill should stand on its own.
- **Other wordings of the paragraph:** a longer one, of 49 words, and a shorter one, of 23, both
  changed the commands in the handoff file.

**Look again if:** an agent uses the wrong form despite the paragraph; a skill has to differ all the
way through for one agent; agents that share a folder come to read one frontmatter field
differently, such as `allowed-tools`; or the Agent Skills standard gains a way to give agents
different text.
