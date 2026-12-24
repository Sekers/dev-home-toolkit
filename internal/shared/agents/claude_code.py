"""Claude Code's own part of setup: what each of its folders' settings.json needs, which is the
folders it lets Claude Code use, the instruction files its sessions skip, and the recommended
settings; and what a no to a folder takes back out. json_settings.py plans the changes."""

from collections.abc import Collection, Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any

from .. import console, json_settings
from ..output import and_list, describe
from ..paths import comparable, forward, real_path, resolve_home, same_path
from ..recommended_settings import Current, for_agent, keys_for
from ..recommended_settings import shown as json_text
from ..settings import TOOLKIT_ROOT
from ..settings_files import Plan, SettingsChange, SettingsCheck, SettingsFile
from . import CLAUDE_CODE

if TYPE_CHECKING:
    from ..setup import Setup

# The rules file setup writes in each Claude Code folder's rules/, which Claude Code loads with
# every other .md file there.
RULES_FILE = "rules/dev-home-rules.md"
SETTINGS_FILE = "settings.json"
LOAD_ADVICE = ""
CHANGED_IN = "Claude Code's /config"
# Where each list setup changes is in the settings.
FOLDERS = ("permissions", "additionalDirectories")
EXCLUDES = ("claudeMdExcludes",)
# What each folder Claude Code's settings.json gets in additionalDirectories is called, in the
# order wanted_folders lists them.
ALLOWED_NAMES = ("dev-home", "dev-home-toolkit")
# Characters a claudeMdExcludes pattern reads as more than themselves. A backslash doesn't escape
# them on Windows, so home_claude_excludes writes ? for each, which matches any one character.
GLOB_SPECIAL = "*?[]{}()!@+\\"


def yes_does(run: "Setup", folders: Sequence[Path]) -> str:
    """What a yes to setting up these Claude Code folders does, and a no (see AgentCode), with
    why some of them get home_claude_excludes, when any does."""
    yes, no = console.key("yes"), console.key("no")
    agent = CLAUDE_CODE
    where, settings_file, backup, adds, whose = (
        (
            "in each",
            f"each {agent.folder}'s settings.json",
            "each file",
            f"In each {agent.folder} other than .claude, it also adds two patterns to "
            "claudeMdExcludes.",
            "that",
        )
        if len(folders) > 1
        else (
            "there",
            "its settings.json",
            "the file",
            "It also adds two patterns to claudeMdExcludes there.",
            "this",
        )
    )
    guard = (
        f" {adds} {agent.name} loads the CLAUDE.md and rules in .claude, the default account's "
        "folder, into a session started anywhere under your user folder, as if they were the "
        f"project's own instructions, and the patterns keep them out of {whose} {agent.folder}'s "
        "sessions."
        if any(guarded(run, folder) for folder in folders)
        else ""
    )
    return (
        f"A {yes} sets up dev-home's skills and rules {where}. It also adds your dev-home and "
        f"dev-home-toolkit folders to permissions.additionalDirectories in {settings_file}, so "
        f"{agent.name} can use them from any project.{guard} A {no} removes all of that, if it's "
        f"there. Setup backs up {backup} first."
    )


def agent_files(run: "Setup", commands: Sequence[tuple[str, ...]]) -> Mapping[Path, bytes]:
    """None: Claude Code reads the commands each skill pre-approves from the skill."""
    return {}


def rules_problem(folder: Path) -> str:
    """Always "": Claude Code loads every .md file in a folder's rules/."""
    return ""


def wanted_folders(content_root: str) -> list[str]:
    """The folders a folder set up needs in permissions.additionalDirectories."""
    return [content_root, comparable(TOOLKIT_ROOT)]


def folders_allowed(text: str) -> list[str] | None:
    """The folders in permissions.additionalDirectories (see json_settings.listed)."""
    return json_settings.listed(text, FOLDERS)


def plan_change(
    path: Path,
    folders: list[str],
    excludes: list[str] | None = None,
    values: dict[str, Any] | None = None,
    file: SettingsFile | None = None,
) -> Plan:
    """Plans adding folders to permissions.additionalDirectories, and patterns to
    claudeMdExcludes, and setting each key in values (see json_settings.plan)."""
    additions = [(FOLDERS, folders), (EXCLUDES, excludes or [])]
    return json_settings.plan(path, additions, values, file)


