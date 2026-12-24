# 0113: Wording a skill's state

**Built:** yes.

**Decision:** a skill's state, the words saying whether it's added to the agents on this PC, and if
not, why ([0057: Requirements](0057-requirements.md)), has one form everywhere it's shown.

- The state is one or more parts, joined by semicolons. Each part is `<outcome>: <reason>`, where
  the outcome is "added", "not added", or "not supported", in that order. The reason is left out
  where the rest of the state makes it clear.
- When every agent set up on the PC comes to the same outcome, no agent is named: "added to your
  agents", "not added: you said no", "not supported: works only on macOS". When they differ, each
  part names its agents: "added to Claude Code; not supported in Codex". Agents are named too when
  the skill works in none of them: "not supported in Codex: works only in Claude Code".
- An agent's part says whether that agent has the skill, whichever of the skills folders it reads
  the skill is in. A skill that works in an agent, but is left out because an agent it doesn't
  work in reads the same skills folder, is "not added": "not added to Claude Code: its skills
  folder is shared with Codex; not supported in Codex".
- A Claude Code folder or Codex home is named only when two of the same agent's come to different
  outcomes: "added to Claude Code in C:\Users\you\.claude-work; not added to Claude Code in
  C:\Users\you\.claude: its skills folder is shared with Codex; not supported in Codex".
- After a yes, the settings menu and the lists setup prints
  ([0026: setup.py --configure](0026-setup-py-configure.md)) leave out the part saying where the
  skill is added: "yes (the default), but not supported in Codex".
- A `REMOVED` line about a skill's link isn't a state. It says why in the form the other lines
  about a removed link use, "which ...": "Link to the skill 'tidy', which isn't supported in Codex,
  and Codex reads this folder too".
- One state has another form: "left as it is: its dev-home-skill.json can't be read", since setup
  doesn't know what that skill supports.
- Setup's plan for a skill holds its outcome beside its state, and code goes by the outcome, never
  by the state's words.

Decided by the developer on 2026-12-24.

**Why:**

- Until then, one phrase covered every agent, with one reason: "added to your agents in Claude
  Code, not in Codex: works only in Claude Code". Where Claude Code and Codex shared a skills
  folder, all it said was "not added: works only in Claude Code", which doesn't say why Claude Code
  hasn't got the skill. With a second Claude Code folder that wasn't shared, it named Claude Code
  as both having the skill and not.
- Setup plans by skills folder, while a person thinks of each agent. Gemini CLI and Cursor, which
  could be added later ([0073: Agents added later](0073-agents-added-later.md)), read
  `~/.agents/skills` as well as a folder of their own (their docs, read 2026-12-03). With either
  one, that folder is shared with no link, and a part for each skills folder would say "not added"
  of an agent that has the skill from its other folder.
- After a yes, "but added to Claude Code" reads as if being added were the problem.
- "Not supported" fits an agent for the reason
  [0057: Requirements](0057-requirements.md) gives for an operating system: it reads as a known
  limit rather than a failure.

Saying what isn't supported is common practice; a part for each outcome, naming its agents, is
dev-home-toolkit's own design.

**Costs:** for a shared skills folder, the state is longer than the reason alone was.

**Options set aside:**

- The old form with a longer reason, "works only in Claude Code, and Codex reads the same skills
  folder": the reader still has to work out why that matters, and with a second Claude Code folder
  the state still contradicts itself.
- The agent first, "Claude Code: added; Codex: not supported": shorter, but a colon would mean two
  things, since "not supported: works only on macOS" puts the outcome first, and "yes, but Codex:
  not supported" reads badly in the menu.
- The `REMOVED` lines in the state's form, "Link to the skill 'tidy' (not added: you said no)":
  they'd differ from "Link for Codex, which you said no to".
- Adding the skill to the shared folder, and turning it off in the agent it doesn't work in:
  dev-home-toolkit never writes the agents' own switches
  ([0035: Skills per PC](0035-skills-per-pc.md)).

**Look again if:** built-in rules are built. [0067: Built-in rules](0067-built-in-rules.md)
suggests marking a rule for another operating system as "Windows only", where this form gives "not
supported: works only on Windows".
