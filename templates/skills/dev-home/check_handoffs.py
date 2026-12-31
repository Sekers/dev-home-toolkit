"""Checks every handoff in dev-home for a project that was renamed, is gone, or hasn't been worked
on for a while.

The dev-home skill runs it for /dev-home check-handoffs, in any folder, right after the sync. It
asks GitHub, through gh, about the repo of every handoff under handoffs/github/, up to 100 in a
request, and looks for the folder of every handoff of this PC's. It prints a line for each thing it
finds, and nothing about a handoff that's as it should be:

    RENAMED   handoffs/github/you/tool/HANDOFF.md: You/Toolbox
    GONE      handoffs/github/you/old-site/HANDOFF.md: 3 to-dos, 1 bug
    TWICE     You/B: handoffs/github/you/a/HANDOFF.md and handoffs/github/you/b/HANDOFF.md
    FOLDER    handoffs/pcs/office/notes-1a2b3c4d/HANDOFF.md: ~/Notes isn't there; 2 to-dos
    OLD       handoffs/github/you/site/HANDOFF.md: updated 2030-01-04, last push 2030-01-05
    UNCHECKED 2 on hosts other than GitHub; 3 for folders on other PCs
    OK        Checked 23 on GitHub and 2 on this PC.

RENAMED and TWICE give the repo's name on GitHub now. GONE comes only for a repo of the account gh
is signed in to: GitHub says the same of a repo that's gone and of one the account can't see, so any
other is in the UNCHECKED line. FOLDER also names each other PC that uses the handoff, such as
"; also used on home-pc". A handoff the user said to keep, whose project.json has keepWhenGone,
isn't listed again. OLD lists handoffs not updated in 60 days, the longest ago first, at most ten,
and says how many more there are.

First it saves the ID of each repo that has none beside its handoff, or has it in GitHub's old
format, and commits and pushes that, with the sync's own lines, such as COMMITTED. It changes
nothing else. It always exits 0:
everything it has to say is in its lines, and a PROBLEM line says why it stopped. It takes no
--skill or --stamp, because the command's start-up has just checked the skill's stamp.

It works through the code in dev-home-toolkit's internal/shared/, in handoff_check.py, and uses
facts.py for service_parts, place_on, and CONTENT_DIR, so that one keeps those names.

Example, shortened: the skill gives the full path of python.exe, which is
internal/.python/python.exe in dev-home-toolkit's folder, and of this script.

    python.exe -I check_handoffs.py
"""

import importlib
import importlib.util
import io
import sys
from datetime import date
from pathlib import Path
from types import ModuleType

# dev-home-toolkit's folder, and the generated facts.py, filled in by setup.
TOOLKIT_DIR = "{{TOOLKIT_DIR}}"
FACTS = "{{SHARED_SKILL_SCRIPTS_DIR}}/facts.py"


def load_from_path(name: str, path: Path, folder: Path | None = None) -> ModuleType:
    """Loads a module, or with a folder a package, by its path: python -I leaves this script's
    folder off the import path."""
    locations = [str(folder)] if folder else None
    spec = importlib.util.spec_from_file_location(name, path, submodule_search_locations=locations)
    if spec is None or spec.loader is None:
        raise ImportError(f"{path} could not be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    """Checks every handoff. Always returns 0."""
    try:
        facts = load_from_path("dev_home_facts", Path(FACTS))
        shared = Path(TOOLKIT_DIR) / "internal" / "shared"
        package = load_from_path("dev_home_toolkit_shared", shared / "__init__.py", shared)
        handoff_check = importlib.import_module(f"{package.__name__}.handoff_check")

        def place_for(name: str) -> str:
            parts = facts.service_parts("github", name)
            return f"handoffs/{facts.place_on('github', parts)}" if parts else ""

        handoff_check.check(Path(facts.CONTENT_DIR), place_for, date.today(), Path.home())
    except Exception as error:
        # Every failure becomes a line, so the agent always gets one to act on.
        message = f"check_handoffs.py stopped: {type(error).__name__}: {error}"
        print(f"{'PROBLEM':<9} {message}", flush=True)
    return 0


if __name__ == "__main__":
    # Agents read UTF-8, but Python writes the console's code page when its output is redirected.
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")
    sys.exit(main())