def plan_removal(path: Path, folders: list[str], excludes: list[str] | None = None) -> Plan:
    """Plans taking folders out of permissions.additionalDirectories, and patterns out of
    claudeMdExcludes (see json_settings.plan_removal)."""
    return json_settings.plan_removal(path, [(FOLDERS, folders), (EXCLUDES, excludes or [])])


def older_place_file(run: "Setup", claude_dir: Path, place: str) -> Path:
    """The file older versions of Claude Code kept a setting in, for a Claude Code folder, by
    its name, such as .claude.json: in the profile folder for ~/.claude, and inside the
    folder for any other."""
    if same_path(claude_dir, run.home / CLAUDE_CODE.default):
        return run.home / place
    return claude_dir / place


def current_values(
    run: "Setup",
    claude_dir: Path,
    ids: Collection[str] | None = None,
    file: SettingsFile | None = None,
) -> tuple[dict[str, Current], str]:
    """Each recommended setting as a Claude Code folder has it now, by its id, or only those
    in ids: from its settings.json, as file has it when the caller read it already, or where
    that has none and the setting has an older place, from there, which Claude Code uses
    only then. None, with why, when setup won't rewrite the settings.json, so a yes couldn't
    be written."""
    if file is None:
        file = json_settings.read_file(claude_dir / "settings.json")
    data, reason = json_settings.settings_object(file)
    if data is None:
        return {}, reason
    found: dict[str, Current] = {}
    older: dict[str, dict[str, Any] | None] = {}
    for entry in for_agent(CLAUDE_CODE.group):
        if ids is not None and entry.id not in ids:
            continue
        form = entry.agents[CLAUDE_CODE.group]
        if form.key in data:
            found[entry.id] = Current("settings.json", data[form.key])
            continue
        if form.older_place:
            if form.older_place not in older:
                place = older_place_file(run, claude_dir, form.older_place)
                older[form.older_place] = json_settings.read_json_object(place)
            kept = older[form.older_place]
            if kept is not None and form.key in kept:
                found[entry.id] = Current(form.older_place, kept[form.key])
                continue
        found[entry.id] = Current()
    return found, ""


def guarded(run: "Setup", claude_dir: Path) -> bool:
    """Whether a Claude Code folder's settings.json gets home_claude_excludes: every folder
    but ~/.claude, unless its settings.json is really ~/.claude's, through a link, where the
    patterns would keep that account's own instructions out."""
    default = run.home / CLAUDE_CODE.default
    return real_path(claude_dir) != real_path(default) and real_path(
        claude_dir / "settings.json"
    ) != real_path(default / "settings.json")


