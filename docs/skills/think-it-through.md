# Think it through

These make your agent think a decision through properly before recommending: how to fix a
problem, which design to choose, or which way to go. With `fresh`, agents that have none of your
conversation test the recommendation. The exact steps agents follow are in the skill itself:
[`SKILL.md`](../../templates/skills/think-it-through/built/SKILL.md).

| Command | What it does |
| --- | --- |
| `/think-it-through` | Thinks the decision at hand through from scratch, weighing any earlier recommendation as one option among the others, and ends with one question for you. |
| `/think-it-through <what>` | The same, for what you name. |
| `/think-it-through fresh` | Has fresh agents test the recommendation at hand. |
| `/think-it-through fresh <what>` | The same, for what you name. |

In Codex, type `$think-it-through` in place of `/think-it-through`.

- **It runs only when you type it.** In Claude Code and Codex, agents never start it on their
  own, so it costs nothing in sessions that don't use it. It works in any project, and doesn't
  touch your dev-home.
- **Cowork and cloud sessions** don't read the skills on your PC. To use this one there, enable it
  for your claude.ai account from a copy without its `disable-model-invocation` and
  `argument-hint` lines, since claude.ai's upload rejects them.
- **What you get back:** a line or two for each step the agent worked through, such as the
  problem's causes, earlier decisions it rests on, where the project is going and who uses it,
  the options, what relies on what each option changes, who would use what each option adds, the
  cases each was walked through, how each option's cons could be removed or reduced, and the
  assumptions it checked. Then each option's gains and costs, with "(assumed)" after any claim it
  hasn't checked, its recommendation and how close the call is, what it checked, what's still
  unknown, and what would make the decision worth a fresh look. It ends with one question.
- **What it guards against:** a fix chosen because it's small, an option ruled out for a con that
  could have been removed, a decision kept only because it was made, a design for today alone, a
  workaround in place of getting a bug fixed, a recommendation defended rather than corrected, a
  claim about code or a program the agent hasn't read, a test of something else taken as evidence,
  a check put off whole when only part of it needs your OK, an option added because someone
  might want it or to match an earlier choice, with nothing to show anyone needs it, and a fix
  that's right for every option dressed up as an option of its own.
- **When you reply with a question or something new,** the agent answers, and changes its
  recommendation, or adds to it, only for something it missed, such as a need, an option, or a "what
  if". It then starts with "Thinking this through again:", says what it missed, and goes through the
  steps for it first, so you don't have to type the command again. A change without that line was
  made on the spot: ask it to think it through.
- **`fresh` costs more.** 2 or 3 agents each look at the recommendation from one angle, without
  the first agent's options or pick. Before starting, the agent writes down what would change
  its pick, and tells you how many agents it's starting, about how long they'll take (often 10
  to 20 minutes), and how many tokens they'll use on top of your session's: roughly 75,000 each.
  Then it starts them: typing `fresh` is your go-ahead. In Claude Code you can keep working
  meanwhile, as long as you don't change the files the decision is about; in Codex, the chat
  waits until they're done.
- **It doesn't test drafts** of skills, rules, or other instructions. For a skill, Anthropic's
  `skill-creator` runs test cases with and without the skill and grades the results, and Claude
  Code's `claude plugin eval` runs a plugin's own eval cases against a run without the plugin.
- **Your own rules still apply.** Where your rules or the project's say more about decisions,
  the agent follows those too.
