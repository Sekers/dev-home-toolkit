# 0109: Preferences with options

**Built:** yes.

**Decision:** a skill's preference is yes-or-no, or a multi-select, which takes any number of the
options it lists, or none. Decided by the developer on 2026-12-22.

- `dev-home-skill.json` says which with `type`: `"yes-no"`, which is what leaving it out means, or
  `"multi-select"`. A multi-select has `options`, an object with each option's name and, in an
  object of its own, its `help`, if any; and its `default` is a list of their names.
- An option's name starts with a letter and has only letters, digits, and hyphens, and can't be
  `none` or `default`, the other two answers.
- It's saved as a list of names, in the order the skill declares them, `[]` for none. A name in the
  file that isn't one of the options is a `PROBLEM`, with the option it's closest to, and is
  ignored alone. Anything but a list counts as the default, as any value of the wrong type does
  ([0049: Answers in the settings](0049-answers-in-the-settings.md)).
- The settings menu lists the options, each with a number and its help, between the preference's
  help and its question, which takes numbers, `n` for none, or `d` for the default. Enter keeps
  what's saved. `--configure` takes names separated by commas, `none`, or `default`, and what it's
  given replaces what was saved, which the list for an agent says. `facts.py` prints the names, or
  `none`.
- A declaration setup can't use is a `PROBLEM` that says how to fix it, such as adding the missing
  `type`, and the preference is skipped.

**Why:**

- Settings that offer a fixed list are common. VS Code's extensions can declare them, and Claude
  Code's plugins since 2.1.271 (its plugin reference, read 2026-12-22). GitHub's custom repository
  properties have the same types: `true_false`, `single_select`, and `multi_select` (its API
  description, read 2026-12-22).
- A `type` of its own catches a mistake: with the kind read from the default, a default whose
  brackets were forgotten would turn a multi-select into some other kind without a word.
  dev-home-toolkit's own settings already declare a `type`.
- An object for each option leaves room for what an option may need later, such as `formerNames`
  for a renamed one, whose saved answers would otherwise count as typos, with no second way to
  write options. None is built until an option is renamed.
- Names are saved, not numbers, so the file explains itself, and the options can change order.
- Ignoring one misspelled name, rather than the whole list, keeps the rest of the answer.
- The names keep to what a command takes in every shell
  ([0094: Pre-approved commands](0094-pre-approved-commands.md)), and starting with a letter keeps
  one from being taken for a number in the menu.

**Options set aside:**

- The default's own type saying which kind it is: see above.
- `"type": "string"` with `"multiple": true` and a plain list of options, as Claude Code's plugins
  have: no help for each option, and their options don't go with `multiple`.
- Each option's help as plain text beside its name: anything more about an option would need another
  list, as VS Code has for values, descriptions, and labels.
- A type that takes exactly one option, `"single-select"`: nothing uses it yet. Whether automatic
  updates should stop before a major version, open in
  [0051: Automatic updates](0051-automatic-updates.md), may.

**Look again if:** a setting needs exactly one of several values, an option is renamed, or the Agent
Skills standard adds a format for a skill's settings.