def check_settings(run: "Setup", claude_dir: Path, content_root: str) -> SettingsCheck:
    """What a Claude Code folder set up needs in its settings.json: dev-home and
    dev-home-toolkit in permissions.additionalDirectories; in a folder other than ~/.claude,
    the patterns in claudeMdExcludes that keep ~/.claude's instructions out of its sessions
    (see home_claude_excludes); only the last copy of a recommended setting written more
    than once, the one Claude Code uses, which changes nothing it does; and each recommended
    setting a person said yes to in this run, while the folder still has what they saw
    (decision 0032), judged on the one read of the file the write plans on. One whose value
    changed since is left out, with a NEW line saying so, and its offer comes back."""
    claude_name = claude_dir.name
    path = claude_dir / "settings.json"
    wanted_dirs = wanted_folders(content_root)
    wanted_excludes = home_claude_excludes(run.home) if guarded(run, claude_dir) else []
    file = json_settings.read_file(path) if run.yeses_in(claude_dir) else None
    values, ids, already, left, reason = run.recommended_to_write(CLAUDE_CODE, claude_dir, file)
    run.recommended_already += [(CLAUDE_CODE, claude_dir, setting_id) for setting_id in already]
    one = len(left) == 1
    run.leave_out(
        CLAUDE_CODE,
        claude_dir,
        left,
        f"setup won't change the file now: {reason}"
        if reason
        else f"{'it' if one else 'they'} changed after you answered",
    )
    present: list[str] = []
    excludes: list[str] = []
    twice: list[str] = []
    if path.exists():
        try:
            text = path.read_bytes().decode("utf-8-sig", errors="replace")
        except OSError as error:
            return (
                "PROBLEM",
                f"{path} could not be read, so its settings were not checked. {error}",
            )
        folders = folders_allowed(text)
        if folders is None:
            return (
                "PROBLEM",
                f"{path} could not be read as JSON, so its settings were not checked.",
            )
        present = [comparable(resolve_home(folder, run.home)) for folder in folders]
        excludes = json_settings.listed(text, EXCLUDES) or []
        repeated = json_settings.repeated_keys(text) or []
        # One this run sets has one copy afterwards anyway, which its value says.
        twice = [
            key for key in keys_for(CLAUDE_CODE.group) if key in repeated and key not in values
        ]
    missing = [d for d in wanted_dirs if not any(same_path(d, p) for p in present)]
    missing_excludes = [pattern for pattern in wanted_excludes if pattern not in excludes]
    subject = f"Claude Code settings in {claude_name}"
    if not missing and not missing_excludes and not twice and not values:
        kept_out = ", and claudeMdExcludes keeps .claude's out" if wanted_excludes else ""
        return (
            "OK",
            f"{subject}: additionalDirectories includes dev-home and dev-home-toolkit{kept_out}",
        )
    try:
        plan = plan_change(path, missing, missing_excludes, values, file)
    except Exception as error:
        plan = Plan(SettingsFile(), reason=f"planning the change failed ({describe(error)})")
    needs: list[str] = []
    dones: list[str] = []
    merges: list[str] = []
    hows: list[str] = []
    if values:
        each = [(key, json_text(value)) for key, value in values.items()]
        needs.append(and_list([f"{key} set to {value}" for key, value in each]))
        set_to = and_list([f"{key} to {value}" for key, value in each])
        dones.append(f"set {set_to}")
        hows.append(f"Set {set_to}, at the top of the file.")
    if twice:
        needs.append(f"only the last copy of {and_list(twice)}, the one Claude Code uses")
        hows.append(
            f"Take out the earlier copies of {and_list(twice)}, keeping the last, which "
            "Claude Code uses."
        )
    if missing or missing_excludes:
        hows.append("Merge this into the file.")
    if missing:
        entries = ", ".join(json_settings.dump(entry) for entry in missing)
        needs.append(f"{' and '.join(missing)} in permissions.additionalDirectories")
        added = and_list(
            [name for d, name in zip(wanted_dirs, ALLOWED_NAMES, strict=True) if d in missing]
        )
        dones.append(f"added {added} to permissions.additionalDirectories")
        merges.append(
            '            "permissions": {\n'
            f'              "additionalDirectories": [{entries}]\n'
            "            }"
        )
        hows.append('If it already has "permissions", put additionalDirectories inside that block.')
    if missing_excludes:
        patterns = ", ".join(json_settings.dump(pattern) for pattern in missing_excludes)
        needs.append(
            f"{' and '.join(missing_excludes)} in claudeMdExcludes, to keep the CLAUDE.md and "
            "rules in .claude out of its sessions"
        )
        one = len(missing_excludes) == 1
        dones.append(
            f"added {'a pattern' if one else 'patterns'} to claudeMdExcludes that "
            f"{'keeps' if one else 'keep'} the CLAUDE.md and rules in .claude out of its "
            "sessions"
        )
        merges.append(f'            "claudeMdExcludes": [{patterns}]')
        hows.append('If it already has "claudeMdExcludes", add these to that list.')
    how_to = " ".join(hows)
    snippet = ""
    if merges:
        how_to = how_to[:-1] + ":"
        snippet = "          {\n" + ",\n".join(merges) + "\n          }"
    dones.extend(copies_kept([key for key in plan.repeated if key not in values]))
    return SettingsChange(
        subject,
        path,
        " and ".join(needs),
        plan,
        how_to,
        snippet,
        ", and ".join(dones),
        tuple(ids),
    )


