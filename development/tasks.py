"""The one entry point for development tasks, the jobs only developers run on dev-home-toolkit
itself (docs/development/decisions/0012-shared-skill-text.md says why there's one). From the
repo's root:

    uv run --directory development tasks.py --help
    uv run --directory development tasks.py <task> [its options]

Each task's code is in the module here named for it, such as run_checks.py for run-checks, whose
main takes the task's options and returns the exit code. Only the task that runs is loaded, so a
mistake in one never stops another."""

import argparse
import importlib
import io
import sys
from collections.abc import Sequence

# What each task does, as --help lists it.
TASKS = {
    "build-skills": "fill the shared passages into each skill, and write its built copy",
    "run-checks": "pick the checks a change needs before a commit, and run them",
}


def main(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="tasks.py",
        description="Development tasks: the jobs only developers run on dev-home-toolkit itself.",
        epilog="For a task's own options: tasks.py <task> --help",
        allow_abbrev=False,
    )
    tasks = parser.add_subparsers(dest="task", metavar="<task>", required=True)
    for name, does in TASKS.items():
        # The task's own module reads its options, --help included.
        tasks.add_parser(name, help=does, add_help=False, allow_abbrev=False)
    picked, options = parser.parse_known_args(argv)
    code: int = importlib.import_module(picked.task.replace("-", "_")).main(options)
    return code


if __name__ == "__main__":
    # What a check prints may hold a character this console can't show.
    if isinstance(sys.stdout, io.TextIOWrapper):
        sys.stdout.reconfigure(errors="backslashreplace")
    sys.exit(main(sys.argv[1:]))
