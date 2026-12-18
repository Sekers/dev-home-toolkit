# Agents' permission modes

How Claude Code's and Codex's permission modes treat the commands dev-home-toolkit's skills run:
its own scripts, which it pre-approves, and `gh issue create`, which it leaves to each person's
mode ([0094: Pre-approved commands](../decisions/0094-pre-approved-commands.md)). Check again when
either agent changes its modes or their defaults.

## Claude Code

**From documentation** ([permission modes](https://code.claude.com/docs/en/permission-modes),
[permissions](https://code.claude.com/docs/en/permissions), and
[managed settings](https://code.claude.com/docs/en/managed-settings), read 2026-12-17; parts of
the long permission-modes page came from a summary)

- Auto mode is "the built-in starting permission mode for interactive terminal and VS Code
  sessions on every plan and provider" from v2.1.283. A command no rule covers goes to a
  classifier, which runs it or blocks it with no prompt.
- The classifier's defaults block "Including sensitive details in content sent, uploaded,
  published, or written to other people or shared systems, when your own message didn't
  authorize those details for that recipient", where "PR and issue bodies, commit messages, and
  comments count as this kind of outbound content when the repository is outside the trust
  boundary or public". No default rule covers filing an ordinary issue.
- Rules are checked "in order: deny, then ask, then allow", so "a matching ask rule prompts even
  when a more specific allow rule also matches". No mode auto-approves "Tools matched by an
  explicit ask rule"; `dontAsk` mode denies them, with "anything that would prompt".
- With the managed setting `allowManagedPermissionRulesOnly`, Claude Code ignores "permission
  rules from user, project, and local files and from `--allowedTools`".

**Measured** (2026-11-19, Claude Code 2.1.327, `claude -p` on Windows)

- A skill's `allowed-tools` entry `PowerShell(<python> -I <script> *)` ran that script with
  arguments without asking, and a command it didn't list was refused.

**Measured** (2026-12-17, Claude Code 2.1.327 and 2.1.352, an interactive terminal on Windows,
auto mode on)

- With no rule, the agent ran `gh issue create --help` with no prompt.
- With `Bash(gh issue create *)` under `permissions.ask` in a project's
  `.claude/settings.local.json`, the same request, run as `gh issue create --help | head -n 1`,
  brought up a prompt: "Rule Bash(gh issue create *) from project local settings overrides auto
  mode." The rule matched the first command of a pipeline.

**Unverified**

- A summary of the settings reference says `allowManagedPermissionRulesOnly` also ignores the
  `allowed-tools` of skills in `~/.claude/skills`, which would leave dev-home-toolkit's
  pre-approvals unused there.
- The `PowerShell(gh issue create *)` form of an `ask` rule wasn't tested.

## Codex

**From documentation** ([permission modes](https://learn.chatgpt.com/codex/permission-modes) and
[auto-review](https://learn.chatgpt.com/codex/sandboxing/auto-review), read 2026-12-17; parts from
a summary)

- "In the ChatGPT desktop app, Codex defaults to **Approve for me** if you haven't chosen an
  approval setting": a reviewer model decides escalation requests, commands matching a `prompt`
  rule, network requests, and edits outside the workspace. The CLI's reviewer is the user unless
  `approvals_reviewer` says otherwise. The IDE extension's default isn't stated.
- The docs name no way to send one command back to the user while the reviewer is on.

What setup's `allow` rules do, and the measurements behind them (2026-11-18 and 2026-11-19), are
in [0094: Pre-approved commands](../decisions/0094-pre-approved-commands.md).

## What it means for dev-home-toolkit

- Its scripts run without asking in every mode that honors pre-approvals: through each skill's
  `allowed-tools` in Claude Code, and setup's `allow` rules in Codex.
- `gh issue create` gets whatever the person's mode gives it: a prompt, auto mode's classifier,
  Codex's reviewer, a refusal in `dontAsk`, or nothing in a mode that skips all checks.
  [Commands that run without asking](../../reference/approvals.md) tells end users how to always
  be asked.