def changes_to_remove(run: "Setup", claude_dir: Path, content_root: str) -> SettingsCheck | None:
    """What a Claude Code folder answered no needs in its settings.json: dev-home and
    dev-home-toolkit taken back out of permissions.additionalDirectories, written however they
    are, such as with ~, and setup's patterns out of claudeMdExcludes. A problem when the file
    isn't JSON but names any of them. None when none is there, or there's no file to read."""
    path = claude_dir / "settings.json"
    try:
        text = path.read_bytes().decode("utf-8-sig", errors="replace")
    except OSError:
        return None
    wanted_dirs = wanted_folders(content_root)
    patterns = home_claude_excludes(run.home) if guarded(run, claude_dir) else []
    folders = folders_allowed(text)
    if folders is None:
        named = list(ALLOWED_NAMES) if mentions_folder(text, wanted_dirs) else []
        if any(pattern in text for pattern in patterns):
            named.append("the patterns setup adds to claudeMdExcludes")
        if not named:
            return None
        return (
            "PROBLEM",
            f"{path} could not be read as JSON, so setup could not take {and_list(named)} out "
            "of it, since you said no to this folder.",
        )
    found = [
        folder
        for folder in folders
        if any(same_path(resolve_home(folder, run.home), d) for d in wanted_dirs)
    ]
    listed = json_settings.listed(text, EXCLUDES) or []
    found_patterns = [pattern for pattern in patterns if pattern in listed]
    if not found and not found_patterns:
        return None
    names = and_list(
        [
            name
            for d, name in zip(wanted_dirs, ALLOWED_NAMES, strict=True)
            if any(same_path(resolve_home(folder, run.home), d) for folder in found)
        ]
    )
    try:
        plan = plan_removal(path, found, found_patterns)
    except Exception as error:
        plan = Plan(SettingsFile(), reason=f"planning the change failed ({describe(error)})")
    needs: list[str] = []
    dones: list[str] = []
    lines: list[str] = []
    if found:
        needs.append(f"{names} taken out of permissions.additionalDirectories")
        dones.append(f"removed {names} from permissions.additionalDirectories")
        lines.append(
            "          From permissions.additionalDirectories: "
            + ", ".join(json_settings.dump(folder) for folder in found)
        )
    if found_patterns:
        which = "setup's pattern" if len(found_patterns) == 1 else "setup's patterns"
        needs.append(f"{which} taken out of claudeMdExcludes")
        dones.append(f"removed {which} from claudeMdExcludes")
        lines.append(
            "          From claudeMdExcludes: "
            + ", ".join(json_settings.dump(pattern) for pattern in found_patterns)
        )
    dones.extend(copies_kept(plan.repeated))
    return SettingsChange(
        f"Claude Code settings in {claude_dir.name}",
        path,
        " and ".join(needs) + ", since you said no to this folder",
        plan,
        "Take these out:",
        "\n".join(lines),
        ", and ".join(dones),
    )


def copies_kept(repeated: Sequence[str]) -> list[str]:
    """What a SET line says rewriting Claude Code's settings.json did to the keys it had more than
    once, which keep only their last copy (see json_settings.read_object): nothing when there
    were none."""
    if not repeated:
        return []
    each = "" if len(repeated) == 1 else "each of "
    names = and_list(list(repeated))
    return [f"kept only the last copy, the one Claude Code uses, of {each}{names}"]


def home_claude_excludes(home: Path) -> list[str]:
    """The claudeMdExcludes patterns that keep ~/.claude's CLAUDE.md and rules out of the sessions
    of another Claude Code folder's account. Claude Code reads CLAUDE.md, .claude/CLAUDE.md, and
    .claude/rules/ in every folder above where a session starts, so a session started anywhere in
    the profile folder takes ~/.claude's for a project's own instructions (anthropics/claude-code
    issues 80580 and 79233). Each pattern names the profile folder by its name alone, because a
    whole path has to match the drive letter's case, which differs from session to session."""
    name = "".join("?" if char in GLOB_SPECIAL else char for char in home.name)
    return [f"**/{name}/.claude/CLAUDE.md", f"**/{name}/.claude/rules/**"]


def mentions_folder(text: str, folders: Sequence[str]) -> bool:
    """Whether a file's text names one of folders, with either kind of slash, single or doubled,
    in any case: a rough check for a file that can't be read as a whole."""
    plain = text.replace("\\\\", "/").replace("\\", "/").casefold()
    return any(forward(folder).casefold() in plain for folder in folders)
