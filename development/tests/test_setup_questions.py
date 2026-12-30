"""What setup asks a person, and what it does with the answers.

These run setup's code inside this process, from the sandbox's copy, with a small fake for the
person at the console, since a test can't type into a real one; gh is faked too where a test
would reach GitHub. Git and the files stay real. The other tests here run setup.py as a process
with no console, to check that it then never waits for an answer.
"""

import contextlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import tomllib
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from helpers import (
    Sandbox,
    check_in_sandbox,
    git,
    layouts_checked,
    link_target,
    make_junction,
    moved_rules_removed,
    on_this_pc,
    profile_kept,
    recommended_values,
    remove_link,
    run_python,
    sandbox_for,
    script_env,
    shared_module,
    write_text,
    writing_meanwhile,
)

pytestmark = pytest.mark.xdist_group("setup-questions")

# The question about installing updates, whatever Enter gives.
UPDATES = (
    r"^Install dev-home-toolkit updates automatically\? 'y', 'n', or 'd' for the default \(yes\) "
    r"\[[yY]/[nN]/[dD]\]: $"
)


@pytest.fixture(scope="module")
def box(request: pytest.FixtureRequest) -> Iterator[Sandbox]:
    yield from sandbox_for(request, "setup-questions")


class Person:
    """Answers questions at the console: the answer whose pattern the question matches, the next
    of a list of them, one each time it's asked, or what a function gives, for a person who also
    does something while answering. A question with no answer ends the input, as when a person
    closes the console. With echo, each question goes to the output with its answer after it, as
    a console shows them, so a test can read the whole exchange in order."""

    def __init__(self, answers: dict[str, str | list[str] | Callable[[str], str]]) -> None:
        self.answers = answers
        self.asked: list[str] = []
        self.echo = False

    def __call__(self, prompt: str = "") -> str:
        self.asked.append(prompt)
        answer = self.answer(prompt)
        if self.echo:
            print(prompt + (answer or ""), flush=True)
        if answer is None:
            raise EOFError
        return answer

    def answer(self, prompt: str) -> str | None:
        for pattern, answer in self.answers.items():
            if re.search(pattern, prompt):
                if isinstance(answer, list):
                    if not answer:
                        break
                    return answer.pop(0)
                if callable(answer):
                    return answer(prompt)
                return answer
        return None


def line_above(out: str, asked: list[str], pattern: str) -> str:
    """The line a console shows right above the first question that matches pattern, in an
    exchange a Person echoed: "" for a blank line, and for the start of the output."""
    prompt = next(p for p in asked if re.search(pattern, p))
    lines = out.split("\n")
    index = next(i for i, line in enumerate(lines) if line.startswith(prompt))
    return lines[index - 1] if index else ""


@pytest.fixture
def person(box: Sandbox, monkeypatch: pytest.MonkeyPatch) -> Iterator[Person]:
    """A person at the console, with no answers until a test gives some."""
    someone = Person({})
    monkeypatch.setattr(shared_module(box, "console"), "is_console", lambda: True)
    monkeypatch.setattr("builtins.input", someone)
    yield someone


class FakeGh:
    """gh, signed in, recording each call. A clone copies the sandbox's own dev-home remote, as
    if from GitHub, or clone_from when a test sets it, passing git the options after --, as gh
    does, and keeps the clone's own git config as it is right then in clone_config, before setup
    changes it. A create with --source, --remote origin,
    and --push makes a bare repo in the sandbox, as if on GitHub, and pushes to it, setting the
    upstream branch, as gh does. failing names a command, such as ("repo", "create"), that fails
    instead. fail_after_clone, when a test sets it, is the output of a clone that fails once git
    has made its folder, as at a checkout that stops partway."""

    def __init__(self, box: Sandbox) -> None:
        self.box = box
        self.calls: list[tuple[str, ...]] = []
        self.failing: tuple[str, ...] = ()
        self.clone_from = box.remote
        self.clone_config: list[str] = []
        self.fail_after_clone: list[str] = []

    def __call__(self, program: str, *args: str) -> tuple[int, list[str]]:
        self.calls.append(args)
        if self.failing and args[: len(self.failing)] == self.failing:
            return 1, [f"gh: {' '.join(self.failing)} failed on purpose"]
        if args[:2] == ("repo", "clone"):
            options = args[args.index("--") + 1 :] if "--" in args else ()
            git("clone", "--quiet", *options, str(self.clone_from), args[3])
            self.clone_config = git("-C", args[3], "config", "--local", "--list")
            if self.fail_after_clone:
                return 128, list(self.fail_after_clone)
        if args[:2] == ("repo", "create") and "--push" in args:
            source = args[args.index("--source") + 1]
            remote = self.box.root / f"{args[2]}-on-github.git"
            git("init", "--quiet", "--bare", "-b", "main", str(remote))
            git("-C", source, "remote", "add", "origin", str(remote))
            git("-C", source, "push", "--quiet", "-u", "origin", "HEAD")
        return 0, []


@pytest.fixture
def fake_gh(box: Sandbox, monkeypatch: pytest.MonkeyPatch) -> FakeGh:
    gh = FakeGh(box)
    code = shared_module(box, "hosts.github")
    monkeypatch.setattr(code, "find_program", lambda name: "gh" if name == "gh" else None)
    monkeypatch.setattr(code, "run_tool", gh)
    return gh


@pytest.fixture
def settings(box: Sandbox) -> Iterator[Path]:
    """local-settings.json, put back as it was after the test."""
    path = box.toolkit / "local-settings.json"
    before = path.read_bytes()
    yield path
    path.write_bytes(before)


def setup_here(box: Sandbox, *args: str) -> int:
    with layouts_checked(box):
        returned: int = shared_module(box, "setup").main(list(args))
    return returned


def test_without_a_console_it_asks_nothing_even_without_quiet(box: Sandbox, settings: Path) -> None:
    # With no dev-home folder saved, setup would ask for one, but input comes from NUL, as an
    # agent's command's does.
    saved = json.loads(settings.read_text(encoding="utf-8"))
    saved["devHome"]["folder"] = ""
    write_text(settings, json.dumps(saved, indent=2) + "\n")
    result = run_python(box, "setup.py")
    assert result.code == 1, str(result)
    assert result.has_line(r"^PROBLEM\s+This PC has no dev-home folder set"), str(result)


def test_with_input_from_a_silent_pipe_it_never_waits(box: Sandbox, settings: Path) -> None:
    saved = json.loads(settings.read_text(encoding="utf-8"))
    saved["devHome"]["folder"] = ""
    write_text(settings, json.dumps(saved, indent=2) + "\n")
    argv = [sys.executable, "-I", str(box.toolkit / "setup.py")]
    check_in_sandbox(argv)
    with layouts_checked(box):
        process = subprocess.Popen(
            argv,
            cwd=box.root,
            env=script_env(box),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        # The pipe stays open, with nothing written to it, until setup ends.
        try:
            process.wait(timeout=60)
        except subprocess.TimeoutExpired:
            process.kill()
            raise AssertionError("setup waited for input nobody gave") from None
        finally:
            assert process.stdin is not None and process.stdout is not None
            process.stdin.close()
    out = process.stdout.read().decode("utf-8", errors="replace")
    process.stdout.close()
    assert process.returncode == 1, out
    assert re.search(r"^PROBLEM\s+This PC has no dev-home folder set", out, re.M), out


def test_output_to_a_file_is_no_console(box: Sandbox) -> None:
    # Python writes a question to the output, so with output in a file nobody would see it.
    console = shared_module(box, "console")
    with (box.root / "output.txt").open("w", encoding="utf-8") as file:
        assert not console.is_console_stream(file)


# The shared prompt for a list of optional items, and the question about one offer. These call
# them directly.

# How an offer's question ends, besides its letters: skip, or a number of days for a reminder.
LATER = "'s' to skip for now, or a number of days until setup asks again"
# The same, in the question about one offer, recommended: yes, no, skip, or a number of days.
OFFER = rf"'y', 'n', {LATER} \[Y/n/s/<days>\]"


def in_days(days: int) -> str:
    """The date a reminder for that many days from today gives, as saved."""
    return (date.today() + timedelta(days=days)).isoformat()


def items(box: Sandbox, *recommended: bool) -> list[Any]:
    """Optional items named one, two, and so on, each recommended or not, in order."""
    names = ["one", "two", "three"]
    console = shared_module(box, "console")
    return [
        console.ListItem(name, wanted, f"Add {name}?")
        for name, wanted in zip(names, recommended, strict=False)
    ]


def choose_from_list(box: Sandbox, *recommended: bool) -> Any:
    return shared_module(box, "console").choose_from_list(
        "These items are new:", "Add them?", items(box, *recommended)
    )


def test_a_list_all_recommended_offers_all_none_or_each_and_enter_takes_all(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    person.answers[r"^Add them\?"] = ["", "a", "all", "a", "0", "a", "n"]
    enter = choose_from_list(box, True, True)
    assert capsys.readouterr().out == "These items are new:\n  one\n  two\n"
    assert person.asked == [
        f"Add them? 'a' for all, 'n' for none, 'e' to ask for each, {LATER} [A/n/e/s/<days>]: "
    ]
    assert (enter.choice, enter.answers) == ("recommended", {"one": True, "two": True})
    # a is All recommended here, as Enter is, so the two can never be saved differently.
    assert choose_from_list(box, True, True).choice == "recommended"
    # Only the letters count, and a number of days from 1 up.
    assert choose_from_list(box, True, True).choice == "recommended"
    assert choose_from_list(box, True, True).choice == "recommended"
    typed_again = capsys.readouterr().out
    assert typed_again.count("Type 'a', 'n', 'e', 's', or a number of days, 1 or more.") == 2
    none = choose_from_list(box, True, True)
    assert (none.choice, none.answers) == ("none", {"one": False, "two": False})


def test_a_mixed_list_marks_each_item_and_enter_takes_the_recommended_ones(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    person.answers[r"^Add them\?"] = ["", "a", "r"]
    enter = choose_from_list(box, True, False, True)
    out = capsys.readouterr().out
    assert out == (
        "These items are new:\n"
        "  one      recommended\n"
        "  two      not recommended\n"
        "  three    recommended\n"
    )
    assert person.asked == [
        "Add them? 'a' for all, 'r' for the recommended ones, 'n' for none, 'e' to ask for each, "
        f"{LATER} [a/R/n/e/s/<days>]: "
    ]
    assert (enter.choice, enter.answers) == (
        "recommended",
        {"one": True, "two": False, "three": True},
    )
    every = choose_from_list(box, True, False, True)
    assert (every.choice, every.answers) == ("all", {"one": True, "two": True, "three": True})
    assert choose_from_list(box, True, False, True).choice == "recommended"


@pytest.mark.parametrize("colored", [True, False], ids=["with color", "without color"])
def test_a_key_to_type_stands_apart_from_the_words_around_it(
    box: Sandbox, monkeypatch: pytest.MonkeyPatch, colored: bool
) -> None:
    # In quotes always, so it still stands apart with NO_COLOR or in copied text, and green too
    # at a console that shows color.
    monkeypatch.setattr(shared_module(box, "output"), "use_color", lambda: colored)
    key = shared_module(box, "console").key("a")
    assert key == ("\x1b[32m'a'\x1b[0m" if colored else "'a'")


def test_a_long_prompt_breaks_at_a_space_and_keeps_its_answers_whole(
    box: Sandbox, monkeypatch: pytest.MonkeyPatch
) -> None:
    console = shared_module(box, "console")
    answers = "'y', 'n', or 'd' for the default (yes) [y/n/D]: "
    # One line when it fits.
    assert console.prompt_lines("Install updates?", answers) == [f"Install updates? {answers}"]
    # Otherwise the question, then the answers on a line of their own, where the answer is typed.
    question = "tracker skill: Include issues that were closed in the last week?"
    assert console.prompt_lines(question, answers) == [question, answers]
    # A longer question breaks only at spaces, and the answers go on its last line when they fit.
    words = " ".join(f"word{number}" for number in range(20))
    lines = console.prompt_lines(words, answers)
    assert len(lines) == 2 and lines[-1].endswith(f"word19 {answers}"), lines
    assert all(len(line.rstrip()) <= 100 for line in lines), lines
    assert " ".join(lines) == f"{words} {answers}", lines
    # A color code takes no room at the console: these 92 characters fit, with 27 more of codes.
    monkeypatch.setattr(shared_module(box, "output"), "use_color", lambda: True)
    keys = f"{console.key('y')}, {console.key('n')}, or {console.key('d')}"
    assert len(console.prompt_lines("x" * 50, f"{keys} for the default [y/n/D]: ")) == 1


@pytest.mark.parametrize(
    ("enter", "hint", "typed", "picked"),
    [
        ("default", "D", "", "default"),
        ([], "N", "", []),
        (["b", "c"], "2,3", "", ["b", "c"]),
        ("default", "D", "2", ["b"]),
        # In the options' own order, each once, with spaces or commas between the numbers.
        ("default", "D", " 3, 1 3 ", ["a", "c"]),
        (["b"], "2", "n", []),
        (["b"], "2", "None", []),
        (["b"], "2", "d", "default"),
    ],
)
def test_a_multi_select_takes_numbers_none_or_the_default(
    box: Sandbox,
    person: Person,
    enter: list[str] | str,
    hint: str,
    typed: str,
    picked: list[str] | str,
) -> None:
    person.answers.update({r".": typed})
    chosen = shared_module(box, "console").choose_options("Pick?", ["a", "b", "c"], "none", enter)
    assert chosen == picked
    assert person.asked == [
        "Pick? Numbers such as '2' or '2,3', 'n' for none, or 'd' for the default (none) "
        f"[{hint}]: "
    ]


def test_a_multi_select_asks_again_after_an_answer_it_cant_take(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    console = shared_module(box, "console")
    person.answers.update({r".": ["4", "0", "1,x", "n,1", ",", "a", "1,2"]})
    assert console.choose_options("Pick?", ["a", "b"], "a", []) == ["a", "b"]
    said = capsys.readouterr().out.splitlines()
    assert said == ["Type numbers from 1 to 2, separated by commas, 'n', or 'd'."] * 6, said
    # Its examples are numbers it takes.
    assert person.asked[0].startswith("Pick? Numbers such as '1' or '1,2', 'n' for none, or 'd'")
    console.choose_options("Pick?", ["a"], "none", [])
    assert person.asked[-1].startswith("Pick? Numbers such as '1', 'n' for none, or 'd'")


@pytest.mark.parametrize(
    ("enter", "hint", "typed", "picked"),
    [
        ("default", "D", "", "default"),
        ("b", "2", "", "b"),
        ("default", "D", " 3 ", "c"),
        ("b", "2", "D", "default"),
    ],
)
def test_a_single_select_takes_one_number_or_the_default(
    box: Sandbox, person: Person, enter: str, hint: str, typed: str, picked: str
) -> None:
    person.answers.update({r".": typed})
    chosen = shared_module(box, "console").choose_option("Pick?", ["a", "b", "c"], "a", enter)
    assert chosen == picked
    assert person.asked == [f"Pick? A number from 1 to 3, or 'd' for the default (a) [{hint}]: "]


def test_a_single_select_asks_again_after_an_answer_it_cant_take(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    person.answers.update({r".": ["4", "0", "1,2", "n", "a", "2"]})
    assert shared_module(box, "console").choose_option("Pick?", ["a", "b"], "a", "a") == "b"
    said = capsys.readouterr().out.splitlines()
    assert said == ["Type a number from 1 to 2, or 'd'."] * 5, said


def test_text_in_colored_parts_wraps_at_spaces_with_each_part_in_its_color(
    box: Sandbox, monkeypatch: pytest.MonkeyPatch
) -> None:
    console = shared_module(box, "console")
    output = shared_module(box, "output")
    parts = [("yes,", ""), ("but added in Claude Code", output.YELLOW)]
    assert console.wrap_parts(parts, 20) == ["yes, but added in", "Claude Code"]
    monkeypatch.setattr(output, "use_color", lambda: True)
    yellow, reset = output.YELLOW, output.RESET
    assert console.wrap_parts(parts, 20) == [
        f"yes, {yellow}but added in{reset}",
        f"{yellow}Claude Code{reset}",
    ]


def test_a_list_of_items_breaks_only_after_a_comma_with_a_hanging_indent(box: Sandbox) -> None:
    console = shared_module(box, "console")
    text = "~/.claude-second: 2 of 4 as recommended, 1 changed since your yes, 1 no;"
    # One line when it fits.
    assert console.wrap_items(text) == [text]
    # Otherwise each line ends at a comma, and the next is set in, so a name such as
    # ~/.claude-second, or a count, is never split, though "~/.claude-second:" ends in no comma.
    assert console.wrap_items(text, 40) == [
        "~/.claude-second: 2 of 4 as recommended,",
        "  1 changed since your yes, 1 no;",
    ]
    # An item too long for a line gets one of its own, whole.
    assert console.wrap_items(text, 30) == [
        "~/.claude-second: 2 of 4 as recommended,",
        "  1 changed since your yes,",
        "  1 no;",
    ]
    assert console.wrap_items("a, bbbbbbbbbb, c", 5) == ["a,", "  bbbbbbbbbb,", "  c"]
    assert console.wrap_items("") == [""]
    # A color code takes no room at the console: these 46 characters fit in 46, with 9 more of
    # codes.
    output = shared_module(box, "output")
    colored = f"~/.claude-second: 2 of 4 as recommended, {output.YELLOW}1 no{output.RESET};"
    assert console.wrap_items(colored, 46) == [colored]


def test_the_recommended_settings_row_counts_every_answer_by_the_value_the_folder_has(
    box: Sandbox, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Each answer setup saves, given or not this run, with the recommended value and without.
    setup = shared_module(box, "setup")
    recommended = shared_module(box, "recommended_settings")
    settings = shared_module(box, "settings")
    counts = shared_module(box, "configure").recommended_counts
    agent = shared_module(box, "agents").CLAUDE_CODE
    group = agent.group
    setting = recommended.for_agent(group)[0]

    def offer(answer: Any, recommended_value: bool, pending: bool = False) -> Any:
        value = setting.agents[group].value if recommended_value else "another value"
        current = recommended.Current("settings.json", value)
        folder = box.profile / ".claude"
        return setup.RecommendedOffer(agent, folder, "~/.claude", setting, current, answer, pending)

    reminder = settings.Reminder(None)
    answers = (True, False, reminder, None)
    # With the recommended value, every answer counts as recommended.
    assert counts([offer(answer, True) for answer in answers]) == "all 4 as recommended"
    # Without it, each counts by its answer, but a yes given this run, which the work writes.
    offers = [offer(answer, False) for answer in answers] + [offer(True, False, pending=True)]
    expected = (
        "1 of 5 as recommended, 1 changed since your yes, 1 no, 1 remind me, 1 not answered yet"
    )
    assert counts(offers) == expected
    # One alone, and none.
    assert counts([offer(None, True)]) == "1 of 1 as recommended"
    assert counts([offer(None, False)]) == "1 not answered yet"
    assert counts([]) == ""
    # At a console that shows color, a yes whose value changed since is yellow, as each value that
    # differs from its answer is (decision 0026), and the rest stay plain. With none changed, no
    # color code is left behind.
    output = shared_module(box, "output")
    monkeypatch.setattr(output, "use_color", lambda: True)
    yellow, reset = output.YELLOW, output.RESET
    changed = f"{yellow}1 changed since your yes{reset}"
    assert counts([offer(True, False), offer(False, False)]) == f"{changed}, 1 no"
    assert counts([offer(True, True), offer(False, False)]) == "1 of 2 as recommended, 1 no"


def test_the_menu_shows_each_value_that_differs_from_its_answer_in_yellow(
    box: Sandbox, monkeypatch: pytest.MonkeyPatch
) -> None:
    # As a skill's state that differs from its answer is (decision 0026): a folder answered yes
    # that's gone, and a recommended setting's yes whose value changed since. The words say it
    # all without color, as in the list for an agent.
    setup = shared_module(box, "setup")
    configure = shared_module(box, "configure")
    recommended = shared_module(box, "recommended_settings")
    output = shared_module(box, "output")
    run = setup.Setup(quiet=False, what_if=False)
    settings, _ = run.read_settings()
    agent = shared_module(box, "agents").CLAUDE_CODE
    settings.folders[agent.setting]["~/.claude-gone"] = True
    setting = recommended.for_agent(agent.group)[0]
    other = recommended.Current("settings.json", "another value")
    where = (agent, box.profile / ".claude", "~/.claude")
    changed = setup.RecommendedOffer(*where, setting, other, True)
    plain = configure.folders_text(run, settings, agent)
    assert "~/.claude-gone: yes (not found)" in plain, plain
    assert configure.answer_shown(changed) == "yes, but the value changed since"
    monkeypatch.setattr(output, "use_color", lambda: True)
    yellow, reset = output.YELLOW, output.RESET
    shown = configure.folders_text(run, settings, agent)
    assert f"~/.claude-gone: yes {yellow}(not found){reset}" in shown, shown
    assert shown.count(yellow) == 1, shown
    assert configure.answer_shown(changed) == f"yes, {yellow}but the value changed since{reset}"
    # A yes the folder still has, and any other answer, stay plain.
    done = recommended.Current("settings.json", setting.agents[agent.group].value)
    kept = setup.RecommendedOffer(*where, setting, done, True)
    assert configure.answer_shown(kept) == "yes"


def test_a_list_with_nothing_recommended_takes_enter_as_none(box: Sandbox, person: Person) -> None:
    person.answers[r"^Add them\?"] = ["", "n", "a"]
    enter = choose_from_list(box, False, False)
    assert person.asked == [
        f"Add them? 'a' for all, 'n' for none, 'e' to ask for each, {LATER} [a/N/e/s/<days>]: "
    ]
    assert (enter.choice, enter.answers) == ("recommended", {"one": False, "two": False})
    assert choose_from_list(box, False, False).choice == "recommended"
    every = choose_from_list(box, False, False)
    assert (every.choice, every.answers) == ("all", {"one": True, "two": True})


def test_asking_for_each_item_defaults_to_its_recommendation(box: Sandbox, person: Person) -> None:
    # Each item's question offers skip and a reminder too.
    person.answers[r"^Add them\?"] = "e"
    person.answers[r"^Add (one|two|three)\?"] = ["", "", "y"]
    answer = choose_from_list(box, True, False, False)
    assert person.asked[1:] == [
        f"Add one? 'y', 'n', {LATER} [Y/n/s/<days>]: ",
        f"Add two? 'y', 'n', {LATER} [y/N/s/<days>]: ",
        f"Add three? 'y', 'n', {LATER} [y/N/s/<days>]: ",
    ]
    assert (answer.choice, answer.answers) == ("each", {"one": True, "two": False, "three": True})


def test_a_list_can_be_skipped_or_get_a_reminder_whole_or_for_each_item(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    console = shared_module(box, "console")
    person.answers[r"^Add them\?"] = ["s", "7", "e"]
    person.answers[r"^Add (one|two)\?"] = ["s", "x", "30"]
    skipped = choose_from_list(box, True, True)
    assert (skipped.choice, skipped.answers) == ("skip", {"one": "skip", "two": "skip"})
    assert capsys.readouterr().out.endswith("  two\n")
    # A number of days is said back as the date it gives, so a typo shows right away.
    later = choose_from_list(box, True, True)
    week = console.RemindIn(7, date.fromisoformat(in_days(7)))
    assert (later.choice, later.answers) == ("remind", {"one": week, "two": week})
    assert f"Setup asks again from {in_days(7)}.\n" in capsys.readouterr().out
    each = choose_from_list(box, True, True)
    month = console.RemindIn(30, date.fromisoformat(in_days(30)))
    assert (each.choice, each.answers) == ("each", {"one": "skip", "two": month})
    out = capsys.readouterr().out
    assert "Type 'y', 'n', 's', or a number of days, 1 or more." in out, out
    assert f"Setup asks again from {in_days(30)}.\n" in out, out


def test_an_offer_with_a_reminder_keeps_it_at_enter_and_offers_no_skip(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Saying nothing there is Enter, which keeps the reminder, so skip would only end it.
    console = shared_module(box, "console")
    question = r"^Set up this\?"
    person.answers[question] = ["", "s", "n", "2"]
    keep = "the reminder for 2999-01-01"
    assert console.choose_offer("Set up this?", True, keep) == "keep"
    assert person.asked == [
        "Set up this? 'y', 'n', a number of days until setup asks again, or Enter to keep the "
        "reminder for 2999-01-01 [y/n/<days>]: "
    ]
    assert console.choose_offer("Set up this?", True, keep) is False
    assert "Type 'y', 'n', or a number of days, 1 or more." in capsys.readouterr().out
    later = console.choose_offer("Set up this?", True, keep)
    assert later == console.RemindIn(2, date.fromisoformat(in_days(2))), later


def test_a_list_of_one_asks_only_its_items_question(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    person.answers[r"^Add one\?"] = ["", "n", "y", "s", "3"]
    answer = choose_from_list(box, False)
    assert person.asked == [f"Add one? 'y', 'n', {LATER} [y/N/s/<days>]: "]
    assert capsys.readouterr().out == ""
    # Its answer is the choice the list's letters would give, so one item is saved as several
    # would be: the recommendation, typed or by Enter, is All recommended.
    assert (answer.choice, answer.answers) == ("recommended", {"one": False})
    assert choose_from_list(box, False).choice == "recommended"
    every = choose_from_list(box, False)
    assert (every.choice, every.answers) == ("all", {"one": True})
    assert choose_from_list(box, False).choice == "skip"
    assert choose_from_list(box, False).choice == "remind"
    person.answers[r"^Add one\?"] = "n"
    none = choose_from_list(box, True)
    assert (none.choice, none.answers) == ("none", {"one": False})


def test_an_empty_list_asks_nothing(box: Sandbox, person: Person) -> None:
    answer = choose_from_list(box)
    assert person.asked == []
    assert (answer.choice, answer.answers) == ("recommended", {})


def test_a_list_answered_only_partway_gives_no_answer(box: Sandbox, person: Person) -> None:
    person.answers[r"^Add them\?"] = "e"
    person.answers[r"^Add one\?"] = "y"
    # The question about two ends the input, as when a person closes the console.
    assert choose_from_list(box, True, True) is None
    assert person.asked[-1] == f"Add two? 'y', 'n', {LATER} [Y/n/s/<days>]: "
    person.answers.clear()
    assert choose_from_list(box, True, True) is None


def test_setup_asks_no_list_without_a_console(box: Sandbox, person: Person) -> None:
    run = shared_module(box, "setup").Setup(quiet=True, what_if=False)
    assert run.choose_from_list("These items are new:", "Add them?", items(box, True)) is None
    assert person.asked == []


def test_asks_for_the_dev_home_folder_when_none_is_saved(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    saved = json.loads(settings.read_text(encoding="utf-8"))
    content = saved["devHome"]["folder"]
    saved["devHome"]["folder"] = ""
    write_text(settings, json.dumps(saved, indent=2) + "\n")
    person.answers[r"^Your dev-home folder \[.*\]: $"] = content
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 0, out
    assert json.loads(settings.read_text(encoding="utf-8"))["devHome"]["folder"] == content
    assert re.search(r"^SET\s+This PC's settings", out, re.MULTILINE), out


# The question about each Claude Code folder, and about all of them at once.
FOLDERS = (
    r"^Set up Claude Code in them with dev-home's skills and rules\? 'a' for all, 'n' for none, "
    rf"'e' to ask for each, {LATER} \[A/n/e/s/<days>\]: $"
)


def folder_question(folder: Path, hint: str = OFFER) -> str:
    """One folder's question: an offer, in a list asked about one at a time, or in the menu for a
    folder with no answer; or with the hint [Y/n], in the menu for one answered already."""
    return rf"^Set up Claude Code in {re.escape(str(folder))}\? {hint}: $"


# The question about the only Claude Code folder with no answer, after a line naming it.
THIS_FOLDER = rf"^Set up Claude Code in this folder\? {OFFER}: $"


# The one question for Codex, which covers every Codex home, since they all read the same skills:
# an offer while it has no answer, and in the menu once it has one, yes or no.
CODEX = rf"^Set up Codex in every Codex home\? {OFFER}: $"
CODEX_ANSWERED = r"^Set up Codex in every Codex home\? \[Y/n\]: $"


def test_a_first_run_asks_about_updates_each_claude_folder_and_codex(
    box: Sandbox,
    settings: Path,
    person: Person,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # A first run has no local-settings.json yet. Here it must keep testHomeDir, so the run gets
    # settings with no answers instead. Every Claude Code folder setup finds is in one list,
    # ~/.claude included, each recommended, and Codex gets one question for every Codex home,
    # ~/.codex included. A ~/.codex-* folder counts only with Codex's settings or sign-in in it.
    code = shared_module(box, "setup")
    saved = json.loads(settings.read_text(encoding="utf-8"))
    first_run = shared_module(box, "settings").LocalSettings(
        content_dir=saved["devHome"]["folder"], test_home_dir=saved["testHomeDir"]
    )
    monkeypatch.setattr(code, "load_local_settings", lambda: first_run)
    second = box.profile / ".claude-second"
    third = box.profile / ".claude-third"
    second.mkdir()
    third.mkdir()
    work = box.profile / ".codex-work"
    plain = box.profile / ".codex-plain"
    write_text(work / "auth.json", "{}\n")
    plain.mkdir()
    person.answers.update(
        {
            UPDATES: "y",
            FOLDERS: "e",
            folder_question(box.profile / ".claude"): "",
            folder_question(second): "yes",
            folder_question(third): "n",
            CODEX: "",
        }
    )
    try:
        returned = setup_here(box)
        out = capsys.readouterr().out
        written = json.loads(settings.read_text(encoding="utf-8"))
        allowed = json.loads((second / "settings.json").read_text(encoding="utf-8"))
        default = json.loads(
            (box.profile / ".claude" / "settings.json").read_text(encoding="utf-8")
        )
        linked = link_target(second / "skills" / "handoff")
        work_rules = (work / "AGENTS.md").exists()
        work_config = tomllib.loads((work / "config.toml").read_text(encoding="utf-8"))
    finally:
        for folder in (second / "skills", second / "rules"):
            for link in folder.iterdir() if folder.is_dir() else []:
                remove_link(link)
        for folder in (second, third, work, plain):
            shutil.rmtree(folder)
    assert returned == 0, out
    assert any(re.search(FOLDERS, asked) for asked in person.asked), person.asked
    assert sum(1 for asked in person.asked if re.search(CODEX, asked)) == 1, person.asked
    assert re.search(r"^Claude Code folders with no answer yet, one for each ", out, re.M), out
    homes = f"{box.profile / '.codex'}, {work}"
    pattern = rf"^Codex homes: {re.escape(homes)}$"
    assert re.search(pattern, out, re.M), out
    assert ".codex-plain" not in out, out
    assert written["updates"]["installAutomatically"] is True
    # The no is kept, so the folder isn't asked about again.
    assert written["claudeCode"]["folders"] == {
        "~/.claude": {"setUp": True},
        "~/.claude-second": {"setUp": True},
        "~/.claude-third": {"setUp": False},
    }
    # One answer, so every home gets it, and the rules and the config.toml lines.
    assert written["codex"] == {
        "homes": {"~/.codex": {"setUp": True}, "~/.codex-work": {"setUp": True}}
    }
    assert work_rules, out
    assert work_config["sandbox_workspace_write"]["writable_roots"] == [str(box.content)]
    assert written["testHomeDir"] == saved["testHomeDir"]
    assert linked == box.generated / "skills" / "handoff"
    # Each yes approved the settings change its folder or home needs, and the questions said so
    # first.
    assert len(allowed["permissions"]["additionalDirectories"]) == 2
    # A folder other than ~/.claude also keeps ~/.claude's instructions out; ~/.claude doesn't.
    name = box.profile.name
    assert allowed["claudeMdExcludes"] == [
        f"**/{name}/.claude/CLAUDE.md",
        f"**/{name}/.claude/rules/**",
    ], allowed
    assert "claudeMdExcludes" not in default, default
    pattern = (
        r"^SET\s+Claude Code settings in \.claude-second: added dev-home and dev-home-toolkit to "
        r"permissions\.additionalDirectories, and added patterns to claudeMdExcludes that keep the "
        r"CLAUDE\.md and rules in \.claude out of its sessions in .*settings\.json \(new file\)$"
    )
    assert re.search(pattern, out, re.M), out
    # The list, then what a yes does, then the question; and for Codex, the homes first.
    words = " ".join(out.split())
    claude = (
        f"{box.profile / '.claude-third'} A 'yes' sets up dev-home's skills and rules in each. "
        "It also adds your dev-home and dev-home-toolkit folders to "
        "permissions.additionalDirectories in each folder's settings.json, so Claude Code can use "
        "them from any project. In each folder other than .claude, it also adds two patterns to "
        "claudeMdExcludes. Claude Code loads the CLAUDE.md and rules in .claude, the default "
        "account's folder, into a session started anywhere under your user folder, as if they "
        "were the project's own instructions, and the patterns keep them out of that folder's "
        "sessions. A 'no' removes all of that, if it's there. Setup backs up each file first."
    )
    assert claude in words, out
    codex = (
        f"Codex homes: {homes} Every Codex home reads the same skills, so they share one answer. "
        "A 'yes' sets up dev-home's skills and rules in each home. In each home's config.toml, "
        "it also adds your dev-home folder to writable_roots, so Codex can write there from any "
        "project, and raises project_doc_max_bytes to 131072 where it's lower, so Codex reads all "
        "of your rules. It also writes rules/dev-home-toolkit.rules in each Codex home, so Codex "
        "runs dev-home-toolkit's own commands, such as its syncs, outside its sandbox, where your "
        "GitHub sign-in works. A 'no' removes all of that but project_doc_max_bytes, if it's "
        "there. "
        "Setup backs up "
        "each file first."
    )
    assert codex in words, out
    assert not any(re.search(r"change\?", asked) for asked in person.asked), person.asked


def test_enter_at_the_list_of_claude_folders_sets_them_all_up(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Each is recommended, so a first setup is still one Enter.
    saved = json.loads(settings.read_text(encoding="utf-8"))
    del saved["claudeCode"]
    write_text(settings, json.dumps(saved, indent=2) + "\n")
    extra = box.profile / ".claude-extra"
    write_text(extra / "settings.json", "{}\n")
    person.answers[FOLDERS] = ""
    try:
        setup_here(box)
        out = capsys.readouterr().out
        written = json.loads(settings.read_text(encoding="utf-8"))
        linked = link_target(extra / "skills" / "handoff")
    finally:
        for folder in (extra / "skills", extra / "rules"):
            for link in folder.iterdir() if folder.is_dir() else []:
                remove_link(link)
        shutil.rmtree(extra)
    assert written["claudeCode"]["folders"] == {
        "~/.claude": {"setUp": True},
        "~/.claude-extra": {"setUp": True},
    }, out
    assert linked == box.generated / "skills" / "handoff", out


def test_asks_each_question_whose_answer_isnt_saved_yet_then_never_again(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Not a first run: the file is there, but automatic updates have no answer yet, and a Claude
    # folder was made after the first run.
    saved = json.loads(settings.read_text(encoding="utf-8"))
    del saved["updates"]["installAutomatically"]
    write_text(settings, json.dumps(saved, indent=2) + "\n")
    later = box.profile / ".claude-later"
    later.mkdir()
    # A list of one names its folder, says what a yes does, and asks only about that folder. The
    # skills and the preference with no answer are asked about once, too: Enter saves each one's
    # default.
    person.answers.update({UPDATES: "n", THIS_FOLDER: "n", CHANGE_SKILLS: ""})
    try:
        returned = setup_here(box)
        written = json.loads(settings.read_text(encoding="utf-8"))
        asked = list(person.asked)
        again = setup_here(box)
        out = capsys.readouterr().out
    finally:
        shutil.rmtree(later)
    assert returned == 0 and again == 0, out
    # Every run by hand shows the settings menu too.
    questions = [prompt for prompt in person.asked if not re.search(MENU, prompt)]
    assert len(asked) == 4 and re.search(MENU, asked[-1]), asked
    assert questions == asked[:3], person.asked
    default = {"addToAgents": {"$state": "default"}}
    assert written["skills"] == {
        "handoff": {
            **default,
            "preferences": {
                "offerIssues": {"$state": "default"},
                "offerUpdates": {"$state": "default"},
            },
        },
        "knowledge": {**default, "preferences": {"offerCandidates": {"$state": "default"}}},
        "mine": default,
        "pre-commit-change-check": {
            **default,
            "preferences": {"runBeforeCommit": {"$state": "default"}},
        },
        "think-it-through": default,
    }, written
    assert re.search(rf"^Claude Code folder: {re.escape(str(later))}$", out, re.M), out
    assert "A 'yes' sets up dev-home's skills and rules there." in out, out
    assert "A 'no' removes all of that, if it's there." in " ".join(out.split()), out
    assert written["updates"]["installAutomatically"] is False
    assert written["claudeCode"]["folders"] == {
        "~/.claude": {"setUp": True},
        "~/.claude-later": {"setUp": False},
    }


def test_a_number_of_days_at_a_folders_question_saves_a_reminder_and_s_skips(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Until the date, setup leaves the folder as it is and doesn't ask. Skip saves nothing, and
    # ends a reminder that's due, so the folder has no answer again; the run says nothing more.
    later = box.profile / ".claude-later"
    later.mkdir()
    person.answers[THIS_FOLDER] = ["7", "s"]
    try:
        returned = setup_here(box)
        out = capsys.readouterr().out
        written = json.loads(settings.read_text(encoding="utf-8"))
        linked = (later / "skills").exists()
        first = list(person.asked)
        again = setup_here(box)
        second = person.asked[len(first) :]
        due = json.loads(settings.read_text(encoding="utf-8"))
        due["claudeCode"]["folders"]["~/.claude-later"]["setUp"]["on"] = "2000-01-01"
        write_text(settings, json.dumps(due, indent=2) + "\n")
        skipped = setup_here(box)
        skipped_out = capsys.readouterr().out
        left = json.loads(settings.read_text(encoding="utf-8"))
    finally:
        shutil.rmtree(later)
    assert returned == 0 and again == 0 and skipped == 0, out
    assert any(re.search(THIS_FOLDER, asked) for asked in first), first
    assert f"Setup asks again from {in_days(7)}." in out, out
    reminder = {"$state": "remind", "on": in_days(7)}
    assert written["claudeCode"]["folders"]["~/.claude-later"] == {"setUp": reminder}, written
    assert not linked, out
    assert not any(re.search(THIS_FOLDER, asked) for asked in second), second
    assert "~/.claude-later" not in left["claudeCode"]["folders"], left
    assert not re.search(r"^NEW\s+Setup has no answer", skipped_out, re.M), skipped_out


def test_no_answer_about_a_claude_folder_gives_the_new_line_a_sync_gives(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Such as a console closed at the question: nothing is saved, and nothing is wrong.
    later = box.profile / ".claude-later"
    later.mkdir()
    try:
        returned = setup_here(box)
        out = capsys.readouterr().out
        saved = json.loads(settings.read_text(encoding="utf-8"))
    finally:
        shutil.rmtree(later)
    assert returned == 0, out
    assert any(re.search(THIS_FOLDER, asked) for asked in person.asked), person.asked
    pattern = (
        r"^NEW\s+Setup has no answer yet about setting up the Claude Code folder .*\.claude-later, "
        r"so it leaves it as it is\. Answer with /dev-home configure: set it up, no, or remind me "
        r"in N days\. Or run .*setup\.py in a terminal, and it asks\.$"
    )
    assert re.search(pattern, out, re.M), out
    assert "~/.claude-later" not in saved["claudeCode"]["folders"], saved
    # The menu after the questions says the same: setup asked, but has no answer.
    row = (
        r"^\s+7\s+Claude Code folders to set up\s+~/\.claude: yes, ~/\.claude-later: no answer "
        r"yet$"
    )
    assert re.search(row, out, re.M), out


def test_enter_at_the_first_updates_question_follows_the_default(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Saved as the default, not as its value, so a later change of default reaches this PC.
    unanswered_updates(settings)
    person.answers[UPDATES] = ""
    returned = setup_here(box)
    out = capsys.readouterr().out
    written = json.loads(settings.read_text(encoding="utf-8"))
    assert returned == 0, out
    assert any(asked.endswith("(yes) [y/n/D]: ") for asked in person.asked), person.asked
    assert written["updates"]["installAutomatically"] == {"$state": "default"}, written


def test_the_updates_question_says_what_dev_home_toolkit_is_then_asks_by_the_settings_label(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # A blank line, the paragraph broken only at spaces to fit the console, another blank line,
    # then the setting's label as the question, in the words the developer approved.
    unanswered_updates(settings)
    person.echo = True
    person.answers[UPDATES] = "n"
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 0, out
    shown = (
        "\n\n"
        "dev-home-toolkit sets up your dev-home and connects it to Claude Code and Codex. A sync "
        "that finds a\n"
        "new version of dev-home-toolkit can install it right away, or only tell you, so you can "
        "look at it\n"
        "first and install it with update.py.\n"
        "\n"
        "Install dev-home-toolkit updates automatically? 'y', 'n', or 'd' for the default (yes) "
        "[y/n/D]: n\n"
    )
    # The output starts on a line of its own.
    assert shown in "\n" + out, out


def test_with_no_answer_to_the_updates_question_nothing_is_saved(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # The input ends, as when a person closes the console: the question stays unanswered.
    unanswered_updates(settings)
    returned = setup_here(box)
    out = capsys.readouterr().out
    written = json.loads(settings.read_text(encoding="utf-8"))
    assert returned == 0, out
    assert any(re.search(UPDATES, asked) for asked in person.asked), person.asked
    assert "installAutomatically" not in written.get("updates", {}), written


@pytest.mark.parametrize(
    ("saved", "answer", "hint", "written"),
    [
        (None, "", "[y/n/D]", {"$state": "default"}),
        (True, "", "[Y/n/d]", True),
        (False, "", "[y/N/d]", False),
        ({"$state": "default"}, "", "[y/n/D]", {"$state": "default"}),
        (True, "d", "[Y/n/d]", {"$state": "default"}),
        ({"$state": "default"}, "n", "[y/n/D]", False),
        (False, ["maybe", "yes"], "[y/N/d]", True),
    ],
    ids=[
        "nothing saved, Enter",
        "yes saved, Enter",
        "no saved, Enter",
        "default saved, Enter",
        "yes saved, d",
        "default saved, n",
        "an answer it doesn't take",
    ],
)
def test_the_updates_question_takes_yes_no_or_default_and_enter_keeps_a_saved_answer(
    box: Sandbox,
    backups_removed: Path,
    person: Person,
    capsys: pytest.CaptureFixture[str],
    saved: object,
    answer: str | list[str],
    hint: str,
    written: object,
) -> None:
    # Enter never turns a yes or a no into following the default without the person noticing.
    data = json.loads(backups_removed.read_text(encoding="utf-8"))
    data["updates"].pop("installAutomatically", None)
    if saved is not None:
        data["updates"]["installAutomatically"] = saved
    write_text(backups_removed, json.dumps(data, indent=2) + "\n")
    person.answers.update({MENU: ["2", ""], UPDATES: answer})
    returned = setup_here(box, "--configure")
    out = capsys.readouterr().out
    result = json.loads(backups_removed.read_text(encoding="utf-8"))
    assert returned == 0, out
    asked = [prompt for prompt in person.asked if re.search(UPDATES, prompt)]
    assert asked and all(prompt.endswith(f"(yes) {hint}: ") for prompt in asked), asked
    assert result["updates"]["installAutomatically"] == written, result
    assert ("Type 'y', 'n', or 'd'." in out) == isinstance(answer, list), out


def test_a_yes_replaces_a_value_of_the_wrong_kind_that_equals_it_in_python(
    box: Sandbox, backups_removed: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # In Python, 1 == True, but the file needs true: 1 isn't a value the setting takes.
    data = json.loads(backups_removed.read_text(encoding="utf-8"))
    data["updates"]["installAutomatically"] = 1
    write_text(backups_removed, json.dumps(data, indent=2) + "\n")
    person.answers.update({MENU: ["2", ""], UPDATES: "y"})
    setup_here(box, "--configure")
    out = capsys.readouterr().out
    written = json.loads(backups_removed.read_text(encoding="utf-8"))
    assert written["updates"]["installAutomatically"] is True, out


def unanswered_updates(settings: Path) -> None:
    saved = json.loads(settings.read_text(encoding="utf-8"))
    saved.get("updates", {}).pop("installAutomatically", None)
    write_text(settings, json.dumps(saved, indent=2) + "\n")


def test_a_save_keeps_what_a_sync_wrote_while_a_question_waited(
    box: Sandbox,
    settings: Path,
    person: Person,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    unanswered_updates(settings)
    code = shared_module(box, "setup")
    asking = code.Setup.ask_auto_update

    def ask_while_a_sync_writes(run: Any, data: dict[str, Any]) -> object:
        meanwhile = json.loads(settings.read_text(encoding="utf-8"))
        meanwhile["devHome"]["checkEveryHours"] = 6
        write_text(settings, json.dumps(meanwhile, indent=2) + "\n")
        answer: object = asking(run, data)
        return answer

    monkeypatch.setattr(code.Setup, "ask_auto_update", ask_while_a_sync_writes)
    person.answers[UPDATES] = "y"
    returned = setup_here(box)
    out = capsys.readouterr().out
    written = json.loads(settings.read_text(encoding="utf-8"))
    assert returned == 0, out
    assert written["updates"]["installAutomatically"] is True, written
    assert written["devHome"]["checkEveryHours"] == 6, written


def test_setup_by_hand_does_its_work_only_once_a_sync_lets_go_of_its_lock(
    box: Sandbox,
    settings: Path,
    person: Person,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    unanswered_updates(settings)
    person.answers[UPDATES] = "y"
    sync = shared_module(box, "sync")
    monkeypatch.setattr(sync, "LOCK_WAIT_SECONDS", 0)
    git_dir = box.content / ".git"
    assert git_dir.is_dir()
    with sync.one_run_at_a_time(git_dir) as owned:
        assert owned
        waited = setup_here(box)
        unsaved = json.loads(settings.read_text(encoding="utf-8"))
        # A sync runs setup while it holds the lock, so that setup works without taking it.
        with layouts_checked(box):
            held = shared_module(box, "setup").main([], sync_holds_lock=True)
    out = capsys.readouterr().out
    saved = json.loads(settings.read_text(encoding="utf-8"))
    assert waited == 1, out
    pattern = r"^PROBLEM\s+Setup changed nothing: a sync, or an update, has been using dev-home"
    assert re.search(pattern, out, re.M), out
    assert "installAutomatically" not in unsaved.get("updates", {}), unsaved
    assert held == 0, out
    assert saved["updates"]["installAutomatically"] is True, saved


def test_a_run_by_hand_asks_everything_before_its_work_which_holds_the_sync_lock(
    box: Sandbox,
    settings: Path,
    person: Person,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # The questions and the menu, in that order, with the lock free, so no sync waits on a person;
    # then the work, holding it, the settings file the folder's yes approved included, since a
    # sync writes it too.
    unanswered_updates(settings)
    path = box.profile / ".claude" / "settings.json"
    before = path.read_bytes()
    write_text(path, "{}\n")
    sync = shared_module(box, "sync")
    code = shared_module(box, "setup")
    monkeypatch.setattr(sync, "LOCK_WAIT_SECONDS", 0)
    events: list[str] = []

    def lock_held() -> bool:
        with sync.one_run_at_a_time(box.content / ".git") as owned:
            return not owned

    def answering(event: str, answer: str) -> Callable[[str], str]:
        def answer_it(prompt: str) -> str:
            events.append(f"{event}, lock held: {lock_held()}")
            return answer

        return answer_it

    making_the_link = code.Setup.sync_python_link

    def python_link(run: Any, *args: Any, **kwargs: Any) -> None:
        events.append(f"work, lock held: {lock_held()}")
        making_the_link(run, *args, **kwargs)

    writing = code.write_settings_file

    def write_file(file: Path, *args: Any, **kwargs: Any) -> str:
        if file == path:
            events.append(f"settings file, lock held: {lock_held()}")
        written: str = writing(file, *args, **kwargs)
        return written

    monkeypatch.setattr(code.Setup, "sync_python_link", python_link)
    monkeypatch.setattr(code, "write_settings_file", write_file)
    person.answers.update(
        {
            UPDATES: answering("updates", "y"),
            MENU: answering("menu", ""),
        }
    )
    try:
        returned = setup_here(box)
        out = capsys.readouterr().out
    finally:
        path.write_bytes(before)
        for backup in path.parent.glob("settings.json.bak-*"):
            backup.unlink()
    assert returned == 0, out
    assert events == [
        "updates, lock held: False",
        "menu, lock held: False",
        "work, lock held: True",
        "settings file, lock held: True",
    ], events
    assert json.loads(settings.read_text(encoding="utf-8"))["updates"]["installAutomatically"]


@pytest.mark.skipif(sys.platform != "win32", reason="only Windows refuses to replace an open file")
def test_an_answer_that_cant_be_saved_leaves_the_old_settings_whole(
    box: Sandbox,
    settings: Path,
    person: Person,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Saved by swapping in a new copy, so a save that can't finish, here because another program
    # holds the file open, leaves the old file as it was rather than half written.
    monkeypatch.setattr(shared_module(box, "settings_files"), "REPLACE_WAIT_SECONDS", 0.2)
    saved = json.loads(settings.read_text(encoding="utf-8"))
    saved.get("updates", {}).pop("installAutomatically", None)
    write_text(settings, json.dumps(saved, indent=2) + "\n")
    before = settings.read_bytes()
    person.answers[UPDATES] = "n"
    with settings.open("rb"):
        returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 1, out
    assert re.search(r"^PROBLEM\s+Could not save this PC's settings", out, re.M), out
    assert settings.read_bytes() == before
    left = sorted(entry.name for entry in settings.parent.glob("local-settings.json*"))
    assert left == ["local-settings.json"], "no backup and no new file left beside it"


SET_ASIDE = r"^Set it aside and answer the questions again\? \[Y/n\]: $"


def test_at_a_console_settings_in_the_older_layout_are_set_aside_and_asked_again(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Only testHomeDir comes along, so the run still uses the test profile.
    saved = json.loads(settings.read_text(encoding="utf-8"))
    content = saved["devHome"]["folder"]
    old = {"contentDir": content, "autoUpdate": True, "testHomeDir": saved["testHomeDir"]}
    old_text = json.dumps(old, indent=2) + "\n"
    write_text(settings, old_text)
    person.echo = True
    folder = r"^Your dev-home folder \[.*\]: $"
    person.answers.update(
        {SET_ASIDE: "", folder: content, UPDATES: "n", THIS_FOLDER: "", CODEX: ""}
    )
    try:
        returned = setup_here(box)
        out = capsys.readouterr().out
        written = json.loads(settings.read_text(encoding="utf-8"))
        backups = list(settings.parent.glob("local-settings.json.bak-*"))
        kept = [backup.read_text(encoding="utf-8") for backup in backups]
    finally:
        for backup in settings.parent.glob("local-settings.json.bak-*"):
            backup.unlink()
    assert returned == 0, out
    assert re.search(r"^SET\s+The old settings, set aside: .*local-settings\.json\.bak-", out, re.M)
    assert kept == [old_text], kept
    # Each question stands apart, after a blank line, or after a paragraph that does.
    for question in (SET_ASIDE, folder, UPDATES, THIS_FOLDER, CODEX):
        assert line_above(out, person.asked, question) == "", (question, out)
    paragraphs = [
        "dev-home is your private repo for handoffs and a knowledge base. Setup needs its folder "
        "on this PC: where it is now, or where it should go. Press Enter to accept the suggestion "
        "in brackets.",
        "dev-home-toolkit sets up your dev-home and connects it to Claude Code and Codex. A sync "
        "that finds a new version of dev-home-toolkit can install it right away, or only tell "
        "you, so you can look at it first and install it with update.py.",
    ]
    # Each between blank lines, broken to fit the console.
    shown = {" ".join(block.split()): block for block in out.split("\n\n")}
    assert all(paragraph in shown for paragraph in paragraphs), out
    lines = [line for paragraph in paragraphs for line in shown[paragraph].split("\n")]
    assert len(lines) > len(paragraphs) and all(len(line) <= 100 for line in lines), lines
    # Each skill but dev-home, which is always added, is new to the settings.
    unanswered = {"addToAgents": {"$state": "unanswered"}}
    assert written == {
        "schemaVersion": 1,
        "testHomeDir": saved["testHomeDir"],
        "devHome": {"folder": content},
        "updates": {"installAutomatically": False},
        "claudeCode": {"folders": {"~/.claude": {"setUp": True}}},
        "codex": {"homes": {"~/.codex": {"setUp": True}}},
        "skills": {
            "handoff": unanswered,
            "knowledge": unanswered,
            "mine": unanswered,
            "pre-commit-change-check": unanswered,
            "think-it-through": unanswered,
        },
    }, written


def test_at_a_console_a_no_to_setting_the_older_settings_aside_stops(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    saved = json.loads(settings.read_text(encoding="utf-8"))
    old_text = json.dumps({"contentDir": "x", "testHomeDir": saved["testHomeDir"]}) + "\n"
    write_text(settings, old_text)
    person.answers[SET_ASIDE] = "n"
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 1, out
    assert re.search(r"^PROBLEM\s+Stopped: .*local-settings\.json is in an older layout", out, re.M)
    assert settings.read_text(encoding="utf-8") == old_text
    assert not list(settings.parent.glob("local-settings.json.bak-*"))


NOT_A_DEV_HOME = r"^Your dev-home folder, or Enter to stop: $"


def test_at_a_console_asks_again_for_a_folder_that_isnt_a_dev_home(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    project = box.root / "console-project"
    write_text(project / "README.md", "# a project\n")
    content = json.loads(settings.read_text(encoding="utf-8"))["devHome"]["folder"]
    person.answers[NOT_A_DEV_HOME] = content
    returned = setup_here(box, "--content-dir", str(project))
    out = capsys.readouterr().out
    assert returned == 0, out
    words = " ".join(out.split())
    assert re.search(r"console-project doesn't look like a dev-home: it has no ", words), out
    assert json.loads(settings.read_text(encoding="utf-8"))["devHome"]["folder"] == content


def test_at_a_console_enter_stops_at_a_folder_that_isnt_a_dev_home(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    project = box.root / "console-project-too"
    write_text(project / "README.md", "# a project\n")
    before = settings.read_text(encoding="utf-8")
    person.answers[NOT_A_DEV_HOME] = ""
    returned = setup_here(box, "--content-dir", str(project))
    out = capsys.readouterr().out
    assert returned == 1, out
    pattern = r"^PROBLEM\s+Stopped: .*console-project-too doesn't look like a dev-home\."
    assert re.search(pattern, out, re.M), out
    assert settings.read_text(encoding="utf-8") == before


def test_a_folder_chosen_in_the_menu_is_checked_before_anything_is_saved(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    project = box.root / "menu-project"
    write_text(project / "README.md", "# a project\n")
    before = settings.read_text(encoding="utf-8")
    person.echo = True
    person.answers.update(
        {MENU: ["1", ""], r"^Your dev-home folder \[.*\]: $": str(project), NOT_A_DEV_HOME: ""}
    )
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 1, out
    pattern = r"^PROBLEM\s+Stopped: .*menu-project doesn't look like a dev-home\."
    assert re.search(pattern, out, re.M), out
    # Asked after the menu, so it stands apart from the menu's question, and its own paragraph
    # does too.
    above = r"\n\n\S*menu-project[ \n]doesn't[ \n]look[ \n]like[ \n]a[ \n]dev-home:[ \n]"
    assert re.search(above, out), out
    assert line_above(out, person.asked, NOT_A_DEV_HOME) == "", out
    assert settings.read_text(encoding="utf-8") == before


# How many copies of dev-home are in active use, asked of a dev-home of the test's own.

ELSEWHERE = r"^Is dev-home in active use anywhere besides this PC, .*\? \[y/n\]: $"
# The same question, with dev-home.json's answer, several or one, as its default.
ELSEWHERE_YES = ELSEWHERE.replace(r"\[y/n\]", r"\[Y/n\]")
ELSEWHERE_NO = ELSEWHERE.replace(r"\[y/n\]", r"\[y/N\]")
RETIRED = r"^Have all the other copies been retired, .*\? \[y/N\]: $"
SAVE_COPIES = r"Save it, commit it, and push it to GitHub\? \[y/N\]: $"


def own_dev_home(box: Sandbox, name: str, copies: str | None) -> tuple[Path, Path]:
    """A dev-home with a remote of its own, and dev-home.json's text, if any. Returns both."""
    remote = box.root / f"{name}.git"
    home = box.root / name
    git("init", "--quiet", "--bare", "-b", "main", str(remote))
    git("clone", "--quiet", str(remote), str(home))
    git("-C", str(home), "config", "commit.gpgsign", "false")
    write_text(home / "rules" / "_all-agents" / "mine" / "my-rules.md", "# My rules\n")
    write_text(home / "knowledge" / "README.md", "# Knowledge base\n")
    if copies is not None:
        write_text(home / "dev-home.json", copies)
    git("-C", str(home), "add", "--all")
    git("-C", str(home), "commit", "--quiet", "-m", "test: dev-home")
    git("-C", str(home), "push", "--quiet", "-u", "origin", "main")
    return home, remote


def check_copies(
    box: Sandbox,
    home: Path,
    *,
    quiet: bool = False,
    first_setup: bool = False,
    cloned: bool = False,
    created: bool = False,
) -> int:
    """Asks setup's question about copies for one dev-home, shows the change, and makes it, as
    a run of setup does in its questions, its changes to confirm, and its work. Returns setup's
    exit code."""
    run = shared_module(box, "setup").Setup(quiet=quiet, what_if=False)
    run.cloned = cloned
    run.created = created
    settings = shared_module(box, "settings").LocalSettings(content_dir=str(home))
    run.ask_about_copies(settings, home, first_setup=first_setup)
    run.confirm_copies(home)
    run.write_copies(home)
    returned: int = run.finish()
    return returned


def test_asks_how_many_copies_with_no_default_then_commits_and_pushes_the_answer(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    home, remote = own_dev_home(box, "copies-unanswered", None)
    # Enter has no default, so the question comes again, right after saying what to type.
    person.echo = True
    person.answers.update({ELSEWHERE: ["", "y"], SAVE_COPIES: "y"})
    returned = check_copies(box, home)
    out = capsys.readouterr().out
    assert returned == 0, out
    assert sum(1 for asked in person.asked if re.search(ELSEWHERE, asked)) == 2, person.asked
    question = (
        "Is dev-home in active use anywhere besides this PC, such as on another PC or in a cloud "
        "session? [y/n]: "
    )
    shown = (
        "\n\n"
        "dev-home can live on one PC (single-PC mode), as a private backup with its history on "
        "GitHub, or be\n"
        "used from several (multi-PC mode), which then check GitHub before each command.\n"
        "\n"
        f"{question}\n"
        "Type 'y' or 'n'.\n"
        f"{question}y\n"
        "\n"
        "CHANGE "
    )
    # The output starts on a line of its own.
    assert shown in "\n" + out, out
    assert json.loads((home / "dev-home.json").read_text(encoding="utf-8")) == {
        "schemaVersion": 1,
        "multiMachine": True,
    }
    assert re.search(r'^\s+\+\s+"multiMachine": true', out, re.M), out
    subjects = git("-C", str(remote), "log", "-1", "--format=%s")
    assert subjects == [on_this_pc(box, "dev-home: several active copies")], subjects
    assert re.search(r"On each other copy, run /dev-home sync", out), out


def test_a_no_to_saving_the_copies_answer_leaves_dev_home_as_it_is(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    home, remote = own_dev_home(box, "copies-not-saved", None)
    person.answers.update({ELSEWHERE: "n", SAVE_COPIES: "n"})
    returned = check_copies(box, home)
    out = capsys.readouterr().out
    assert returned == 1, out
    assert not (home / "dev-home.json").exists()
    assert re.search(r"^PROBLEM\s+.*dev-home\.json was left as it is\.", out, re.M), out
    assert git("-C", str(remote), "log", "-1", "--format=%s") == ["test: dev-home"]


def test_a_typo_at_saving_the_copies_answer_asks_again(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # A typo isn't taken as a no, which would leave the file as it is until setup runs again.
    home, remote = own_dev_home(box, "copies-typo", None)
    person.answers.update({ELSEWHERE: "n", SAVE_COPIES: ["yy", "y"]})
    returned = check_copies(box, home)
    out = capsys.readouterr().out
    assert returned == 0, out
    assert sum(1 for asked in person.asked if re.search(SAVE_COPIES, asked)) == 2, person.asked
    assert "Type 'y' or 'n'." in out, out
    assert json.loads((home / "dev-home.json").read_text(encoding="utf-8")) == {
        "schemaVersion": 1,
        "multiMachine": False,
    }
    subjects = git("-C", str(remote), "log", "-1", "--format=%s")
    assert subjects == [on_this_pc(box, "dev-home: one active copy")], subjects


@pytest.mark.parametrize("answer", ["y", "n", ""], ids=["y", "n", "Enter"])
def test_asks_which_toolkit_dev_home_uses_when_its_files_come_from_another(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str], answer: str
) -> None:
    files = shared_module(box, "dev_home_files")
    ours = files.this_toolkit()
    theirs = files.Version(ours.number, "0" * 12)
    text = files.settings_text({"schemaVersion": 1, "multiMachine": True}, theirs)
    home, remote = own_dev_home(box, f"another-toolkit-{answer or 'enter'}", text)
    question = r"^Use this PC's dev-home-toolkit for this dev-home from now on\? \[y/N\]: $"
    person.answers.update({question: answer})
    run = shared_module(box, "setup").Setup(quiet=False, what_if=False)
    run.ask_about_toolkit(home)
    run.sync_dev_home_files(home)
    returned = run.finish()
    out = capsys.readouterr().out
    assert any(re.search(question, asked) for asked in person.asked), person.asked
    saved = json.loads((home / "dev-home.json").read_text(encoding="utf-8"))["files"]
    subjects = git("-C", str(remote), "log", "-1", "--format=%s")
    if answer == "y":
        assert returned == 0 and saved == ours.entry, out
        listed = "README.md, .gitignore, and .gitattributes"
        assert subjects == [on_this_pc(box, f"dev-home: update {listed}")], subjects
    else:
        assert returned == 1 and saved == theirs.entry, out
        assert subjects == ["test: dev-home"], subjects
        assert "come from a different dev-home-toolkit than this PC's" in out, out


@pytest.mark.parametrize(
    ("answer", "several"), [("y", True), ("n", False), ("", False)], ids=["y", "n", "Enter"]
)
def test_after_a_clone_set_to_one_copy_asks_with_one_as_the_default(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str], answer: str, several: bool
) -> None:
    text = '{"schemaVersion": 1, "multiMachine": false, "x": 1}\n'
    home, remote = own_dev_home(box, f"copies-cloned-{answer or 'enter'}", text)
    person.answers.update({ELSEWHERE_NO: answer, SAVE_COPIES: "y"})
    returned = check_copies(box, home, cloned=True)
    out = capsys.readouterr().out
    assert returned == 0, out
    assert any(re.search(ELSEWHERE_NO, asked) for asked in person.asked), person.asked
    saved = json.loads((home / "dev-home.json").read_text(encoding="utf-8"))
    # A key setup doesn't know is kept.
    assert saved == {"schemaVersion": 1, "multiMachine": several, "x": 1}, saved
    subjects = git("-C", str(remote), "log", "--format=%s")
    assert (subjects[0] == on_this_pc(box, "dev-home: several active copies")) == several, subjects
    # Without a change, nothing is shown or asked about saving.
    assert any(re.search(SAVE_COPIES, asked) for asked in person.asked) == several


def test_an_answered_dev_home_is_asked_nothing(box: Sandbox, person: Person) -> None:
    home, _ = own_dev_home(box, "copies-answered", '{"schemaVersion": 1, "multiMachine": false}\n')
    assert check_copies(box, home) == 0
    assert person.asked == []


def test_a_first_setup_asks_with_dev_home_jsons_answer_as_the_default(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Adding a PC is when the answer most often changes. Enter keeps several copies.
    text = '{"schemaVersion": 1, "multiMachine": true}\n'
    home, remote = own_dev_home(box, "copies-first-setup", text)
    person.answers[ELSEWHERE_YES] = ""
    returned = check_copies(box, home, first_setup=True)
    out = capsys.readouterr().out
    assert returned == 0, out
    assert any(re.search(ELSEWHERE_YES, asked) for asked in person.asked), person.asked
    assert (home / "dev-home.json").read_text(encoding="utf-8") == text
    assert git("-C", str(remote), "log", "-1", "--format=%s") == ["test: dev-home"]


@pytest.mark.parametrize(("retired", "several"), [("y", False), ("n", True)])
def test_a_first_setup_that_says_one_copy_asks_whether_the_others_are_retired(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str], retired: str, several: bool
) -> None:
    # Such as a new PC that replaces one being retired.
    text = '{"schemaVersion": 1, "multiMachine": true}\n'
    home, remote = own_dev_home(box, f"copies-replacing-{retired}", text)
    person.answers.update({ELSEWHERE_YES: "n", RETIRED: retired, SAVE_COPIES: "y"})
    returned = check_copies(box, home, first_setup=True)
    out = capsys.readouterr().out
    assert returned == 0, out
    saved = json.loads((home / "dev-home.json").read_text(encoding="utf-8"))
    assert saved["multiMachine"] is several, saved
    subjects = git("-C", str(remote), "log", "-1", "--format=%s")
    one = on_this_pc(box, "dev-home: one active copy")
    assert subjects == ["test: dev-home" if several else one], subjects


def test_a_dev_home_this_run_created_is_asked_nothing_even_on_a_first_setup(
    box: Sandbox, person: Person
) -> None:
    # Nothing else can be using a dev-home that was just created.
    text = '{"schemaVersion": 1, "multiMachine": false}\n'
    home, _ = own_dev_home(box, "copies-created", text)
    assert check_copies(box, home, first_setup=True, created=True) == 0
    assert person.asked == []


def test_a_dev_home_json_that_changes_after_its_change_is_shown_is_left_as_it_is(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Such as a sync bringing in another copy's answer while setup's questions wait.
    home, remote = own_dev_home(box, "copies-changed-meanwhile", None)
    path = home / "dev-home.json"
    meanwhile = '{"schemaVersion": 1, "multiMachine": false}\n'

    def yes_after_a_sync(prompt: str) -> str:
        write_text(path, meanwhile)
        return "y"

    person.answers.update({ELSEWHERE: "y", SAVE_COPIES: yes_after_a_sync})
    returned = check_copies(box, home)
    out = capsys.readouterr().out
    assert returned == 1, out
    pattern = r"^PROBLEM\s+.*dev-home\.json changed after setup showed its change"
    assert re.search(pattern, out, re.M), out
    assert path.read_text(encoding="utf-8") == meanwhile
    assert git("-C", str(remote), "log", "-1", "--format=%s") == ["test: dev-home"]


def test_an_older_dev_home_json_is_asked_again_and_rewritten_in_place(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Its old answer is the default, so Enter keeps it, and git has the old file.
    home, remote = own_dev_home(box, "copies-older", '{"multiMachine": false, "x": 1}\n')
    person.echo = True
    person.answers.update({ELSEWHERE_NO: "", SAVE_COPIES: "y"})
    returned = check_copies(box, home)
    out = capsys.readouterr().out
    assert returned == 0, out
    # Saying so stands apart from what came before, and so does the question after it. The note
    # is broken only at spaces, wherever its path leaves them.
    words = (
        "dev-home.json is in an older layout. Setup asks its question again, with its old answer "
        "as the default, then rewrites it."
    )
    note = r"[ \n]".join(re.escape(word) for word in words.split())
    assert re.search(rf"\n\n\S*{note}\n\ndev-home can live on one PC ", "\n" + out), out
    assert line_above(out, person.asked, ELSEWHERE_NO) == "", out
    saved = json.loads((home / "dev-home.json").read_text(encoding="utf-8"))
    assert saved == {"schemaVersion": 1, "multiMachine": False, "x": 1}, saved
    assert sorted(entry.name for entry in home.glob("dev-home.json*")) == ["dev-home.json"]
    subjects = git("-C", str(remote), "log", "-1", "--format=%s")
    assert subjects == [on_this_pc(box, "dev-home: one active copy")], subjects


@pytest.mark.parametrize(
    ("text", "said"),
    [
        (
            '{"multiMachine": false}\n',
            r"is in an older layout, without a schemaVersion, so each sync checks GitHub every "
            r"time\. Run .*setup\.py in a terminal: it asks its question again",
        ),
        (
            '{"schemaVersion": 2, "multiMachine": false}\n',
            r"has a schemaVersion this dev-home-toolkit doesn't know, perhaps written by a newer "
            r"one on another copy, so setup left it alone",
        ),
    ],
    ids=["older layout", "newer layout"],
)
def test_a_quiet_run_leaves_a_dev_home_json_in_another_layout_alone(
    box: Sandbox, capsys: pytest.CaptureFixture[str], text: str, said: str
) -> None:
    name = "copies-quiet-" + ("older" if "schemaVersion" not in text else "newer")
    home, _ = own_dev_home(box, name, text)
    returned = check_copies(box, home, quiet=True)
    out = capsys.readouterr().out
    assert returned == 1, out
    assert re.search(rf"^PROBLEM\s+.*{said}", out, re.M), out
    assert (home / "dev-home.json").read_text(encoding="utf-8") == text


@pytest.mark.skipif(sys.platform != "win32", reason="only Windows refuses to replace an open file")
def test_a_copies_answer_that_cant_be_saved_leaves_dev_home_as_it_is(
    box: Sandbox,
    person: Person,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(shared_module(box, "settings_files"), "REPLACE_WAIT_SECONDS", 0.2)
    text = '{"schemaVersion": 1, "multiMachine": false}\n'
    home, remote = own_dev_home(box, "copies-held-open", text)
    path = home / "dev-home.json"
    before = path.read_bytes()
    person.answers.update({ELSEWHERE_NO: "y", SAVE_COPIES: "y"})
    with path.open("rb"):
        returned = check_copies(box, home, cloned=True)
    out = capsys.readouterr().out
    assert returned == 1, out
    assert re.search(r"^PROBLEM\s+Could not write .*dev-home\.json\. ", out, re.M), out
    assert path.read_bytes() == before
    assert sorted(entry.name for entry in home.glob("dev-home.json*")) == ["dev-home.json"]
    assert git("-C", str(remote), "log", "-1", "--format=%s") == ["test: dev-home"]


# --configure's menu at a console.

MENU = r"^Number to change, 'a' to go through them all, or Enter to go on: $"
# The menu's question about ~/.claude, which the sandbox answers yes.
ANSWERED_CLAUDE = r"^Set up Claude Code in .*\.claude\? \[Y/n\]: $"
UPDATE_HOURS = r"^Check GitHub for dev-home-toolkit updates every how many hours .*\[24\]: $"
CONTENT_HOURS = r"^Check GitHub for dev-home's changes every how many hours .*\[12\]: $"
RULES_WARNING = r"^Warn when your rules for one agent on this PC pass how many KiB .*\[32\]: $"
CODEX_LIMIT = r"^Codex's instruction limit, in how many KiB \[128\]: $"


@pytest.fixture
def backups_removed(settings: Path) -> Iterator[Path]:
    yield settings
    for backup in settings.parent.glob("local-settings.json.bak-*"):
        backup.unlink()


def test_the_menu_changes_the_setting_picked_and_keeps_a_backup(
    box: Sandbox, backups_removed: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    person.answers.update({MENU: ["12", "2", ""], UPDATES: "y"})
    person.echo = True
    returned = setup_here(box, "--configure")
    out = capsys.readouterr().out
    assert returned == 0, out
    assert "dev-home-toolkit settings" in out and "Shared by every copy of dev-home" in out, out
    # A number out of range gets its reply right under the answer, and the question again right
    # under the reply, without the menu shown again; a question shows the menu again after it.
    prompt = "Number to change, 'a' to go through them all, or Enter to go on: "
    exchange = (
        f"{prompt}12\nType a number from 1 to 11, or 'a', or press Enter to go on.\n{prompt}2\n"
    )
    assert exchange in out, out
    assert out.splitlines().count("dev-home-toolkit settings") == 2, out
    saved = json.loads(backups_removed.read_text(encoding="utf-8"))
    assert saved["updates"]["installAutomatically"] is True, saved
    assert re.search(r"^SET\s+This PC's settings: .* Backup of the old file: ", out, re.M), out


def test_the_menu_goes_through_every_setting_with_its_answer_as_the_default(
    box: Sandbox, backups_removed: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Enter keeps each answer, except the update check's hours, set to 6, and the rules warning,
    # set to 48 KiB.
    content = json.loads(backups_removed.read_text(encoding="utf-8"))["devHome"]["folder"]
    person.echo = True
    person.answers.update(
        {
            MENU: ["a", ""],
            r"^Your dev-home folder \[.*\]: $": "",
            UPDATES: "",
            UPDATE_HOURS: ["six", "6"],
            CONTENT_HOURS: "",
            RULES_WARNING: ["48 KiB", "48"],
            CODEX_LIMIT: "",
            ANSWERED_CLAUDE: "",
            CODEX_ANSWERED: "",
            ELSEWHERE_YES: "",
        }
    )
    returned = setup_here(box, "--configure")
    out = capsys.readouterr().out
    saved = json.loads(backups_removed.read_text(encoding="utf-8"))
    assert returned == 0, out
    assert "Type a whole number of hours: 0 or more." in out, out
    assert "Type a whole number of KiB: 0 or more." in out, out
    # Each question stands apart, after a blank line, or after a paragraph that does, and is asked
    # again right after an answer it doesn't take.
    questions = (
        r"^Your dev-home folder \[.*\]: $",
        UPDATES,
        UPDATE_HOURS,
        CONTENT_HOURS,
        RULES_WARNING,
        CODEX_LIMIT,
        ANSWERED_CLAUDE,
        CODEX_ANSWERED,
        ELSEWHERE_YES,
    )
    for question in questions:
        assert line_above(out, person.asked, question) == "", (question, out)
    hours = (
        "Check GitHub for dev-home-toolkit updates every how many hours (0 for every sync) [24]: "
    )
    assert f"\n\n{hours}six\nType a whole number of hours: 0 or more.\n{hours}6\n" in out, out
    # A paragraph is broken only at spaces to fit the console.
    codex = (
        "Codex reads AGENTS.md, from its home and the project's folders together, up to this "
        "size, and leaves"
    )
    assert re.search(rf"^{re.escape(codex)}$", out, re.M), out
    assert saved["updates"]["checkEveryHours"] == 6, saved
    assert saved["rules"] == {"warnAboveKiB": 48}, saved
    assert any(re.search(CODEX_LIMIT, p) for p in person.asked), person.asked
    assert "checkEveryHours" not in saved["devHome"], saved
    assert saved["devHome"]["folder"] == content, saved
    assert saved["updates"]["installAutomatically"] is False, saved
    assert saved["claudeCode"]["folders"] == {"~/.claude": {"setUp": True}}, saved
    assert saved["codex"] == {"homes": {"~/.codex": {"setUp": True}}}, saved
    # Each is answered already, so it's asked yes or no: a reminder is only for no answer yet.
    assert any(re.search(ANSWERED_CLAUDE, p) for p in person.asked), person.asked
    assert any(re.search(CODEX_ANSWERED, p) for p in person.asked), person.asked


def test_the_menu_answers_codex_once_for_every_home(
    box: Sandbox, backups_removed: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # A home that's gone is offered for removal first, as a Claude Code folder is.
    gone = box.profile / ".codex-gone"
    with profile_kept(box):
        start = json.loads(backups_removed.read_text(encoding="utf-8"))
        start["codex"]["homes"]["~/.codex-gone"] = {"setUp": True}
        write_text(backups_removed, json.dumps(start, indent=2) + "\n")
        remove = rf"^{re.escape(str(gone))} no longer exists\. Remove it from the settings\? "
        remove += r"\[y/N\]: $"
        person.echo = True
        person.answers.update({MENU: ["8", ""], remove: "y", CODEX_ANSWERED: "n"})
        returned = setup_here(box, "--configure")
        out = capsys.readouterr().out
        saved = json.loads(backups_removed.read_text(encoding="utf-8"))
    assert returned == 0, out
    row = r"^\s+8\s+Codex homes to set up\s+~/\.codex: yes, ~/\.codex-gone: yes \(not found\)$"
    assert re.search(row, out, re.M), out
    asked = [p for p in person.asked if re.search(remove, p) or re.search(CODEX_ANSWERED, p)]
    assert len(asked) == 2 and re.search(remove, asked[0]), person.asked
    assert line_above(out, person.asked, remove) == "", out
    assert saved["codex"] == {"homes": {"~/.codex": {"setUp": False}}}, saved


def test_the_codex_question_says_the_limit_just_chosen_in_the_menu(
    box: Sandbox, backups_removed: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # What a yes does is said from the settings as they stand in the menu, which the yes writes.
    with profile_kept(box):
        person.echo = True
        person.answers.update({MENU: ["6", "8", ""], CODEX_LIMIT: "256", CODEX_ANSWERED: ""})
        returned = setup_here(box, "--configure")
        out = capsys.readouterr().out
        config = tomllib.loads((box.profile / ".codex" / "config.toml").read_text(encoding="utf-8"))
    assert returned == 0, out
    assert "raises project_doc_max_bytes to 262144 where" in " ".join(out.split()), out
    assert config["project_doc_max_bytes"] == 262144, out


def test_no_answer_about_codex_leaves_every_home_as_it_is(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Such as a console closed at the question: nothing is saved, so the next run asks again, and
    # the NEW line a sync would print says so. Nothing is wrong, so it's no PROBLEM.
    unanswered = json.loads(settings.read_text(encoding="utf-8"))
    del unanswered["codex"]
    write_text(settings, json.dumps(unanswered, indent=2) + "\n")
    person.answers[MENU] = ""
    returned = setup_here(box)
    out = capsys.readouterr().out
    saved = json.loads(settings.read_text(encoding="utf-8"))
    assert returned == 0, out
    assert any(re.search(CODEX, asked) for asked in person.asked), person.asked
    pattern = (
        r"^NEW\s+Setup has no answer yet about setting up Codex, so it leaves the Codex home "
        r".*\.codex as it is\. Answer with /dev-home configure: set it up, no, or remind me in N "
        r"days\. Or run .*setup\.py in a terminal, and it asks\.$"
    )
    assert re.search(pattern, out, re.M), out
    assert "codex" not in saved, saved


def test_a_number_of_days_at_the_codex_question_saves_one_reminder_for_every_home(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    unanswered = json.loads(settings.read_text(encoding="utf-8"))
    del unanswered["codex"]
    write_text(settings, json.dumps(unanswered, indent=2) + "\n")
    work = box.profile / ".codex-work"
    write_text(work / "auth.json", "{}\n")
    person.answers[CODEX] = "7"
    try:
        returned = setup_here(box)
        out = capsys.readouterr().out
        saved = json.loads(settings.read_text(encoding="utf-8"))
        work_rules = (work / "AGENTS.md").exists()
    finally:
        shutil.rmtree(work)
    reminder = {"setUp": {"$state": "remind", "on": in_days(7)}}
    assert returned == 0, out
    assert saved["codex"] == {"homes": {"~/.codex": reminder, "~/.codex-work": reminder}}, saved
    assert not work_rules, out
    assert not re.search(r"^NEW\s+Setup has no answer", out, re.M), out


def test_the_menu_shows_a_folders_reminder_and_enter_keeps_it(
    box: Sandbox, backups_removed: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # A reminder is an answer, so Enter keeps it, as it keeps a yes or a no. A yes later takes the
    # reminder's place, in the same entry, which the save puts in order, ~/.claude first.
    later = box.profile / ".claude-later"
    later.mkdir()
    start = json.loads(backups_removed.read_text(encoding="utf-8"))
    reminder = {"$state": "remind", "on": "2999-01-01"}
    folders = start["claudeCode"]["folders"]
    start["claudeCode"]["folders"] = {"~/.claude-later": {"setUp": reminder}, **folders}
    write_text(backups_removed, json.dumps(start, indent=2) + "\n")
    keep = (
        rf"^Set up Claude Code in {re.escape(str(later))}\? 'y', 'n', a number of days until "
        r"setup asks again, or Enter to keep the reminder for 2999-01-01 \[y/n/<days>\]: $"
    )
    person.answers.update({MENU: ["7", "7", ""], ANSWERED_CLAUDE: ["", ""], keep: ["", "y"]})
    try:
        returned = setup_here(box, "--configure")
        out = capsys.readouterr().out
        saved = json.loads(backups_removed.read_text(encoding="utf-8"))
    finally:
        for folder in (later / "skills", later / "rules"):
            for link in folder.iterdir() if folder.is_dir() else []:
                remove_link(link)
        shutil.rmtree(later)
    assert returned == 0, out
    row = (
        r"^\s+7\s+Claude Code folders to set up\s+~/\.claude: yes, ~/\.claude-later: remind me "
        r"on 2999-01-01$"
    )
    assert re.search(row, out, re.M), out
    assert sum(1 for asked in person.asked if re.search(keep, asked)) == 2, person.asked
    assert saved["claudeCode"]["folders"] == {
        "~/.claude-later": {"setUp": True},
        "~/.claude": {"setUp": True},
    }, saved
    assert list(saved["claudeCode"]["folders"]) == ["~/.claude", "~/.claude-later"], saved


def test_the_menu_keeps_codexs_reminder_at_enter_and_a_yes_reaches_every_home(
    box: Sandbox, backups_removed: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Every home, a home that's gone included, as for a yes or a no.
    gone = box.profile / ".codex-gone"
    keep = (
        r"^Set up Codex in every Codex home\? 'y', 'n', a number of days until setup asks again, "
        r"or Enter to keep the reminder for 2999-01-01 \[y/n/<days>\]: $"
    )
    remove = rf"^{re.escape(str(gone))} no longer exists\. Remove it from the settings\? "
    remove += r"\[y/N\]: $"
    with profile_kept(box):
        start = json.loads(backups_removed.read_text(encoding="utf-8"))
        reminder = {"setUp": {"$state": "remind", "on": "2999-01-01"}}
        start["codex"]["homes"] = {"~/.codex": reminder, "~/.codex-gone": reminder}
        write_text(backups_removed, json.dumps(start, indent=2) + "\n")
        person.answers.update({MENU: ["8", "8", ""], remove: ["", ""], keep: ["", "y"]})
        returned = setup_here(box, "--configure")
        out = capsys.readouterr().out
        saved = json.loads(backups_removed.read_text(encoding="utf-8"))
    assert returned == 0, out
    row = (
        r"^\s+8\s+Codex homes to set up\s+~/\.codex: remind me on 2999-01-01, ~/\.codex-gone: "
        r"remind me on 2999-01-01 \(not found\)$"
    )
    assert re.search(row, out, re.M), out
    assert sum(1 for asked in person.asked if re.search(keep, asked)) == 2, person.asked
    homes = {"~/.codex": {"setUp": True}, "~/.codex-gone": {"setUp": True}}
    assert saved["codex"] == {"homes": homes}, saved


def test_the_menu_removes_a_gone_folder_with_its_reminder(
    box: Sandbox, backups_removed: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    gone = box.profile / ".claude-gone"
    start = json.loads(backups_removed.read_text(encoding="utf-8"))
    reminder = {"$state": "remind", "on": "2999-01-01"}
    start["claudeCode"]["folders"]["~/.claude-gone"] = {"setUp": reminder}
    write_text(backups_removed, json.dumps(start, indent=2) + "\n")
    remove = rf"^{re.escape(str(gone))} no longer exists\. Remove it from the settings\? "
    remove += r"\[y/N\]: $"
    person.answers.update({MENU: ["7", ""], remove: "y", ANSWERED_CLAUDE: ""})
    returned = setup_here(box, "--configure")
    out = capsys.readouterr().out
    saved = json.loads(backups_removed.read_text(encoding="utf-8"))
    assert returned == 0, out
    assert saved["claudeCode"]["folders"] == {"~/.claude": {"setUp": True}}, saved


def test_the_menu_says_when_setup_finds_no_codex_home(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # A profile Codex has never run in, with no home listed, has nothing to ask about.
    profile = box.root / "no-codex-profile"
    profile.mkdir()
    other = json.loads(settings.read_text(encoding="utf-8"))
    del other["codex"]
    other["testHomeDir"] = profile.as_posix()
    write_text(settings, json.dumps(other, indent=2) + "\n")
    person.answers[MENU] = ["8", ""]
    person.echo = True
    try:
        returned = setup_here(box, "--configure")
        out = capsys.readouterr().out
    finally:
        shutil.rmtree(profile)
    assert returned == 0, out
    assert re.search(r"^\s+8\s+Codex homes to set up\s+none found$", out, re.M), out
    # The reply comes right under the answer, and the question again right under it, without
    # the menu shown again.
    prompt = "Number to change, 'a' to go through them all, or Enter to go on: "
    assert f"{prompt}8\nSetup found no Codex homes.\n{prompt}\n" in out, out
    assert out.splitlines().count("dev-home-toolkit settings") == 1, out
    assert not any(re.search(CODEX, asked) for asked in person.asked), person.asked


def test_a_menu_pick_with_nothing_to_ask_says_why_and_returns_none(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # None tells the menu that only the line saying why was shown, so it asks again right under
    # that line, without showing itself again.
    run = shared_module(box, "setup").Setup(quiet=False, what_if=False)
    run.can_ask = True
    settings, _ = run.read_settings()
    configure = shared_module(box, "configure")
    capsys.readouterr()
    # With no Claude Code folder set up, there are no recommended settings to ask about.
    agent = shared_module(box, "agents").CLAUDE_CODE
    settings.folders[agent.setting] = {}
    assert configure.change_recommended(run, settings, agent) is None
    # With dev-home.json unreadable, there's no answer to ask about.
    folder = box.root / "unreadable-dev-home"
    write_text(folder / "dev-home.json", "{")
    settings.content_dir = folder.as_posix()
    try:
        assert configure.change_copies(run, settings) is None
    finally:
        shutil.rmtree(folder)
    assert capsys.readouterr().out.splitlines() == [
        "No Claude Code folder is set up, so there are no recommended settings to answer.",
        "dev-home.json in dev-home can't be read, so setup leaves it alone.",
    ]
    assert person.asked == []


def test_a_no_in_the_menu_replaces_the_answer_a_new_codex_home_got_from_the_main_one(
    box: Sandbox, backups_removed: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # So the line saying the new home was set up to match never shows.
    work = box.profile / ".codex-work"
    write_text(work / "config.toml", (box.profile / ".codex" / "config.toml").read_text("utf-8"))
    person.answers.update({MENU: ["8", ""], CODEX_ANSWERED: "n"})
    with profile_kept(box):
        try:
            returned = setup_here(box, "--configure")
            out = capsys.readouterr().out
            saved = json.loads(backups_removed.read_text(encoding="utf-8"))
        finally:
            shutil.rmtree(work)
    assert returned == 0, out
    assert "dev-home is now" not in out, out
    assert saved["codex"] == {
        "homes": {"~/.codex": {"setUp": False}, "~/.codex-work": {"setUp": False}}
    }, saved


def test_enter_in_the_menu_keeps_a_setting_that_follows_its_default(
    box: Sandbox, backups_removed: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Pinning the default's value would stop it following a later change of default.
    following = {"$state": "default"}
    saved = json.loads(backups_removed.read_text(encoding="utf-8"))
    saved["updates"] = {"installAutomatically": following, "checkEveryHours": following}
    write_text(backups_removed, json.dumps(saved, indent=2) + "\n")
    person.answers.update(
        {
            MENU: ["a", ""],
            r"^Your dev-home folder \[.*\]: $": "",
            UPDATES: "",
            UPDATE_HOURS: "",
            CONTENT_HOURS: "",
            ELSEWHERE_YES: "",
        }
    )
    returned = setup_here(box, "--configure")
    out = capsys.readouterr().out
    kept = json.loads(backups_removed.read_text(encoding="utf-8"))
    assert returned == 0, out
    assert kept["updates"] == {"installAutomatically": following, "checkEveryHours": following}
    assert "checkEveryHours" not in kept["devHome"], kept


def test_the_menu_keeps_several_copies_unless_the_others_are_retired(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    person.answers.update(
        {
            MENU: ["11", ""],
            ELSEWHERE_YES: "n",
            RETIRED: "n",
        }
    )
    head = git("-C", str(box.remote), "rev-parse", "main")
    returned = setup_here(box, "--configure")
    out = capsys.readouterr().out
    assert returned == 0, out
    assert "dev-home stays set to several copies." in out, out
    assert git("-C", str(box.remote), "rev-parse", "main") == head


def test_the_menu_says_when_dev_homes_check_interval_is_used(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Picked in multi-PC mode, then again after switching to single-PC mode, which isn't saved.
    person.answers.update(
        {
            MENU: ["4", "11", "4", ""],
            CONTENT_HOURS: ["", ""],
            ELSEWHERE_YES: "n",
            RETIRED: "y",
            SAVE_COPIES: "n",
        }
    )
    head = git("-C", str(box.remote), "rev-parse", "main")
    setup_here(box, "--configure")
    out = capsys.readouterr().out
    multi = (
        "dev-home is in multi-PC mode, so /handoff, plain /knowledge, and /knowledge add check "
        "GitHub for its changes every time. The number you set here is used only in single-PC mode."
    )
    single = (
        "In single-PC mode, /handoff, plain /knowledge, and /knowledge add check GitHub for "
        "dev-home's changes this often. /dev-home sync always checks."
    )
    words = " ".join(out.split())
    assert multi in words and single in words and words.index(multi) < words.index(single), out
    assert re.search(r"every 12 hours \(the default in single-PC mode\)", out), out
    assert git("-C", str(box.remote), "rev-parse", "main") == head


# The Skills section, which the menu's Skills row opens.
SKILLS_MENU = r"^Number to change, 'a' to go through them all, or Enter to go back: $"
# The question a run by hand asks while a skill or a preference has no answer.
CHANGE_SKILLS = r"^Change any of these\? \[y/N\]: $"
# The answers a question about a setting with a default takes, which go on a line of their own
# after a question too long to share one.
WITH_DEFAULT = r"'y', 'n', or 'd' for the default \((yes|no)\) \[[yY]/[nN]/[dD]\]: $"
# The handoff skill's preference, a multi-select, and the answers it takes.
WHICH_TO_OFFER = "handoff skill: Which items to offer as GitHub issues?"
WITH_OPTIONS = (
    r"^Numbers such as '2' or '2,3', 'n' for none, or 'd' for the default \(none\) "
    r"\[(D|N|[\d,]+)\]: $"
)

# The handoff skill's other preference, a single-select, and the answers it takes.
WHEN_TO_OFFER = "handoff skill: When to offer a handoff update?"
WITH_ONE_OPTION = r"^A number from 1 to 3, or 'd' for the default \(work-done\) \[(D|\d)\]: $"
# The knowledge skill's preference, a yes-or-no one.
CANDIDATES = rf"^knowledge skill: Offer knowledge candidates\? {WITH_DEFAULT}"


def add_question(skill: str) -> str:
    """The Skills section's question about adding a skill to the agents on this PC."""
    return rf"^Add the {skill} skill to your agents\? {WITH_DEFAULT}"


def test_the_skills_row_opens_each_skill_and_preference_and_changes_the_one_picked(
    box: Sandbox, backups_removed: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # dev-home has nothing to change, a number out of range is refused, and the section shows
    # each change as it's made.
    person.answers.update(
        {
            MENU: ["10", ""],
            SKILLS_MENU: ["1", "11", "2", "7", "8", "9", ""],
            add_question("handoff"): "n",
            WITH_OPTIONS: "2,3",
            WITH_ONE_OPTION: "2",
            CANDIDATES: "n",
        }
    )
    person.echo = True
    returned = setup_here(box, "--configure")
    out = capsys.readouterr().out
    saved = json.loads(backups_removed.read_text(encoding="utf-8"))
    assert returned == 0, out
    # A pick that asks nothing gets its reply right under the answer, and the question again
    # right under the reply, so the section, shown again, doesn't push the reply out of sight.
    prompt = "Number to change, 'a' to go through them all, or Enter to go back: "
    exchange = (
        f"{prompt}1\n"
        "dev-home is always added to your agents, so there's nothing to change.\n"
        f"{prompt}11\n"
        "Type a number from 1 to 10, or 'a', or press Enter to go back.\n"
        f"{prompt}2\n"
    )
    assert exchange in out, out
    lines = out.splitlines()
    # Shown when it opens, then after each of the four questions.
    assert lines.count("dev-home-toolkit settings: Skills") == 5, out
    for pattern in (
        r"^\s+10\s+Skills >\s+6 added, 4 preferences$",
        r"^\s+11\s+Copies of dev-home in active use\s",
        r"^dev-home-toolkit settings: Skills$",
        r"^Skills added to your agents on this PC$",
        r"^  1  dev-home                 always$",
        r"^     Sync your dev-home with GitHub, check handoffs, list skills, and change settings$",
        r"^  2  handoff                  not answered yet \(defaults to yes\)$",
        r"^     Keep a private note for each project: where the work stands and what's next$",
        r"^  4  pre-commit-change-check  not answered yet \(defaults to yes\)$",
        r"^     Check a change for bugs and text it makes wrong before asking you to commit$",
        r"^  5  think-it-through         not answered yet \(defaults to yes\)$",
        r"^     Think a decision through before recommending, or have fresh agents test it$",
        r"^  6  mine                     not answered yet \(defaults to yes\)$",
        r"^handoff skill preferences$",
        r"^  7  Which items to offer as GitHub issues   not answered yet \(defaults to none\)$",
        r"^knowledge skill preferences$",
        r"^  8  When to offer a handoff update {10}not answered yet \(defaults to work-done\)$",
        r"^  9  Offer knowledge candidates +not answered yet \(defaults to yes\)$",
        r"^pre-commit-change-check skill preferences$",
        r"^  10 Run before every commit +not answered yet \(defaults to yes\)$",
        r"^dev-home is always added to your agents, so there's nothing to change\.$",
        r"^Type a number from 1 to 10, or 'a', or press Enter to go back\.$",
        # Each question has the setting's help above it, after a blank line.
        r"^Whether setup adds the skill to each Claude Code folder and Codex home it sets up on "
        r"this PC\.$",
        # Shown again after the changes: the main menu counts the no.
        r"^  2  handoff                  no$",
        r"^  7  Which items to offer as GitHub issues   bug, security$",
        r"^  8  When to offer a handoff update          stopping$",
        r"^  9  Offer knowledge candidates +no$",
        r"^\s+10\s+Skills >\s+5 added, 1 not added, 4 preferences$",
    ):
        assert any(re.search(pattern, line) for line in lines), (pattern, out)
    # mine has no summary, so nothing is under its row.
    mine = lines.index("  6  mine                     not answered yet (defaults to yes)")
    assert lines[mine + 1] == "", out
    # A multi-select lists its options between its help and its question.
    shown = [
        "",
        "Kinds of items agents offer to file as GitHub issues after updating the handoff. "
        "/handoff issue",
        "lists and files every kind, whatever you pick here, and nothing is filed without your "
        "yes.",
        "",
        "  1  all        every kind, including any added later",
        "  2  bug        bugs, other than security bugs",
        "  3  security   security bugs, each with a warning",
        "  4  feature    features and other improvements, from To do",
        "",
        WHICH_TO_OFFER,
        "Numbers such as '2' or '2,3', 'n' for none, or 'd' for the default (none) [D]: 2,3",
    ]
    start = lines.index(WHICH_TO_OFFER) - shown.index(WHICH_TO_OFFER)
    assert lines[start : start + len(shown)] == shown, out
    # So does a single-select.
    shown = [
        "",
        'When agents offer to bring the handoff up to date. "stopping" needs you to say so: '
        "closing the",
        "window doesn't count. Nothing is updated without your yes.",
        "",
        "  1  work-done   when the work is done, or you're stopping",
        "  2  stopping    only when you say you're stopping, or moving to another session or PC",
        "  3  never       not at all; you can still type /handoff update",
        "",
        WHEN_TO_OFFER,
        "A number from 1 to 3, or 'd' for the default (work-done) [D]: 2",
    ]
    start = lines.index(WHEN_TO_OFFER) - shown.index(WHEN_TO_OFFER)
    assert lines[start : start + len(shown)] == shown, out
    assert saved["skills"]["handoff"] == {
        "addToAgents": False,
        "preferences": {
            "offerIssues": ["bug", "security"],
            "offerUpdates": "stopping",
        },
    }, saved
    assert saved["skills"]["knowledge"]["preferences"] == {"offerCandidates": False}, saved


def test_a_in_the_skills_section_goes_through_each_setting_it_can_change(
    box: Sandbox, backups_removed: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Enter follows the default for each skill with no answer yet, which saves it, so the
    # question comes back only if the default changes; dev-home isn't asked about.
    person.answers.update(
        {
            MENU: ["10", ""],
            SKILLS_MENU: ["a", ""],
            add_question("handoff"): "",
            add_question("knowledge"): "n",
            add_question("think-it-through"): "",
            add_question("mine"): "",
            CANDIDATES: "",
            # A question too long for its line goes above the keys: this skill's two, whose name
            # is long, and the handoff skill's preference's.
            rf"^{WITH_DEFAULT}": ["", "n"],
            WITH_OPTIONS: "1",
            WITH_ONE_OPTION: "",
        }
    )
    returned = setup_here(box, "--configure")
    out = capsys.readouterr().out
    saved = json.loads(backups_removed.read_text(encoding="utf-8"))
    assert returned == 0, out
    assert not any(re.search(add_question("dev-home"), asked) for asked in person.asked), out
    assert "Add the pre-commit-change-check skill to your agents?" in out.splitlines(), out
    assert "pre-commit-change-check skill: Run before every commit?" in out.splitlines(), out
    default = {"$state": "default"}
    assert saved["skills"]["handoff"] == {
        "addToAgents": default,
        "preferences": {"offerIssues": ["all"], "offerUpdates": default},
    }, saved
    assert saved["skills"]["knowledge"] == {
        "addToAgents": False,
        "preferences": {"offerCandidates": default},
    }, saved
    assert saved["skills"]["pre-commit-change-check"] == {
        "addToAgents": default,
        "preferences": {"runBeforeCommit": False},
    }, saved
    assert saved["skills"]["think-it-through"] == {"addToAgents": default}, saved
    assert saved["skills"]["mine"] == {"addToAgents": default}, saved
    assert re.search(r"^  2  handoff                  yes \(the default\)$", out, re.M), out


def test_the_menus_a_goes_through_the_skills_section_too(
    box: Sandbox, backups_removed: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # Without opening it: every question, and nothing else of the section's. Enter keeps each
    # other answer.
    person.answers.update(
        {
            MENU: ["a", ""],
            r"^Your dev-home folder \[.*\]: $": "",
            UPDATES: "",
            UPDATE_HOURS: "",
            CONTENT_HOURS: "",
            RULES_WARNING: "",
            CODEX_LIMIT: "",
            ANSWERED_CLAUDE: "",
            CODEX_ANSWERED: "",
            add_question("knowledge"): "n",
            ELSEWHERE_YES: "",
        }
    )
    returned = setup_here(box, "--configure")
    out = capsys.readouterr().out
    saved = json.loads(backups_removed.read_text(encoding="utf-8"))
    assert returned == 0, out
    assert saved["skills"]["knowledge"] == {"addToAgents": False}, saved
    assert "dev-home-toolkit settings: Skills" not in out, out
    for skill in ("handoff", "mine"):
        assert any(re.search(add_question(skill), asked) for asked in person.asked), person.asked


def test_the_skills_section_shows_what_keeps_a_skill_off_each_agent_or_this_pc(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # One that works only in Claude Code, where Codex is set up too; one for another operating
    # system, with a preference; and one with a name Claude Code keeps, answered no. The state is
    # worked out again from the answers in the menu, so a change shows at once, without a run.
    elsewhere = "macos" if sys.platform != "darwin" else "windows"
    shown = "macOS" if elsewhere == "macos" else "Windows"
    declared = {
        "one-agent": {"supportedOn": [{"type": "agent", "anyOf": ["claude-code"]}]},
        "far": {
            "summary": "Work far away",
            "supportedOn": [{"type": "os", "anyOf": [elsewhere]}],
            "preferences": {"loud": {"default": True, "label": "Be loud"}},
        },
        "synced": {},
    }
    folders = []
    for name, entry in declared.items():
        folder = box.content / "skills" / name
        write_text(folder / "SKILL.md", f"---\nname: {name}\ndescription: A test skill.\n---\n")
        write_text(folder / "dev-home-skill.json", json.dumps(entry) + "\n")
        folders.append(folder)
    edit(settings, lambda data: data["skills"].update(synced={"addToAgents": False}))
    # Each question the section asks but the one about one-agent ends the input, which changes
    # nothing.
    person.answers.update(
        {MENU: ["10", ""], SKILLS_MENU: ["a", ""], add_question("one-agent"): "n"}
    )
    try:
        setup_here(box, "--configure")
        out = capsys.readouterr().out
    finally:
        for folder in folders:
            for skills in SKILLS_FOLDERS:
                if link_target(box.profile / skills / folder.name) is not None:
                    remove_link(box.profile / skills / folder.name)
            shutil.rmtree(folder)
    lines = out.splitlines()
    # Only what the yes doesn't already say: it's added to Claude Code (decision 0113).
    pattern = (
        r"  \d+  one-agent {16}not answered yet \(defaults to yes\), but not supported in Codex"
    )
    assert any(re.fullmatch(pattern, line) for line in lines), out
    # Not supported: no number, no way to change it, and none of its preferences.
    far = lines.index(f"     far                      not supported: works only on {shown}")
    assert lines[far + 1] == "     Work far away", out
    assert "(far skill)" not in out and "far skill preferences" not in out, out
    assert not any(re.search(add_question("far"), asked) for asked in person.asked), out
    # A yes wouldn't add it either, until it's renamed. The rest of a long value goes under the
    # value column.
    pattern = r"  \d+  synced {19}no; has a name Claude Code keeps for the skills it downloads from"
    synced = next(i for i, line in enumerate(lines) if re.fullmatch(pattern, line))
    assert lines[synced + 1] == " " * 30 + "claude.ai", out
    # The no shows at once, and the main menu counts each state.
    assert any(re.fullmatch(r"  \d+  one-agent {16}no", line) for line in lines), out
    pattern = (
        r"^\s+10\s+Skills >\s+6 added, 1 added to some agents, 1 not added, 1 not supported, "
        r"4 preferences$"
    )
    assert any(re.search(pattern, line) for line in lines), out
    pattern = r"^\s+10\s+Skills >\s+6 added, 2 not added, 1 not supported, 4 preferences$"
    assert any(re.search(pattern, line) for line in lines), out


def test_the_skills_section_offers_no_answer_for_a_skill_whose_name_has_a_dot(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # A setting's name is its path, with dots between its parts, so setup can't save one for it:
    # its PROBLEM line says to rename it. So its row has no number, and nothing asks about it or
    # lists its preferences, which would otherwise be saved under another skill's name.
    folder = box.content / "skills" / "my.notes"
    write_text(folder / "SKILL.md", "---\nname: my.notes\ndescription: A test skill.\n---\n")
    preferences = {"preferences": {"loud": {"default": True, "label": "Be loud"}}}
    write_text(folder / "dev-home-skill.json", json.dumps(preferences) + "\n")
    before = settings.read_bytes()
    person.answers.update({MENU: ["10", ""], SKILLS_MENU: ["a", ""], WITH_DEFAULT: ""})
    try:
        setup_here(box, "--configure")
        out = capsys.readouterr().out
        saved = json.loads(settings.read_text(encoding="utf-8"))
    finally:
        for skills in SKILLS_FOLDERS:
            if link_target(box.profile / skills / "my.notes") is not None:
                remove_link(box.profile / skills / "my.notes")
        shutil.rmtree(folder)
    assert re.search(r"^     my\.notes {17}not answered yet \(defaults to yes\)$", out, re.M), out
    assert "Be loud" not in out and "my.notes skill preferences" not in out, out
    assert not any("my.notes" in asked for asked in person.asked), person.asked
    assert "my" not in saved["skills"] and "my.notes" not in saved["skills"], saved
    assert json.loads(before)["skills"].keys() <= saved["skills"].keys(), saved


def test_a_run_by_hand_lists_what_has_no_answer_and_enter_saves_each_default(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # After the folders' questions, before the menu; dev-home, always added, isn't listed. Each
    # default is saved, so the next run by hand doesn't ask again.
    person.answers.update({CHANGE_SKILLS: "", MENU: ""})
    returned = setup_here(box)
    out = capsys.readouterr().out
    saved = json.loads(settings.read_text(encoding="utf-8"))
    asked = list(person.asked)
    again = setup_here(box)
    capsys.readouterr()
    assert returned == 0 and again == 0, out
    listed = [
        "These have no answer yet, so each follows its default:",
        "",
        "Skills added to your agents on this PC",
        "  handoff                  yes (the default)",
        "    Keep a private note for each project: where the work stands and what's next",
        "  knowledge                yes (the default)",
        "    Keep a private knowledge base of what you learn in coding and AI work",
        "  pre-commit-change-check  yes (the default)",
        "    Check a change for bugs and text it makes wrong before asking you to commit",
        "  think-it-through         yes (the default)",
        "    Think a decision through before recommending, or have fresh agents test it",
        "  mine                     yes (the default)",
        "",
        "handoff skill preferences",
        "  Which items to offer as GitHub issues   none (the default)",
        "  When to offer a handoff update          work-done (the default)",
        "",
        "knowledge skill preferences",
        "  Offer knowledge candidates   yes (the default)",
        "",
        "pre-commit-change-check skill preferences",
        "  Run before every commit   yes (the default)",
        "",
    ]
    lines = out.splitlines()
    start = lines.index(listed[0])
    assert lines[start : start + len(listed)] == listed, out
    assert [re.search(CHANGE_SKILLS, p) is not None for p in asked] == [True, False], asked
    default = {"$state": "default"}
    assert saved["skills"]["handoff"] == {
        "addToAgents": default,
        "preferences": {"offerIssues": default, "offerUpdates": default},
    }, saved
    assert saved["skills"]["knowledge"]["preferences"] == {"offerCandidates": default}, saved
    check = saved["skills"]["pre-commit-change-check"]
    assert check["preferences"] == {"runBeforeCommit": default}, saved
    for name in ("knowledge", "mine", "pre-commit-change-check", "think-it-through"):
        assert saved["skills"][name]["addToAgents"] == default, saved
    assert not any(re.search(CHANGE_SKILLS, p) for p in person.asked[len(asked) :]), person.asked


def test_a_yes_opens_the_skills_section_and_leaving_it_saves_the_default_of_the_rest(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    person.answers.update(
        {
            CHANGE_SKILLS: "y",
            SKILLS_MENU: ["3", ""],
            add_question("knowledge"): "n",
            MENU: "",
        }
    )
    returned = setup_here(box)
    out = capsys.readouterr().out
    saved = json.loads(settings.read_text(encoding="utf-8"))
    assert returned == 0, out
    assert "dev-home-toolkit settings: Skills" in out, out
    default = {"$state": "default"}
    assert saved["skills"]["knowledge"] == {
        "addToAgents": False,
        "preferences": {"offerCandidates": default},
    }, saved
    assert saved["skills"]["mine"] == {"addToAgents": default}, saved
    assert saved["skills"]["handoff"]["preferences"] == {
        "offerIssues": default,
        "offerUpdates": default,
    }, saved


@pytest.mark.parametrize("where", ["at the question", "in the Skills section"])
def test_input_that_ends_while_asking_about_skills_saves_nothing(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str], where: str
) -> None:
    # As when a person closes the console: each item stays with no answer, so a later run by
    # hand asks again.
    before = json.loads(settings.read_text(encoding="utf-8"))["skills"]
    if where == "in the Skills section":
        person.answers.update({CHANGE_SKILLS: "y"})
    setup_here(box)
    capsys.readouterr()
    assert json.loads(settings.read_text(encoding="utf-8"))["skills"] == before


def test_a_skill_that_cant_be_answered_here_never_asks_about_skills(
    box: Sandbox, settings: Path, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # One for another operating system, and one with a dot in its name, each with a preference:
    # with every other skill answered, nothing is asked.
    elsewhere = "macos" if sys.platform != "darwin" else "windows"
    loud = {"preferences": {"loud": {"default": True, "label": "Be loud"}}}
    declared = {
        "far": {"supportedOn": [{"type": "os", "anyOf": [elsewhere]}], **loud},
        "my.notes": loud,
    }
    folders = []
    for name, entry in declared.items():
        folder = box.content / "skills" / name
        write_text(folder / "SKILL.md", f"---\nname: {name}\ndescription: A test skill.\n---\n")
        write_text(folder / "dev-home-skill.json", json.dumps(entry) + "\n")
        folders.append(folder)

    def answered(data: dict[str, Any]) -> None:
        for name in ("handoff", "knowledge", "mine", "pre-commit-change-check", "think-it-through"):
            data["skills"][name]["addToAgents"] = True
        data["skills"]["handoff"]["preferences"] = {
            "offerIssues": [],
            "offerUpdates": "never",
        }
        data["skills"]["knowledge"]["preferences"] = {"offerCandidates": True}
        data["skills"]["pre-commit-change-check"]["preferences"] = {"runBeforeCommit": False}

    edit(settings, answered)
    person.answers.update({MENU: ""})
    try:
        setup_here(box)
        out = capsys.readouterr().out
    finally:
        for folder in folders:
            for skills in SKILLS_FOLDERS:
                if link_target(box.profile / skills / folder.name) is not None:
                    remove_link(box.profile / skills / folder.name)
            shutil.rmtree(folder)
    assert not any(re.search(CHANGE_SKILLS, p) for p in person.asked), person.asked
    assert "These have no answer yet" not in out, out


def test_color_never_shifts_the_skills_sections_columns(
    box: Sandbox, monkeypatch: pytest.MonkeyPatch
) -> None:
    configure = shared_module(box, "configure")
    output = shared_module(box, "output")
    row = configure.SkillsRow
    problem = (
        "but not added to Claude Code: its skills folder is shared with Codex; not supported in "
        "Codex"
    )
    skills = [
        row("dev-home", "always", summary="Sync your dev-home"),
        row("clipper", "not answered yet (defaults to yes)", problem, summary="Save its history"),
        row("tidy", "not supported: works only on macOS", numbered=False),
    ]
    sections = [
        (configure.SKILLS_HEADING, skills),
        ("clipper skill preferences", [row("Keep the history for a week", "no")]),
    ]
    plain, picked = configure.skills_lines(sections)
    monkeypatch.setattr(output, "use_color", lambda: True)
    colored, _ = configure.skills_lines(sections)
    assert [console_text(line) for line in colored] == plain, colored
    assert [r.name for r in picked] == ["dev-home", "clipper", "Keep the history for a week"]
    assert all(len(line) <= 100 for line in plain), plain
    # The problem is yellow, and goes on under the value column, here the 16th, before the
    # summary under the name.
    assert f"{output.YELLOW}but not added" in "\n".join(colored), colored
    clipper = plain.index(
        "  2  clipper   not answered yet (defaults to yes), but not added to Claude Code: its "
        "skills folder"
    )
    assert plain[clipper + 1 : clipper + 3] == [
        " " * 15 + "is shared with Codex; not supported in Codex",
        "     Save its history",
    ], plain
    assert "     tidy      not supported: works only on macOS" in plain, plain


def console_text(line: str) -> str:
    """A line as the console shows it, without its color codes."""
    return re.sub(r"\x1b\[[0-9;]*m", "", line)


def test_a_run_by_hand_makes_a_folders_settings_change_without_asking(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # The yes to setting up the folder approved it.
    path = box.profile / ".claude" / "settings.json"
    before = path.read_bytes()
    write_text(path, '{\n  "model": "x"\n}\n')
    try:
        returned = setup_here(box)
        out = capsys.readouterr().out
        changed = json.loads(path.read_text(encoding="utf-8"))
        backups = sorted(path.parent.glob("settings.json.bak-*"))
        backup_text = backups[0].read_text(encoding="utf-8") if backups else ""
    finally:
        path.write_bytes(before)
        for backup in path.parent.glob("settings.json.bak-*"):
            backup.unlink()
    assert returned == 0, out
    assert not any(re.search(r"change\?", asked) for asked in person.asked), person.asked
    assert changed["model"] == "x"
    assert len(changed["permissions"]["additionalDirectories"]) == 2
    assert backup_text == '{\n  "model": "x"\n}\n'
    pattern = (
        r"^SET\s+Claude Code settings in \.claude: added dev-home and dev-home-toolkit to "
        r"permissions\.additionalDirectories in .*settings\.json\. Backup of the old file: "
    )
    assert re.search(pattern, out, re.M), out


def test_a_run_by_hand_makes_a_codex_homes_config_change_in_its_toml(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    path = box.profile / ".codex" / "config.toml"
    before = path.read_bytes()
    write_text(path, 'model = "x"\n')
    try:
        returned = setup_here(box)
        out = capsys.readouterr().out
        changed = path.read_text(encoding="utf-8")
    finally:
        path.write_bytes(before)
        for backup in path.parent.glob("config.toml.bak-*"):
            backup.unlink()
    assert returned == 0, out
    assert changed.startswith('model = "x"\nproject_doc_max_bytes = 131072\n'), changed
    assert f"writable_roots = ['{box.content}']" in changed, changed
    pattern = (
        r"^SET\s+Codex config in \.codex: added dev-home to writable_roots, and "
        r"project_doc_max_bytes = 131072 in .*config\.toml\. Backup of the old file: "
    )
    assert re.search(pattern, out, re.M), out


def test_a_file_that_changes_after_its_change_is_planned_is_left_alone(
    box: Sandbox,
    person: Person,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Such as Claude Code saving it at that moment: the next run plans the change again.
    path = box.profile / ".claude" / "settings.json"
    before = path.read_bytes()
    write_text(path, "{}\n")
    code = shared_module(box, "setup")
    reading = code.read_settings_file

    def edited_first(file: Path) -> Any:
        write_text(path, '{"model": "z"}\n')
        return reading(file)

    monkeypatch.setattr(code, "read_settings_file", edited_first)
    try:
        returned = setup_here(box)
        out = capsys.readouterr().out
        kept = path.read_text(encoding="utf-8")
        backups = list(path.parent.glob("settings.json.bak-*"))
    finally:
        path.write_bytes(before)
    assert returned == 1, out
    assert kept == '{"model": "z"}\n'
    assert backups == []
    pattern = (
        r"^PROBLEM\s+Claude Code settings in \.claude: could not write .* The file changed while "
        r"setup was planning its change, so it was left alone\. The next run makes the change\.$"
    )
    assert re.search(pattern, out, re.M), out


# Another run saving this PC's settings while this one asks its questions or waits for the lock.

# What setup saves for a skill new to the PC: no answer yet about adding it to the agents.
UNANSWERED = {"addToAgents": {"$state": "unanswered"}}
# The update check this run's own answer sets, by hand in the menu or through --configure.
OWN_HOURS = 7
WAYS = ("quiet", "by hand", "configure")
# Where setup links the skills in the sandbox's profile: for Claude Code, and for Codex.
SKILLS_FOLDERS = (Path(".claude") / "skills", Path(".agents") / "skills")


def edit(settings: Path, change: Callable[[dict[str, Any]], object]) -> None:
    data = json.loads(settings.read_text(encoding="utf-8"))
    change(data)
    write_text(settings, json.dumps(data, indent=2) + "\n")


def before_the_work(
    box: Sandbox, monkeypatch: pytest.MonkeyPatch, meanwhile: Callable[[], object]
) -> None:
    """Runs meanwhile just before this run takes the sync's lock for its work, as another run, such
    as a sync or --configure in another session, can save this PC's settings while this run asks
    its questions or waits for the lock."""
    code = shared_module(box, "setup")
    taking = code.Setup.work_lock

    @contextlib.contextmanager
    def another_run_first(run: Any, content_root: Path) -> Iterator[bool]:
        with writing_meanwhile(box):
            meanwhile()
        with taking(run, content_root) as owned:
            yield owned

    monkeypatch.setattr(code.Setup, "work_lock", another_run_first)


def saved_meanwhile(
    box: Sandbox, monkeypatch: pytest.MonkeyPatch, change: Callable[[dict[str, Any]], object]
) -> None:
    """Has another run save this PC's settings with change made (see before_the_work)."""
    before_the_work(box, monkeypatch, lambda: edit(box.toolkit / "local-settings.json", change))


def run_as(box: Sandbox, person: Person, how: str) -> int:
    """Runs setup in one of the WAYS a run can wait while another saves: quiet, as an agent runs
    it, which takes the sync's lock only for its work, unlike a sync's own setup; by hand at the
    console, changing the update check in the menu; or --configure, changing it, as an agent does.
    The last two set it to OWN_HOURS."""
    if how == "quiet":
        return setup_here(box, "--quiet")
    if how == "configure":
        return setup_here(box, "--configure", f"updates.checkEveryHours={OWN_HOURS}")
    person.answers.update({MENU: ["3", ""], UPDATE_HOURS: str(OWN_HOURS)})
    return setup_here(box)


def own_answer(how: str) -> int | None:
    """The update check a run leaves: OWN_HOURS, unless it's a quiet run, which answers nothing."""
    return None if how == "quiet" else OWN_HOURS


@pytest.mark.parametrize("how", WAYS)
def test_an_answer_saved_meanwhile_stays_and_the_work_follows_it(
    box: Sandbox,
    settings: Path,
    person: Person,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    how: str,
) -> None:
    # Such as a no to a skill new to this PC, given through --configure in another session: this
    # run found the skill with no answer, but its mark never replaces the answer, the NEW line
    # doesn't name it, and its links go, as the no says.
    edit(settings, lambda data: data["skills"].pop("mine"))

    def answered(data: dict[str, Any]) -> None:
        data["skills"]["mine"] = {"addToAgents": False}
        data["devHome"]["checkEveryHours"] = 6

    saved_meanwhile(box, monkeypatch, answered)
    with profile_kept(box):
        returned = run_as(box, person, how)
        out = capsys.readouterr().out
        saved = json.loads(settings.read_text(encoding="utf-8"))
        links = [link_target(box.profile / skills / "mine") for skills in SKILLS_FOLDERS]
    assert returned == 0, out
    assert saved["skills"]["mine"] == {"addToAgents": False}, saved
    assert saved["devHome"]["checkEveryHours"] == 6, saved
    assert saved["updates"].get("checkEveryHours") == own_answer(how), saved
    assert not re.search(r"^NEW\s.*'mine'", out, re.M), out
    assert links == [None, None], out


@pytest.mark.parametrize("how", WAYS)
def test_a_skill_another_run_named_meanwhile_isnt_named_again(
    box: Sandbox,
    settings: Path,
    person: Person,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    how: str,
) -> None:
    # Such as a sync's setup while this run asked its questions: it saved the skill as new to this
    # PC, and its NEW line named it.
    edit(settings, lambda data: data["skills"].pop("mine"))
    saved_meanwhile(box, monkeypatch, lambda data: data["skills"].update(mine=UNANSWERED))
    returned = run_as(box, person, how)
    out = capsys.readouterr().out
    saved = json.loads(settings.read_text(encoding="utf-8"))
    assert returned == 0, out
    assert saved["skills"]["mine"] == UNANSWERED, saved
    assert saved["updates"].get("checkEveryHours") == own_answer(how), saved
    assert not re.search(r"^NEW\s", out, re.M), out


@pytest.mark.parametrize("how", WAYS)
def test_codex_turned_off_meanwhile_turns_off_a_home_found_since(
    box: Sandbox,
    settings: Path,
    person: Person,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    how: str,
) -> None:
    # Such as a no to Codex through --configure in another session, while this run gave a home it
    # found the main home's yes: every home gets the no, so they still share one answer, and none
    # is set up.
    second = box.profile / ".codex-second"
    write_text(second / "config.toml", "")
    off = {"homes": {"~/.codex": {"setUp": False}}}
    saved_meanwhile(box, monkeypatch, lambda data: data.update(codex=off))
    with profile_kept(box):
        try:
            returned = run_as(box, person, how)
            out = capsys.readouterr().out
            saved = json.loads(settings.read_text(encoding="utf-8"))
            set_up = (second / "AGENTS.md").exists()
        finally:
            shutil.rmtree(second)
    assert returned == 0, out
    homes = {"~/.codex": {"setUp": False}, "~/.codex-second": {"setUp": False}}
    assert saved["codex"] == {"homes": homes}, saved
    assert saved["updates"].get("checkEveryHours") == own_answer(how), saved
    assert not set_up, out
    pattern = (
        r"^SET\s+dev-home is now turned off for Codex in ~/\.codex-second, to match ~/\.codex\."
    )
    assert re.search(pattern, out, re.M), out


@pytest.mark.parametrize("how", WAYS)
def test_a_rename_another_run_made_meanwhile_keeps_the_answer_it_saved(
    box: Sandbox,
    settings: Path,
    person: Person,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    how: str,
) -> None:
    # Such as a skill renamed from former to renamed: this run moved former's no to the new name,
    # and --configure in another session moved it too, then said yes. The yes stays, the skill is
    # added, and the file names it once, by its new name.
    folder = box.content / "skills" / "renamed"
    write_text(folder / "SKILL.md", "---\nname: renamed\ndescription: A test skill.\n---\n")
    write_text(folder / "dev-home-skill.json", json.dumps({"formerNames": ["former"]}) + "\n")
    edit(settings, lambda data: data["skills"].update(former={"addToAgents": False}))

    def moved_then_yes(data: dict[str, Any]) -> None:
        data["skills"].pop("former")
        data["skills"]["renamed"] = {"addToAgents": True}

    saved_meanwhile(box, monkeypatch, moved_then_yes)
    try:
        returned = run_as(box, person, how)
        out = capsys.readouterr().out
        saved = json.loads(settings.read_text(encoding="utf-8"))
        links = [link_target(box.profile / skills / "renamed") for skills in SKILLS_FOLDERS]
    finally:
        for skills in SKILLS_FOLDERS:
            if link_target(box.profile / skills / "renamed") is not None:
                remove_link(box.profile / skills / "renamed")
        shutil.rmtree(folder)
    assert returned == 0, out
    assert saved["skills"]["renamed"] == {"addToAgents": True}, saved
    assert "former" not in saved["skills"], saved
    assert saved["updates"].get("checkEveryHours") == own_answer(how), saved
    assert links == [folder, folder], out
    assert "skills.former" not in out, out
    assert not re.search(r"^NEW\s", out, re.M), out


@pytest.mark.parametrize("how", WAYS)
def test_a_setting_declared_and_answered_meanwhile_stays(
    box: Sandbox,
    settings: Path,
    person: Person,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    how: str,
) -> None:
    # Such as a preference a sync brought in a skill's update, which --configure in another
    # session then answered, or a setting of dev-home-toolkit's own that an update brought: this run
    # read what's declared before, so it doesn't know them, and leaves them to the runs that do.
    declared = box.content / "skills" / "mine" / "dev-home-skill.json"
    preference = {"default": True, "label": "Tidy output"}

    def declared_and_answered() -> None:
        write_text(declared, json.dumps({"preferences": {"tidy": preference}}) + "\n")

        def answered(data: dict[str, Any]) -> None:
            data["skills"]["mine"]["preferences"] = {"tidy": False}
            data["updates"]["fromAnUpdate"] = 5

        edit(settings, answered)

    before_the_work(box, monkeypatch, declared_and_answered)
    try:
        returned = run_as(box, person, how)
        out = capsys.readouterr().out
        saved = json.loads(settings.read_text(encoding="utf-8"))
    finally:
        declared.unlink()
    assert returned == 0, out
    assert saved["skills"]["mine"]["preferences"] == {"tidy": False}, saved
    assert saved["updates"]["fromAnUpdate"] == 5, saved
    assert saved["updates"].get("checkEveryHours") == own_answer(how), saved
    assert "Removed" not in out, out


def test_a_value_of_the_wrong_kind_saved_meanwhile_is_reported(
    box: Sandbox,
    settings: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Such as from a hand edit while this run waited for the lock: the work acts on the file as it
    # is by then, so it says what that value counts as.
    saved_meanwhile(box, monkeypatch, lambda data: data["devHome"].update(checkEveryHours="6"))
    returned = setup_here(box, "--quiet")
    out = capsys.readouterr().out
    assert returned == 1, out
    pattern = (
        r'^PROBLEM\s+devHome\.checkEveryHours in local-settings\.json is "6", which isn\'t a whole '
        r"number of hours, 0 or more, so it counts as every 12 hours\. Fix it there\.$"
    )
    assert len(re.findall(pattern, out, re.M)) == 1, out


@pytest.mark.parametrize(
    ("text", "said"),
    [
        ("{not json\n", "and can't be read now. Fix it, then run setup.py again."),
        ('{"schemaVersion": 99}\n', "to a layout this setup doesn't know. Run setup.py again."),
    ],
)
def test_settings_changed_meanwhile_to_what_setup_cant_read_are_left_as_they_are(
    box: Sandbox,
    settings: Path,
    person: Person,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    text: str,
    said: str,
) -> None:
    # Such as a hand edit, or a newer dev-home-toolkit, while this run waited at a question: its
    # answer isn't saved, and the file stays as it is.
    before_the_work(box, monkeypatch, lambda: write_text(settings, text))
    returned = run_as(box, person, "by hand")
    out = capsys.readouterr().out
    assert returned == 1, out
    pattern = (
        r"^PROBLEM\s+This PC's settings weren't saved: .*local-settings\.json changed while setup "
        rf"ran, {re.escape(said)}$"
    )
    assert re.search(pattern, out, re.M), out
    assert settings.read_text(encoding="utf-8") == text


def test_a_syncs_setup_reads_this_pcs_settings_only_once(
    box: Sandbox,
    settings: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # It holds the sync's lock from its start, so no other run can have saved them since, and a
    # second read would only add time.
    code = shared_module(box, "setup")
    loading = code.load_local_settings
    reads: list[None] = []

    def counted() -> Any:
        reads.append(None)
        return loading()

    edit(settings, lambda data: data["skills"].pop("mine"))
    monkeypatch.setattr(code, "load_local_settings", counted)
    with layouts_checked(box):
        returned = code.main(["--quiet"], sync_holds_lock=True)
    out = capsys.readouterr().out
    saved = json.loads(settings.read_text(encoding="utf-8"))
    assert returned == 0, out
    assert len(reads) == 1, reads
    assert saved["skills"]["mine"] == UNANSWERED, saved
    assert re.search(r"^NEW\s.*'mine'", out, re.M), out


def test_stops_when_it_cant_find_the_home_folder(
    box: Sandbox, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # The sync runs setup inside its own process, so even this must be a line, not an error.
    def no_home() -> Path:
        raise RuntimeError("Could not determine home directory.")

    monkeypatch.setattr(Path, "home", no_home)
    returned = setup_here(box, "--quiet")
    out = capsys.readouterr().out
    assert returned == 1, out
    assert re.search(r"^PROBLEM\s+setup\.py stopped: RuntimeError: Could not", out, re.M), out


def test_never_raises_even_when_its_lines_cant_be_printed(
    box: Sandbox, monkeypatch: pytest.MonkeyPatch
) -> None:
    def closed(*args: object) -> None:
        raise OSError("the output is closed")

    monkeypatch.setattr(shared_module(box, "setup"), "status_line", closed)
    assert setup_here(box, "--quiet") == 1


# A missing dev-home folder: clone, create, or stop. gh is faked.

CHOICE = r"create a new private one \('n'\), or stop here \('s'\)\? \[s\]: $"
REPO_NAME = r"^Your dev-home repo on GitHub: .*\[dev-home\]: $"
NEW_NAME = r"^Name for the new private repo on GitHub \[dev-home\]: $"


@pytest.mark.parametrize(
    "answers",
    [{CHOICE: "s"}, {}, {CHOICE: "c"}, {CHOICE: "n"}],
    ids=["stop", "no answer", "no repo name to clone", "no repo name to create"],
)
def test_stops_without_an_answer_to_go_on(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
    answers: dict[str, str],
) -> None:
    person.answers.update(answers)
    missing = box.root / "not-yet-dev-home"
    returned = setup_here(box, "--content-dir", str(missing))
    out = capsys.readouterr().out
    assert returned == 1, out
    assert re.search(r"^PROBLEM\s+Stopped: there is no dev-home at ", out, re.M), out
    assert fake_gh.calls == [("auth", "status")], fake_gh.calls
    assert not (missing / ".git").exists()


def test_the_question_about_a_missing_dev_home_stands_apart_and_marks_its_keys(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
) -> None:
    person.echo = True
    person.answers[CHOICE] = "s"
    returned = setup_here(box, "--content-dir", str(box.root / "not-yet-dev-home"))
    out = capsys.readouterr().out
    assert returned == 1, out
    # Broken only at spaces, wherever the folder's path leaves them.
    shown = (
        r"\n\nThere[ \n]is[ \n]no[ \n]dev-home[ \n]at[ \n]\S*not-yet-dev-home[ \n]yet\.\n\nClone "
        r"your existing dev-home from GitHub \('c'\), create a new private one \('n'\), or stop "
        r"here \('s'\)\? \[s\]: s\n"
    )
    # The output starts on a line of its own.
    assert re.search(shown, "\n" + out), out


@pytest.mark.parametrize(
    ("trouble", "problem"),
    [
        ("no gh", r"needs the GitHub CLI \(gh\)"),
        ("signed out", r"the GitHub CLI is not signed in"),
        ("clone fails", r"Could not clone dev-home\. gh: gh: repo clone failed on purpose"),
    ],
)
def test_says_what_stopped_a_clone(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    trouble: str,
    problem: str,
) -> None:
    if trouble == "no gh":
        monkeypatch.setattr(shared_module(box, "hosts.github"), "find_program", lambda name: None)
    elif trouble == "signed out":
        fake_gh.failing = ("auth", "status")
    else:
        fake_gh.failing = ("repo", "clone")
    person.answers.update({CHOICE: "c", REPO_NAME: ""})
    missing = box.root / "not-yet-dev-home"
    before = settings.read_bytes()
    returned = setup_here(box, "--content-dir", str(missing))
    out = capsys.readouterr().out
    assert returned == 1, out
    assert re.search(rf"^PROBLEM\s+.*{problem}", out, re.M), out
    assert not (missing / ".git").exists()
    # Nothing is saved before dev-home is in place, so the next run offers to clone it again.
    assert settings.read_bytes() == before


def test_a_clone_that_fails_partway_leaves_no_dev_home_and_says_why(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # As when a file name Windows refuses stops the checkout. git says "Cloning into" first.
    fake_gh.fail_after_clone = [
        "Cloning into 'partway-dev-home.cloning'...",
        "error: invalid path 'knowledge/a:b.md'",
        "fatal: unable to checkout working tree",
        "warning: Clone succeeded, but checkout failed.",
    ]
    person.answers.update({CHOICE: "c", REPO_NAME: ""})
    missing = box.root / "partway-dev-home"
    cloning = box.root / "partway-dev-home.cloning"
    before = settings.read_bytes()
    returned = setup_here(box, "--content-dir", str(missing))
    out = capsys.readouterr().out
    assert returned == 1, out
    problem = r"^PROBLEM\s+Could not clone dev-home\. gh: error: invalid path 'knowledge/a:b\.md'$"
    assert re.search(problem, out, re.M), out
    assert re.search(r"^REMOVED\s+.*partway-dev-home\.cloning, left by a clone ", out, re.M), out
    # Nothing is left that a later run could take for a dev-home.
    assert not missing.exists()
    assert not cloning.exists()
    assert settings.read_bytes() == before


def test_leaves_a_folder_in_the_clones_way_that_setup_didnt_leave(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
) -> None:
    missing = box.root / "blocked-dev-home"
    cloning = box.root / "blocked-dev-home.cloning"
    write_text(cloning / "notes.md", "# Someone's notes\n")
    person.answers.update({CHOICE: "c", REPO_NAME: ""})
    returned = setup_here(box, "--content-dir", str(missing))
    out = capsys.readouterr().out
    assert returned == 1, out
    problem = r"^PROBLEM\s+.*blocked-dev-home\.cloning is in the way of cloning dev-home"
    assert re.search(problem, out, re.M), out
    assert (cloning / "notes.md").is_file()
    assert not any(call[:2] == ("repo", "clone") for call in fake_gh.calls), fake_gh.calls
    assert not missing.exists()


def test_leaves_a_link_in_the_cloning_folders_place_and_what_it_leads_to(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
) -> None:
    missing = box.root / "linked-away-dev-home"
    cloning = box.root / "linked-away-dev-home.cloning"
    elsewhere = box.root / "someones-repo"
    git("init", "--quiet", str(elsewhere))
    write_text(elsewhere / "notes.md", "# Notes\n")
    make_junction(cloning, elsewhere)
    person.answers.update({CHOICE: "c", REPO_NAME: ""})
    returned = setup_here(box, "--content-dir", str(missing))
    out = capsys.readouterr().out
    assert returned == 1, out
    problem = r"^PROBLEM\s+.*linked-away-dev-home\.cloning is in the way of cloning dev-home"
    assert re.search(problem, out, re.M), out
    assert os.path.isjunction(cloning)
    assert (elsewhere / "notes.md").is_file()
    assert not any(call[:2] == ("repo", "clone") for call in fake_gh.calls), fake_gh.calls


def test_a_dev_home_folder_linked_to_nothing_stops_setup_before_it_asks_and_keeps_the_link(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # As when the drive the link leads to isn't plugged in: what's there may be the real dev-home.
    link = box.root / "unplugged-dev-home"
    gone = box.root / "unplugged-drive" / "dev-home"
    gone.mkdir(parents=True)
    make_junction(link, gone)
    gone.rmdir()
    returned = setup_here(box, "--content-dir", str(link))
    out = capsys.readouterr().out
    assert returned == 1, out
    problem = (
        r"^PROBLEM\s+dev-home's folder .*unplugged-dev-home is a link to .*, which isn't there"
    )
    assert re.search(problem, out, re.M), out
    assert os.path.isjunction(link)
    # Neither cloned nor created: setup didn't ask which.
    assert not any(re.search(CHOICE, question) for question in person.asked), person.asked


def test_puts_the_empty_dev_home_folder_back_when_the_clone_cant_be_moved(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # A link to it, such as from another drive, has to keep leading somewhere.
    empty = box.root / "kept-empty-dev-home"
    empty.mkdir()
    refuse_moving(box, box.root / "kept-empty-dev-home.cloning", monkeypatch, [-1])
    person.answers.update({CHOICE: "c", REPO_NAME: ""})
    returned = setup_here(box, "--content-dir", str(empty))
    out = capsys.readouterr().out
    assert returned == 1, out
    assert re.search(r"^PROBLEM\s+Cloned dev-home into .*, but could not move it", out, re.M), out
    assert empty.is_dir()
    assert not any(empty.iterdir())


def test_says_so_when_another_run_left_dev_homes_folder_half_made(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    sync = shared_module(box, "sync")
    lock = shared_module(box, "setup").NEW_DEV_HOME_LOCK
    lock.parent.mkdir(parents=True, exist_ok=True)
    half_made = box.root / "half-made-by-another-run"
    holds, waits = threading.Event(), threading.Event()
    try_lock = sync.try_lock

    def watching(handle: Any) -> bool:
        got: bool = try_lock(handle)
        if not got:
            waits.set()
        return got

    monkeypatch.setattr(sync, "try_lock", watching)

    def other_run() -> None:
        # As when the other run's create stops after writing the files, before git init: a
        # dev-home.json, but no .git.
        with sync.holding(lock):
            holds.set()
            waits.wait(30)
            with writing_meanwhile(box):
                text = shared_module(box, "settings").dev_home_text({}, False)
                write_text(half_made / "dev-home.json", text)

    other = threading.Thread(target=other_run)
    other.start()
    assert holds.wait(30)
    person.answers.update({CHOICE: "n", NEW_NAME: ""})
    returned = setup_here(box, "--content-dir", str(half_made))
    other.join(30)
    out = capsys.readouterr().out
    assert returned == 1, out
    problem = r"^PROBLEM\s+Setup changed nothing: .*half-made-by-another-run has files in it now"
    assert re.search(problem, out, re.M), out
    assert not any(call[:2] == ("repo", "create") for call in fake_gh.calls), fake_gh.calls


def test_a_run_that_ends_without_dev_home_always_says_why(
    box: Sandbox,
    settings: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Whatever stopped it without a line of its own, the run doesn't pass for a good one.
    code = shared_module(box, "setup")
    monkeypatch.setattr(code.Setup, "initialize_content_repo", lambda self, path, values: None)
    missing = box.root / "never-made-dev-home"
    returned = setup_here(box, "--content-dir", str(missing))
    out = capsys.readouterr().out
    assert returned == 1, out
    assert re.search(r"^PROBLEM\s+There is still no dev-home at .*never-made-dev-home", out, re.M)


def test_says_which_folders_to_close_when_the_empty_dev_home_folder_is_held_open(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Windows refuses to remove a folder that's a program's current folder, such as a terminal's.
    held = box.root / "terminal-in-dev-home"
    held.mkdir()
    rmdir = Path.rmdir

    def refusing(self: Path) -> None:
        if os.path.normcase(self) == os.path.normcase(held):
            raise PermissionError(13, "The process cannot access the file", str(self))
        rmdir(self)

    monkeypatch.setattr(Path, "rmdir", refusing)
    monkeypatch.setattr(shared_module(box, "setup"), "MOVE_WAIT_SECONDS", 0)
    person.answers.update({CHOICE: "c", REPO_NAME: ""})
    returned = setup_here(box, "--content-dir", str(held))
    out = capsys.readouterr().out
    assert returned == 1, out
    problem = (
        r"^PROBLEM\s+Cloned dev-home into .*terminal-in-dev-home\.cloning, but could not move it "
        r"to .*terminal-in-dev-home\. Close any program using either folder, such as a terminal "
        r"open in .*terminal-in-dev-home, then run setup again\. PermissionError: "
    )
    assert re.search(problem, out, re.M), out
    assert held.is_dir()


@pytest.mark.parametrize(
    ("answers", "command"),
    [({CHOICE: "c", REPO_NAME: ""}, "clone"), ({CHOICE: "n", NEW_NAME: ""}, "create")],
    ids=["clone", "create"],
)
def test_changes_nothing_while_another_run_of_setup_holds_the_new_dev_homes_lock(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    answers: dict[str, str],
    command: str,
) -> None:
    sync = shared_module(box, "sync")
    monkeypatch.setattr(sync, "LOCK_WAIT_SECONDS", 0)
    lock = shared_module(box, "setup").NEW_DEV_HOME_LOCK
    lock.parent.mkdir(parents=True, exist_ok=True)
    missing = box.root / f"contended-{command}-dev-home"
    person.answers.update(answers)
    with sync.holding(lock) as owned:
        assert owned
        returned = setup_here(box, "--content-dir", str(missing))
    out = capsys.readouterr().out
    assert returned == 1, out
    problem = (
        r"^PROBLEM\s+Setup changed nothing: another run of setup has been cloning or creating "
        r"dev-home"
    )
    assert re.search(problem, out, re.M), out
    assert not any(call[:2] == ("repo", command) for call in fake_gh.calls), fake_gh.calls
    assert not missing.exists()


def test_a_preview_says_it_would_delete_an_unfinished_clone_then_clone(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
) -> None:
    missing = box.root / "previewed-dev-home"
    cloning = box.root / "previewed-dev-home.cloning"
    git("init", "--quiet", str(cloning))
    person.answers.update({CHOICE: "c", REPO_NAME: ""})
    setup_here(box, "--what-if", "--content-dir", str(missing))
    out = capsys.readouterr().out
    delete = (
        r"^What if: Delete what's left by a clone of dev-home that didn't finish: "
        r".*previewed-dev-home\.cloning$"
    )
    assert re.search(delete, out, re.M), out
    assert re.search(r"^What if: Clone dev-home from GitHub: .*previewed-dev-home$", out, re.M), out
    assert (cloning / ".git").is_dir()
    assert not any(call[:2] == ("repo", "clone") for call in fake_gh.calls), fake_gh.calls
    assert not missing.exists()


def test_a_clone_that_isnt_a_dev_home_gets_only_the_clones_git_config(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Such as a project's repo, named by mistake at the clone question.
    source = box.root / "a-project.git"
    git("init", "--quiet", "--bare", "-b", "main", str(source))
    work = box.root / "a-project-work"
    git("clone", "--quiet", str(source), str(work))
    write_text(work / "README.md", "# a project\n")
    git("-C", str(work), "add", "--all")
    git("-C", str(work), "commit", "--quiet", "-m", "test: project")
    git("-C", str(work), "push", "--quiet", "origin", "main")
    fake_gh.clone_from = source
    person.answers.update({CHOICE: "c", REPO_NAME: "a-project"})
    cloned = box.root / "wrong-clone"
    returned = setup_here(box, "--content-dir", str(cloned))
    out = capsys.readouterr().out
    assert returned == 1, out
    assert re.search(r"^PROBLEM\s+.*wrong-clone doesn't look like a dev-home", out, re.M), out
    # The clone's long-path option, but none of the settings setup makes in a dev-home.
    config = git("-C", str(cloned), "config", "--local", "--list")
    assert "core.longpaths=true" in config, config
    assert not any(line.startswith(("commit.gpgsign=", "pull.rebase=")) for line in config), config


def test_a_git_step_that_fails_while_creating_says_which(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # git with no name or email to commit with, as on a new PC.
    empty = box.root / "empty-gitconfig"
    write_text(empty, "")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(empty))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "user.useConfigOnly")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "true")
    for name in (
        "GIT_AUTHOR_NAME",
        "GIT_AUTHOR_EMAIL",
        "GIT_COMMITTER_NAME",
        "GIT_COMMITTER_EMAIL",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.delenv("EMAIL", raising=False)
    person.answers.update({CHOICE: "n", NEW_NAME: ""})
    half_made = box.root / "half-made-dev-home"
    returned = setup_here(box, "--content-dir", str(half_made))
    out = capsys.readouterr().out
    assert returned == 1, out
    pattern = r"^PROBLEM\s+Could not set up the repo in .*: git commit failed\. git: \S"
    assert re.search(pattern, out, re.M), out
    assert not any(call[:2] == ("repo", "create") for call in fake_gh.calls), fake_gh.calls
    # Then it says what that left, and how to start over.
    assert re.search(r"^PROBLEM\s+.* is a git repo with no commits", out, re.M), out


# Last in this file: these leave the profile's generated files built from another dev-home.


def test_clones_an_existing_dev_home(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
) -> None:
    person.answers.update({CHOICE: "c", REPO_NAME: ""})
    cloned = box.root / "cloned-dev-home"
    cloning = box.root / "cloned-dev-home.cloning"
    setup_here(box, "--content-dir", str(cloned))
    out = capsys.readouterr().out
    # Into a folder beside dev-home's, moved into place once the clone is complete.
    clone = ("repo", "clone", "dev-home", str(cloning), "--", "-c", "core.longpaths=true")
    assert clone in fake_gh.calls, fake_gh.calls
    # On from the clone's start, so a path past Windows' limit can't stop the checkout.
    assert "core.longpaths=true" in fake_gh.clone_config, fake_gh.clone_config
    assert re.search(r"^CREATED\s+Cloned dev-home into ", out, re.M), out
    assert (cloned / "skills" / "mine" / "SKILL.md").is_file()
    assert not cloning.exists()


@pytest.mark.parametrize("command", ["clone", "create"])
def test_another_host_takes_only_its_entry_and_its_module(
    box: Sandbox,
    settings: Path,
    person: Person,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    command: str,
) -> None:
    # A made-up host, as one added later is (decision 0086): setup's own steps, such as the
    # cloning folder and the new dev-home's first commit, serve it as they are, and its questions
    # name it (test_hosts.py checks every line).
    hosts = shared_module(box, "hosts")
    example = hosts.Host("Example Host", "example")
    calls: list[tuple[str, str, Path]] = []

    def clone(name: str, folder: Path) -> str:
        calls.append(("clone", name, folder))
        git("clone", "--quiet", str(box.remote), str(folder))
        return ""

    def create(name: str, folder: Path) -> str:
        calls.append(("create", name, folder))
        return "example: failed on purpose."

    module = SimpleNamespace(
        NAME_HELP="its address", not_ready=lambda: "", clone=clone, create=create
    )
    monkeypatch.setattr(hosts, "HOSTS", (example,))
    monkeypatch.setattr(hosts, "code_for", {example: module}.__getitem__)
    person.echo = True
    person.answers.update({CHOICE: command[0] if command == "clone" else "n"})
    person.answers[r"^Your dev-home repo on Example Host: its address \[dev-home\]: $"] = "mine"
    person.answers[r"^Name for the new private repo on Example Host \[dev-home\]: $"] = "mine"
    path = box.root / f"example-{command}-dev-home"
    setup_here(box, "--content-dir", str(path))
    out = capsys.readouterr().out
    where = path.with_name(path.name + ".cloning") if command == "clone" else path
    assert calls == [(command, "mine", where)], out
    assert (path / "dev-home.json").is_file(), out
    if command == "create":
        problem = r"^PROBLEM\s+Created dev-home in .*, but not on Example Host\. example: failed "
        assert re.search(problem, out, re.M), out
    assert "Clone your existing dev-home from Example Host ('c')" in out, out


def test_clones_through_a_dev_home_folder_that_links_to_an_empty_one(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Such as dev-home's folder linked to an empty one on another drive.
    link = box.root / "linked-dev-home"
    target = box.root / "other-drive" / "dev-home"
    target.mkdir(parents=True)
    make_junction(link, target)
    person.answers.update({CHOICE: "c", REPO_NAME: ""})
    setup_here(box, "--content-dir", str(link))
    out = capsys.readouterr().out
    assert re.search(r"^CREATED\s+Cloned dev-home into .*linked-dev-home$", out, re.M), out
    # The clone went beside where the link leads, then into it, and the link stayed.
    beside = os.path.normcase(box.root / "other-drive" / "dev-home.cloning")
    clones = [call for call in fake_gh.calls if call[:2] == ("repo", "clone")]
    assert [os.path.normcase(call[3]) for call in clones][-1:] == [beside], clones
    assert os.path.isjunction(link)
    assert (target / "skills" / "mine" / "SKILL.md").is_file()
    assert not os.path.lexists(beside)


@pytest.mark.parametrize(
    ("answers", "command"),
    [({CHOICE: "c", REPO_NAME: ""}, "clone"), ({CHOICE: "n", NEW_NAME: ""}, "create")],
    ids=["clone", "create"],
)
def test_uses_the_dev_home_another_run_cloned_while_this_one_waited(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    answers: dict[str, str],
    command: str,
) -> None:
    sync = shared_module(box, "sync")
    lock = shared_module(box, "setup").NEW_DEV_HOME_LOCK
    lock.parent.mkdir(parents=True, exist_ok=True)
    cloned = box.root / f"raced-{command}-dev-home"
    # The other run clones only once this one is waiting for the lock.
    holds, waits = threading.Event(), threading.Event()
    try_lock = sync.try_lock

    def watching(handle: Any) -> bool:
        got: bool = try_lock(handle)
        if not got:
            waits.set()
        return got

    monkeypatch.setattr(sync, "try_lock", watching)

    def other_run() -> None:
        with sync.holding(lock):
            holds.set()
            waits.wait(30)
            git("clone", "--quiet", str(box.remote), str(cloned))

    other = threading.Thread(target=other_run)
    other.start()
    assert holds.wait(30)
    # Whether this run was to clone or to create, it uses the dev-home the other run put there.
    person.answers.update(answers)
    setup_here(box, "--content-dir", str(cloned))
    other.join(30)
    out = capsys.readouterr().out
    assert waits.is_set()
    assert re.search(r"^OK\s+Another run of setup put dev-home in place at ", out, re.M), out
    assert not any(call[:2] == ("repo", command) for call in fake_gh.calls), fake_gh.calls
    assert (cloned / "skills" / "mine" / "SKILL.md").is_file()


def test_clones_through_a_chain_of_links_and_keeps_every_link(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # dev-home's folder links to a link of the end user's, which leads to an empty folder.
    first = box.root / "chained-dev-home"
    middle = box.root / "chain-middle" / "dev-home"
    end = box.root / "chain-end" / "dev-home"
    end.mkdir(parents=True)
    middle.parent.mkdir()
    make_junction(middle, end)
    make_junction(first, middle)
    person.answers.update({CHOICE: "c", REPO_NAME: ""})
    setup_here(box, "--content-dir", str(first))
    out = capsys.readouterr().out
    assert re.search(r"^CREATED\s+Cloned dev-home into .*chained-dev-home$", out, re.M), out
    assert os.path.isjunction(first)
    assert os.path.isjunction(middle)
    assert (end / "skills" / "mine" / "SKILL.md").is_file()


def test_deletes_what_a_stopped_clone_left_without_following_its_links(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # What a clone killed partway through its checkout leaves: a repo with no index, and git's
    # read-only object files.
    cloned = box.root / "restarted-dev-home"
    cloning = box.root / "restarted-dev-home.cloning"
    git("clone", "--quiet", str(box.remote), str(cloning))
    (cloning / ".git" / "index").unlink()
    # A link inside, as git makes for a tracked symbolic link when core.symlinks is on, whose
    # target the delete leaves alone. Python's own delete has stopped at a junction since 3.8,
    # so this checks the outcome, which taking the links out first keeps on any version.
    outside = box.root / "outside-the-clone"
    write_text(outside / "keep.md", "kept\n")
    make_junction(cloning / "skills" / "linked", outside)
    # A path past Windows' limit, which a clone with core.longpaths can make.
    deep = Path("\\\\?\\" + str(cloning / ("d" * 60) / ("e" * 60) / ("f" * 60) / ("g" * 60)))
    write_text(deep / "long.md", "long\n")
    assert len(str(deep / "long.md")) > 260
    person.answers.update({CHOICE: "c", REPO_NAME: ""})
    setup_here(box, "--content-dir", str(cloned))
    out = capsys.readouterr().out
    assert re.search(r"^REMOVED\s+.*restarted-dev-home\.cloning, left by a clone ", out, re.M), out
    assert re.search(r"^CREATED\s+Cloned dev-home into ", out, re.M), out
    assert (outside / "keep.md").read_text(encoding="utf-8") == "kept\n"
    assert not os.path.lexists(cloning)
    assert (cloned / "skills" / "mine" / "SKILL.md").is_file()


def refuse_moving(
    box: Sandbox, cloning: Path, monkeypatch: pytest.MonkeyPatch, times: list[int]
) -> None:
    """Makes Windows refuse to move the cloning folder, as while a program holds a file in it open,
    while times[0] isn't 0, counting it down at each try, so a negative count refuses every time.
    Setup waits no time between tries."""
    rename = Path.rename

    def refusing(self: Path, target: Any) -> Path:
        if os.path.normcase(self) == os.path.normcase(cloning) and times[0]:
            times[0] -= 1
            raise PermissionError(13, "Access is denied", str(self))
        return rename(self, target)

    monkeypatch.setattr(Path, "rename", refusing)
    monkeypatch.setattr(shared_module(box, "setup"), "MOVE_WAIT_SECONDS", 0)


def test_moves_the_clone_into_place_once_windows_lets_it(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    cloned = box.root / "busy-dev-home"
    cloning = box.root / "busy-dev-home.cloning"
    # An empty folder, which setup's folder check lets through, and the move takes its place.
    cloned.mkdir()
    times = [2]
    refuse_moving(box, cloning, monkeypatch, times)
    person.answers.update({CHOICE: "c", REPO_NAME: ""})
    setup_here(box, "--content-dir", str(cloned))
    out = capsys.readouterr().out
    assert times == [0]
    assert re.search(r"^CREATED\s+Cloned dev-home into ", out, re.M), out
    assert not cloning.exists()
    assert (cloned / "skills" / "mine" / "SKILL.md").is_file()


def test_says_when_the_clone_cant_be_moved_and_starts_over_next_time(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    cloned = box.root / "stuck-dev-home"
    cloning = box.root / "stuck-dev-home.cloning"
    times = [-1]
    refuse_moving(box, cloning, monkeypatch, times)
    person.answers.update({CHOICE: "c", REPO_NAME: ""})
    returned = setup_here(box, "--content-dir", str(cloned))
    out = capsys.readouterr().out
    assert returned == 1, out
    problem = (
        r"^PROBLEM\s+Cloned dev-home into .*stuck-dev-home\.cloning, but could not move it to "
        r".*stuck-dev-home\. Close any program using either folder, such as a terminal open in "
        r".*stuck-dev-home, then run setup again\. PermissionError: "
    )
    assert re.search(problem, out, re.M), out
    assert not cloned.exists()
    # Once Windows lets go, the next run deletes that clone and clones again.
    times[0] = 0
    setup_here(box, "--content-dir", str(cloned))
    out = capsys.readouterr().out
    assert re.search(r"^REMOVED\s+.*stuck-dev-home\.cloning, left by a clone ", out, re.M), out
    assert re.search(r"^CREATED\s+Cloned dev-home into ", out, re.M), out
    assert (cloned / "skills" / "mine" / "SKILL.md").is_file()


def test_a_delete_that_stops_partway_leaves_a_clone_the_next_run_deletes(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
) -> None:
    cloned = box.root / "held-dev-home"
    cloning = box.root / "held-dev-home.cloning"
    git("clone", "--quiet", str(box.remote), str(cloning))
    # Windows refuses to delete a file a program holds open.
    held = cloning / "knowledge" / "held.md"
    write_text(held, "Open in another program.\n")
    person.answers.update({CHOICE: "c", REPO_NAME: ""})
    with held.open(encoding="utf-8"):
        returned = setup_here(box, "--content-dir", str(cloned))
    out = capsys.readouterr().out
    assert returned == 1, out
    problem = r"^PROBLEM\s+Could not delete .*held-dev-home\.cloning, left by a clone "
    assert re.search(problem, out, re.M), out
    # .git goes last, so what's left is still a clone, which the next run deletes.
    assert (cloning / ".git").is_dir()
    setup_here(box, "--content-dir", str(cloned))
    out = capsys.readouterr().out
    assert re.search(r"^REMOVED\s+.*held-dev-home\.cloning, left by a clone ", out, re.M), out
    assert (cloned / "skills" / "mine" / "SKILL.md").is_file()


def test_a_new_dev_home_github_refuses_is_kept_with_the_command_to_finish(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
) -> None:
    fake_gh.failing = ("repo", "create")
    person.answers.update({CHOICE: "n", NEW_NAME: "taken"})
    new_home = box.root / "not-on-github-dev-home"
    returned = setup_here(box, "--content-dir", str(new_home))
    out = capsys.readouterr().out
    assert returned == 1, out
    pattern = (
        r"^PROBLEM\s+Created dev-home in .*, but not on GitHub\. gh: gh: repo create failed on "
        r"purpose\. Once that is fixed, run: gh repo create taken --private --source "
    )
    assert re.search(pattern, out, re.M), out
    # Then the my-rules.md files, for each agent set up.
    subjects = git("-C", str(new_home), "log", "--format=%s")
    created, added = "dev-home: new dev-home", "rules: add my-rules.md"
    assert subjects == [on_this_pc(box, added), on_this_pc(box, created)], subjects


def test_creates_a_new_dev_home_from_templates_and_dev_home_json(
    box: Sandbox,
    settings: Path,
    person: Person,
    fake_gh: FakeGh,
    capsys: pytest.CaptureFixture[str],
) -> None:
    person.answers.update({CHOICE: "n", NEW_NAME: "my-dev-home"})
    new_home = box.root / "new-dev-home"
    returned = setup_here(box, "--content-dir", str(new_home))
    out = capsys.readouterr().out
    agents = (new_home / "AGENTS.md").read_text(encoding="utf-8")
    subjects = git("-C", str(new_home), "log", "--format=%s")
    first = git("-C", str(new_home), "show", "--name-only", "--format=", "HEAD~1")
    signing = git("-C", str(new_home), "config", "--local", "--get", "commit.gpgsign")
    toolkit = str(box.toolkit).replace("\\", "/")
    assert re.search(r"^CREATED\s+New private repo my-dev-home on GitHub", out, re.M), out
    assert f"{toolkit}/sync.py" in agents
    # The files in templates/dev-home/, with dev-home.json and the knowledge index, then the
    # my-rules.md files, each empty, for each agent set up. AGENTS.md and CLAUDE.md hold this
    # PC's commands, so they're written but never committed, and git ignores them.
    created, added = "dev-home: new dev-home", "rules: add my-rules.md"
    assert subjects == [on_this_pc(box, added), on_this_pc(box, created)], subjects
    assert sorted(first) == [
        ".gitattributes",
        ".gitignore",
        "README.md",
        "dev-home.json",
        "knowledge/README.md",
    ], first
    assert (new_home / "CLAUDE.md").is_file()
    ignored = git("-C", str(new_home), "status", "--porcelain", "--ignored", "--", "*.md")
    assert sorted(ignored) == ["!! AGENTS.md", "!! CLAUDE.md"], ignored
    assert (new_home / "knowledge" / "README.md").read_text(encoding="utf-8") == (
        "# Knowledge base\n"
    )
    assert (new_home / "rules" / "_all-agents" / "mine" / "my-rules.md").read_bytes() == b""
    assert signing == ["false"]
    # A new dev-home starts with one active copy, without a question, and with the version of
    # dev-home-toolkit's files it has.
    files = shared_module(box, "dev_home_files")
    assert json.loads((new_home / "dev-home.json").read_text(encoding="utf-8")) == {
        "schemaVersion": 1,
        "multiMachine": False,
        "files": files.this_toolkit().entry,
    }
    assert {name: (new_home / name).read_bytes() for name in files.FILES} == files.templates()
    copies = (ELSEWHERE, ELSEWHERE_YES, ELSEWHERE_NO)
    assert not any(re.search(p, asked) for p in copies for asked in person.asked), person.asked
    create = ("repo", "create", "my-dev-home", "--private", "--source", str(new_home))
    assert any(call[: len(create)] == create for call in fake_gh.calls), fake_gh.calls
    # Any problem left comes from the sandbox's other dev-home: a link to it, which setup leaves
    # alone, or a settings change for the new one, which nobody answers here.
    problems = [line for line in out.splitlines() if line.startswith("PROBLEM")]
    assert returned == (1 if problems else 0), out
    assert all(re.search(r"left it alone|left unchanged", line) for line in problems), out


# A hand edit to dev-home's AGENTS.md or CLAUDE.md, at a console.

DELETE_EDITS = r"^Delete these edits for good, and put back setup's AGENTS\.md\? \[y/N\]: $"


@dataclass(frozen=True)
class Edited:
    """dev-home's AGENTS.md, setup's text for it, the file with a hand edit, and the test
    profile's Recycle Bin, which setup uses in place of the real one."""

    path: Path
    setups: bytes
    edited: bytes
    bin: Path


@pytest.fixture
def edited(box: Sandbox) -> Iterator[Edited]:
    """dev-home's AGENTS.md with a hand edit, put back as it was after the test, with setup's
    copy of it, and the test profile's Recycle Bin emptied."""
    path = box.content / "AGENTS.md"
    copy = box.generated / "last-written" / shared_module(box, "rules").copy_name(path)
    setups, copy_before = path.read_bytes(), copy.read_bytes()
    path.write_bytes(setups + b"- A hand edit.\n")
    found = Edited(path, setups, path.read_bytes(), box.profile / "Recycle Bin")
    yield found
    path.write_bytes(setups)
    copy.write_bytes(copy_before)
    if found.bin.is_dir():
        shutil.rmtree(found.bin)
    else:
        found.bin.unlink(missing_ok=True)


@pytest.mark.parametrize("answer", ["y", "n", ""])
def test_at_a_console_a_hand_edit_the_bin_cant_take_is_shown_then_deleted_or_left(
    box: Sandbox, person: Person, edited: Edited, capsys: pytest.CaptureFixture[str], answer: str
) -> None:
    # A file in the bin's place: the bin can't take anything. Enter leaves the file.
    write_text(edited.bin, "")
    person.answers.update({MENU: "", DELETE_EDITS: answer})
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert any(re.search(DELETE_EDITS, asked) for asked in person.asked), person.asked
    shown = (
        "dev-home's AGENTS.md has edits setup didn't make. Setup sent a copy of the file to the "
        "Recycle Bin, and the bin couldn't take it. The test profile's bin couldn't take it: "
    )
    assert shown in out, out
    assert "The edits, against what setup last wrote:" in out, out
    assert re.search(r"\+ - A hand edit\.", out), out
    assert f"so you can copy anything from {edited.path} first." in out, out
    if answer == "y":
        assert returned == 0, out
        pattern = (
            r"^WROTE\s+dev-home's AGENTS\.md, put back: its edits are deleted, as you chose\. "
            r"Setup rewrites this file on every run"
        )
        assert re.search(pattern, out, re.M), out
        assert edited.path.read_bytes() == edited.setups
    else:
        assert returned == 1, out
        pattern = r"^PROBLEM\s+dev-home's AGENTS\.md: .* so setup left the file as edited\."
        assert re.search(pattern, out, re.M), out
        assert edited.path.read_bytes() == edited.edited


def test_at_a_console_what_if_neither_asks_about_a_hand_edit_nor_sends_it_to_the_bin(
    box: Sandbox, person: Person, edited: Edited, capsys: pytest.CaptureFixture[str]
) -> None:
    write_text(edited.bin, "")
    person.answers.update({MENU: "", DELETE_EDITS: "y"})
    setup_here(box, "--what-if")
    out = capsys.readouterr().out
    assert not any(re.search(DELETE_EDITS, asked) for asked in person.asked), person.asked
    assert "What if: Send its edits to the Recycle Bin, then put back setup's file: " in out, out
    assert edited.path.read_bytes() == edited.edited
    assert edited.bin.is_file()


def test_at_a_console_a_hand_edit_the_bin_takes_is_put_back_without_a_question(
    box: Sandbox, person: Person, edited: Edited, capsys: pytest.CaptureFixture[str]
) -> None:
    person.answers[MENU] = ""
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 0, out
    assert not any(re.search(DELETE_EDITS, asked) for asked in person.asked), person.asked
    assert re.search(r"^WROTE\s+dev-home's AGENTS\.md, put back: it had edits", out, re.M), out
    assert edited.path.read_bytes() == edited.setups
    assert (edited.bin / "AGENTS from dev-home, as edited.md").read_bytes() == edited.edited


def test_at_a_console_an_edit_made_after_the_question_goes_to_the_bin_as_a_new_one(
    box: Sandbox, person: Person, edited: Edited, capsys: pytest.CaptureFixture[str]
) -> None:
    # The answer was for the file as it was shown, so the work doesn't act on it once the file
    # changes, such as in another session: that edit goes to the bin, which can take it now.
    write_text(edited.bin, "")
    again = edited.edited + b"- Another edit.\n"

    def answer_and_edit(prompt: str) -> str:
        edited.bin.unlink()
        edited.path.write_bytes(again)
        return "y"

    person.answers.update({MENU: "", DELETE_EDITS: answer_and_edit})
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 0, out
    assert re.search(r"^WROTE\s+dev-home's AGENTS\.md, put back: it had edits", out, re.M), out
    assert edited.path.read_bytes() == edited.setups
    assert (edited.bin / "AGENTS from dev-home, as edited.md").read_bytes() == again


# Rules setup didn't write in an agent's rules file, at a console.

WHERE = r"^Number, or Enter to decide later: $"


@dataclass(frozen=True)
class InTheWay:
    """A Codex home's AGENTS.md that setup didn't write, which was there before it, with no copy
    of what setup wrote there; its text; this PC's folder under rules/pcs/; and the test profile's
    Recycle Bin."""

    path: Path
    text: bytes
    pc: str
    bin: Path

    def moved(self, box: Sandbox, folder: str) -> Path:
        """Where setup moves it, in a folder of rules/."""
        return box.content / "rules" / folder / f"moved-{self.pc}-codex-agents.md"


@pytest.fixture
def in_the_way(box: Sandbox) -> Iterator[InTheWay]:
    """A Codex home's AGENTS.md that setup didn't write (see InTheWay). Afterwards, the file and
    setup's copy are put back, what the test moved into rules/ is removed, and the test profile's
    Recycle Bin is emptied."""
    home = box.profile / ".codex"
    path = home / "AGENTS.md"
    copy = box.generated / "last-written" / shared_module(box, "rules").copy_name(home)
    before, copy_before = path.read_bytes(), copy.read_bytes()
    text = b"# Mine\n\n- My own Codex rule.\n"
    path.write_bytes(text)
    copy.unlink()
    pc = shared_module(box, "rules").pc_folder(shared_module(box, "computer").computer_name())
    found = InTheWay(path, text, pc, box.profile / "Recycle Bin")
    with moved_rules_removed(box):
        yield found
        path.write_bytes(before)
        copy.write_bytes(copy_before)
    if found.bin.is_dir():
        shutil.rmtree(found.bin)
    else:
        found.bin.unlink(missing_ok=True)


def waiting_files(box: Sandbox) -> list[Path]:
    """The files in the sandbox's unanswered/ folders."""
    return [path for path in (box.content / "rules").rglob("*.md") if "unanswered" in path.parts]


def last_commit(box: Sandbox) -> list[str]:
    """The subject of dev-home's last commit, then the files it changed, a moved file under both
    of its names."""
    lines = git("-C", str(box.content), "log", "-1", "--no-renames", "--name-only", "--format=%s")
    return [lines[0], *sorted(lines[2:])]


@pytest.mark.parametrize(
    ("answer", "level"),
    [("1", "_all-agents"), ("2", "codex"), ("3", "pcs/{pc}/_all-agents"), ("4", "pcs/{pc}/codex")],
)
def test_at_a_console_lines_setup_didnt_write_move_into_the_mine_picked(
    box: Sandbox,
    person: Person,
    in_the_way: InTheWay,
    capsys: pytest.CaptureFixture[str],
    answer: str,
    level: str,
) -> None:
    person.answers.update({MENU: "", WHERE: answer})
    returned = setup_here(box)
    out = capsys.readouterr().out
    level = level.format(pc=in_the_way.pc)
    moved = in_the_way.moved(box, f"{level}/mine")
    assert returned == 0, out
    shown = (
        f"{in_the_way.path} was there before setup wrote Codex's rules there. Setup writes its own "
        "file there, so these rules move into your rules, in dev-home:\n\n    # Mine\n\n"
        "    - My own Codex rule.\n\nWhere do they go? Until you say, they wait in "
        f"rules/pcs/{in_the_way.pc}/codex/unanswered/, and load only in {in_the_way.path}.\n"
    )
    assert shown in out, out
    for level_shown in ("_all-agents", "codex", f"pcs/{in_the_way.pc}/_all-agents"):
        assert f"rules/{level_shown}/mine/\n" in out, out
    assert "  5  drop them, to the Recycle Bin\n" in out, out
    relative = moved.relative_to(box.content).as_posix()
    pattern = (
        r"^WROTE\s+The rules in .*AGENTS\.md, from before setup, moved into your rules: "
        rf"{re.escape(relative)}$"
    )
    assert re.search(pattern, out, re.M), out
    subject = f"rules: move lines setup didn't write in .codex/AGENTS.md into {level}/mine"
    assert last_commit(box) == [on_this_pc(box, subject), relative]
    assert moved.read_text(encoding="utf-8").endswith("-->\n\n# Mine\n\n- My own Codex rule.\n")
    assert waiting_files(box) == []
    assert not re.search(r"^NEW\s+Setup set aside rules", out, re.M), out
    # Codex loads the rule from there, as one of the user's own.
    assert b"\n\n# Mine\n\n- My own Codex rule.\n" in in_the_way.path.read_bytes()


def test_at_a_console_setups_own_file_with_no_copy_asks_nothing_about_the_skills_blocks(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    # With no copy, setup compares its own file with what it writes now, which holds the blocks of
    # the skills added for that agent, so none of its lines is asked about.
    home = box.profile / ".codex"
    copy = box.generated / "last-written" / shared_module(box, "rules").copy_name(home)
    copy_before = copy.read_bytes()
    assert "\n## When the `handoff` skill is available\n" in copy_before.decode("utf-8")
    copy.unlink()
    person.answers.update({MENU: ""})
    try:
        returned = setup_here(box)
    finally:
        copy.write_bytes(copy_before)
    out = capsys.readouterr().out
    assert returned == 0, out
    asked = [p for p in person.asked if not re.search(MENU, p) and not re.search(CHANGE_SKILLS, p)]
    assert asked == [], person.asked
    assert "didn't write" not in out and waiting_files(box) == [], out


def test_at_a_console_enter_leaves_the_lines_waiting_in_unanswered(
    box: Sandbox, person: Person, in_the_way: InTheWay, capsys: pytest.CaptureFixture[str]
) -> None:
    person.answers.update({MENU: "", WHERE: ""})
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 0, out
    moved = in_the_way.moved(box, f"pcs/{in_the_way.pc}/codex/unanswered")
    assert waiting_files(box) == [moved], out
    assert re.search(r"^WROTE\s+The rules in .*, set aside in dev-home: ", out, re.M), out
    assert re.search(r"^NEW\s+Setup set aside rules it didn't write, ", out, re.M), out


def test_at_a_console_a_drop_goes_to_the_bin_at_once(
    box: Sandbox, person: Person, in_the_way: InTheWay, capsys: pytest.CaptureFixture[str]
) -> None:
    person.answers.update({MENU: "", WHERE: "5"})
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 0, out
    dropped = in_the_way.bin / "AGENTS from .codex, as it was before setup.md"
    assert dropped.read_bytes() == in_the_way.text
    pattern = r"^REMOVED\s+The rules in .*AGENTS\.md, from before setup: in the Recycle Bin, as you"
    assert re.search(pattern, out, re.M), out
    assert waiting_files(box) == [] and not list((box.content / "rules").rglob("moved-*"))
    assert b"My own Codex rule" not in in_the_way.path.read_bytes()


@pytest.mark.parametrize(("second", "kept"), [("5", None), ("2", "codex/mine")])
def test_at_a_console_a_drop_the_bin_cant_take_is_asked_again_keep_or_delete(
    box: Sandbox,
    person: Person,
    in_the_way: InTheWay,
    capsys: pytest.CaptureFixture[str],
    second: str,
    kept: str | None,
) -> None:
    # A file in the bin's place: the bin can't take anything.
    write_text(in_the_way.bin, "")
    person.answers.update({MENU: "", WHERE: ["5", second]})
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 0, out
    asked = "The Recycle Bin couldn't take them. The test profile's bin couldn't take it: "
    assert asked in out and "  5  delete them for good\n" in out, out
    if kept is None:
        pattern = r"^REMOVED\s+The rules in .*: deleted for good, as you chose$"
        assert re.search(pattern, out, re.M), out
        assert not list((box.content / "rules").rglob("moved-*"))
    else:
        assert in_the_way.moved(box, kept).is_file(), out
    assert waiting_files(box) == []


def test_at_a_console_a_file_waiting_in_unanswered_moves_into_the_mine_picked(
    box: Sandbox, person: Person, in_the_way: InTheWay, capsys: pytest.CaptureFixture[str]
) -> None:
    run_python(box, "setup.py", "--quiet")
    waiting = in_the_way.moved(box, f"pcs/{in_the_way.pc}/codex/unanswered")
    assert waiting_files(box) == [waiting]
    person.answers.update({MENU: "", WHERE: "4"})
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 0, out
    relative = waiting.relative_to(box.content).as_posix()
    shown = f"Rules setup set aside from {in_the_way.path}, in dev-home's {relative}:\n\n    # Mine"
    assert shown in out, out
    moved = in_the_way.moved(box, f"pcs/{in_the_way.pc}/codex/mine")
    subject = f"rules: move {relative} into pcs/{in_the_way.pc}/codex/mine"
    assert last_commit(box) == [
        on_this_pc(box, subject),
        *sorted([relative, moved.relative_to(box.content).as_posix()]),
    ]
    # The file moves as it was, its note and all, and setup removes the folder it left empty.
    assert moved.read_text(encoding="utf-8").startswith("<!-- note\nby: setup\n")
    assert waiting_files(box) == [] and not waiting.parent.exists()


def test_at_a_console_a_file_changed_after_the_question_waits_instead(
    box: Sandbox, person: Person, in_the_way: InTheWay, capsys: pytest.CaptureFixture[str]
) -> None:
    # The answer was for the file as it was shown, so the work doesn't act on it once the file
    # changes, such as in another session: its lines are set aside to wait for a new answer.
    def answer_and_edit(prompt: str) -> str:
        in_the_way.path.write_bytes(in_the_way.text + b"- Another rule.\n")
        return "1"

    person.answers.update({MENU: "", WHERE: answer_and_edit})
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 0, out
    waiting = in_the_way.moved(box, f"pcs/{in_the_way.pc}/codex/unanswered")
    assert waiting_files(box) == [waiting], out
    assert waiting.read_text(encoding="utf-8").endswith("- My own Codex rule.\n- Another rule.\n")
    assert not in_the_way.moved(box, "_all-agents/mine").exists()


def test_at_a_console_what_if_asks_nothing_about_lines_setup_didnt_write(
    box: Sandbox, person: Person, in_the_way: InTheWay, capsys: pytest.CaptureFixture[str]
) -> None:
    person.answers.update({MENU: "", WHERE: "1"})
    setup_here(box, "--what-if")
    out = capsys.readouterr().out
    assert not any(re.search(WHERE, asked) for asked in person.asked), person.asked
    assert "What if: The rules in " in out, out
    assert in_the_way.path.read_bytes() == in_the_way.text
    assert waiting_files(box) == []


def test_a_line_added_while_the_lines_are_committed_is_never_overwritten(
    box: Sandbox, in_the_way: InTheWay, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Such as by an agent in another session, while the commit pushes: the file then holds
    # something setup hasn't saved, so it stays, and the next run sets only the new line aside.
    code = shared_module(box, "setup")
    commit = code.Setup.commit_rules
    added = in_the_way.text + b"- Added meanwhile.\n"

    def commit_and_meanwhile(run: Any, *args: Any) -> bool:
        in_the_way.path.write_bytes(added)
        result: bool = commit(run, *args)
        return result

    monkeypatch.setattr(code.Setup, "commit_rules", commit_and_meanwhile)
    returned = setup_here(box, "--quiet")
    assert returned == 0
    assert in_the_way.path.read_bytes() == added
    monkeypatch.setattr(code.Setup, "commit_rules", commit)
    assert setup_here(box, "--quiet") == 0
    written = in_the_way.path.read_text(encoding="utf-8")
    first = in_the_way.moved(box, f"pcs/{in_the_way.pc}/codex/unanswered")
    second = first.with_name(first.name.replace(".md", "-2.md"))
    assert sorted(waiting_files(box)) == sorted([first, second])
    assert second.read_text(encoding="utf-8").endswith("-->\n\n# Mine\n\n- Added meanwhile.\n")
    # Each rule is saved, and joined, once.
    assert written.count("- My own Codex rule.") == 1, written
    assert written.count("- Added meanwhile.") == 1, written


def test_at_a_console_lines_in_a_folder_answered_no_are_asked_about_before_its_removal(
    box: Sandbox, person: Person, settings: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    folder = box.profile / ".claude-edited"
    path = folder / "rules" / "dev-home-rules.md"
    copy = box.generated / "last-written" / shared_module(box, "rules").copy_name(folder)
    write_text(path, "# Private repo: dev-home (rules loaded)\n\n- A line added by hand.\n")
    write_text(copy, "# Private repo: dev-home (rules loaded)\n")
    saved = json.loads(settings.read_text(encoding="utf-8"))
    saved["claudeCode"]["folders"]["~/.claude-edited"] = {"setUp": False}
    settings.write_text(json.dumps(saved, indent=2) + "\n", encoding="utf-8")
    person.answers.update({MENU: "", WHERE: "2"})
    try:
        with moved_rules_removed(box):
            returned = setup_here(box)
            out = capsys.readouterr().out
            moved = list((box.content / "rules" / "claude-code" / "mine").glob("moved-*.md"))
            left = path.exists(), copy.exists()
    finally:
        shutil.rmtree(folder)
        copy.unlink(missing_ok=True)
    assert returned == 0, out
    shown = (
        f"Claude Code's rules file, {path}, has lines setup didn't write. Setup removes that file, "
        f"since you said no to setting up {folder}, so they move into your rules, in dev-home"
    )
    assert shown in out, out
    assert len(moved) == 1 and left == (False, False), out


@contextlib.contextmanager
def commits_failing(box: Sandbox) -> Iterator[None]:
    """dev-home's commits failing, through a hook that refuses every one."""
    hook = box.content / ".git" / "hooks" / "pre-commit"
    write_text(hook, "#!/bin/sh\nexit 1\n")
    try:
        yield
    finally:
        hook.unlink()


def in_dev_home(box: Sandbox, path: Path) -> str:
    """A path in the sandbox's dev-home, as git and setup name it."""
    return path.relative_to(box.content).as_posix()


def test_a_failed_commit_takes_back_what_it_wrote_so_a_retry_saves_the_lines_once(
    box: Sandbox, person: Person, in_the_way: InTheWay, capsys: pytest.CaptureFixture[str]
) -> None:
    # Left behind, the file in mine/ would join beside a later copy, and might never be
    # committed.
    person.answers.update({MENU: "", WHERE: "1"})
    with commits_failing(box):
        failed = setup_here(box)
    status = git("-C", str(box.content), "status", "--porcelain")
    assert failed == 1 and not in_the_way.moved(box, "_all-agents/mine").exists()
    assert in_the_way.path.read_bytes() == in_the_way.text and status == []
    capsys.readouterr()
    retried = setup_here(box, "--quiet")
    out = capsys.readouterr().out
    assert retried == 0, out
    assert len(waiting_files(box)) == 1, out
    assert in_the_way.path.read_bytes().count(b"- My own Codex rule.") == 1


def test_lines_committed_before_a_problem_syncing_them_count_as_saved(
    box: Sandbox,
    in_the_way: InTheWay,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Such as a merge the sync can't make: the lines are in a commit on this PC all the same.
    def refuse(run: Any, fetch_first: bool, check_pushed: bool) -> None:
        run.status("PROBLEM", "A made-up problem after the commit.")

    monkeypatch.setattr(shared_module(box, "sync").Sync, "sync_remote", refuse)
    returned = setup_here(box, "--quiet")
    out = capsys.readouterr().out
    assert returned == 1 and "A made-up problem after the commit." in out, out
    assert "not committed" not in out, out
    written = in_the_way.path.read_bytes()
    assert written != in_the_way.text and written.count(b"- My own Codex rule.") == 1, out


def set_aside_by_hand(path: Path, source: Path, text: str) -> None:
    """A file in unanswered/ as setup sets one aside, from source, holding text."""
    write_text(path, f"<!-- note\nby: setup\nfrom: {source}\n-->\n\n{text}")


def test_at_a_console_a_save_an_earlier_run_didnt_finish_is_finished_without_a_question(
    box: Sandbox, person: Person, in_the_way: InTheWay, capsys: pytest.CaptureFixture[str]
) -> None:
    # As a run stopped by Ctrl+C after writing it would leave it, not committed yet.
    waiting = in_the_way.moved(box, f"pcs/{in_the_way.pc}/codex/unanswered")
    set_aside_by_hand(waiting, in_the_way.path, in_the_way.text.decode())
    person.answers.update({MENU: "", WHERE: "1"})
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 0, out
    assert not any(re.search(WHERE, asked) for asked in person.asked), person.asked
    assert in_dev_home(box, waiting) in last_commit(box), out
    assert in_the_way.path.read_bytes().count(b"- My own Codex rule.") == 1


def test_at_a_console_a_rules_file_two_folders_lead_to_is_asked_about_once(
    box: Sandbox, person: Person, capsys: pytest.CaptureFixture[str]
) -> None:
    claude = box.profile / ".claude"
    alias = box.profile / ".claude-alias"
    rules_file = claude / "rules" / "dev-home-rules.md"
    settings = box.toolkit / "local-settings.json"
    with profile_kept(box), moved_rules_removed(box):
        make_junction(alias, claude)
        try:
            saved = json.loads(settings.read_text(encoding="utf-8"))
            saved["claudeCode"]["folders"]["~/.claude-alias"] = {"setUp": True}
            settings.write_text(json.dumps(saved, indent=2) + "\n", encoding="utf-8")
            with rules_file.open("a", encoding="utf-8", newline="\n") as file:
                file.write("- Added by hand.\n")
            person.answers.update({MENU: "", WHERE: ""})
            returned = setup_here(box)
            out = capsys.readouterr().out
            asked = [prompt for prompt in person.asked if re.search(WHERE, prompt)]
            waiting = waiting_files(box)
            written = rules_file.read_text(encoding="utf-8")
        finally:
            remove_link(alias)
    assert returned == 0, out
    assert len(asked) == 1 and len(waiting) == 1, out
    assert written.count("- Added by hand.") == 1, written


@dataclass(frozen=True)
class Twins:
    """Two files waiting in the sandbox's unanswered/ for Codex with the same rule, set aside
    from two Codex homes: the sandbox's own, and one that's gone."""

    first: Path
    second: Path
    codex_rules: Path


@pytest.fixture
def twins(box: Sandbox) -> Iterator[Twins]:
    pc = shared_module(box, "rules").pc_folder(shared_module(box, "computer").computer_name())
    folder = box.content / "rules" / "pcs" / pc / "codex" / "unanswered"
    codex_rules = box.profile / ".codex" / "AGENTS.md"
    found = Twins(folder / "moved-a.md", folder / "moved-b.md", codex_rules)
    with moved_rules_removed(box):
        set_aside_by_hand(found.first, codex_rules, "- A twin rule.\n")
        set_aside_by_hand(
            found.second, Path("C:/Users/you/.codex-gone/AGENTS.md"), "- A twin rule.\n"
        )
        # Committed, as setup commits each file it sets aside.
        names = [in_dev_home(box, found.first), in_dev_home(box, found.second)]
        git("-C", str(box.content), "add", "--", *names)
        git("-C", str(box.content), "commit", "--quiet", "-m", "rules: two twins", "--", *names)
        yield found


def test_at_a_console_a_waiting_twin_of_one_moved_into_a_mine_is_removed(
    box: Sandbox, person: Person, twins: Twins, capsys: pytest.CaptureFixture[str]
) -> None:
    # Left waiting, it would load beside the copy in mine/.
    person.answers.update({MENU: "", WHERE: ["2", ""]})
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 0, out
    moved = box.content / "rules" / "codex" / "mine" / "moved-a.md"
    assert moved.is_file() and waiting_files(box) == [], out
    pattern = (
        rf"^REMOVED\s+{re.escape(in_dev_home(box, twins.second))}: "
        rf"{re.escape(in_dev_home(box, moved))} already holds it, so setup removed it$"
    )
    assert re.search(pattern, out, re.M), out
    assert twins.codex_rules.read_text(encoding="utf-8").count("- A twin rule.") == 1


def test_at_a_console_an_answer_whose_commit_fails_is_taken_back(
    box: Sandbox, person: Person, twins: Twins, capsys: pytest.CaptureFixture[str]
) -> None:
    before = twins.first.read_bytes()
    person.answers.update({MENU: "", WHERE: ["2", "2"]})
    with commits_failing(box):
        returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 1, out
    assert twins.first.read_bytes() == before and twins.second.is_file(), out
    assert not list((box.content / "rules" / "codex" / "mine").glob("moved-*")), out
    shown = in_dev_home(box, twins.first)
    pattern = (
        rf"^PROBLEM\s+{re.escape(shown)}: setup couldn't commit what you chose for it, so it put "
        r"the file back, where it waits for your answer again\.$"
    )
    assert re.search(pattern, out, re.M), out


def test_at_a_console_a_waiting_file_that_cant_be_removed_takes_its_copy_back(
    box: Sandbox,
    person: Person,
    twins: Twins,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Both would load, and the copy would never be committed.
    code = shared_module(box, "setup")
    remove = code.remove_generated_file

    def refuse(path: Path) -> None:
        if path == twins.first:
            raise PermissionError("in use")
        remove(path)

    monkeypatch.setattr(code, "remove_generated_file", refuse)
    person.answers.update({MENU: "", WHERE: ["2", ""]})
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 1 and "Could not remove " in out, out
    assert twins.first.is_file() and twins.second.is_file(), out
    assert not list((box.content / "rules" / "codex" / "mine").glob("moved-*")), out


# The settings dev-home-toolkit recommends for Claude Code (decision 0032): one list for each
# folder set up, each setting's question when asked for each, and the menu's question about a yes
# whose value changed since.
RECOMMENDED = r"^Make these changes in its settings\.json\? "
ATTRIBUTION = r"^Leave Claude Code's name out of your commits and pull requests\? "
SURVEY = r"^Turn off Claude Code's session quality survey\? "
REMOTE = r"^Connect Remote Control when each Claude Code session starts\? "
IDLE = r"^Stop Claude Code from compacting a long conversation while you're away\? "
WINDOW = r"^Stop Claude Code from compacting a long conversation before 1M tokens\? "
SET_AGAIN = rf"{ATTRIBUTION}'y' to set it again, 'n', or Enter to keep it as it is \[y/n/Enter\]: $"
# Claude Code's attribution all off, as a yes writes it, and as a SET line names that.
OFF = {"commit": "", "pr": "", "sessionUrl": False}
SET_OFF = re.escape('set attribution to {"commit": "", "pr": "", "sessionUrl": false}')


@pytest.fixture
def waiting(box: Sandbox, settings: Path) -> Iterator[Path]:
    """~/.claude's settings.json without the recommended settings, so they wait for an answer.
    It's put back afterwards, and its backups and local-settings.json's removed."""
    path = box.profile / ".claude" / "settings.json"
    before = path.read_bytes()
    data = json.loads(before)
    for key in recommended_values():
        data.pop(key)
    write_text(path, json.dumps(data, indent=2) + "\n")
    yield path
    path.write_bytes(before)
    for file in (path, settings):
        for backup in file.parent.glob(file.name + ".bak-*"):
            backup.unlink()


def with_keys(path: Path, **keys: Any) -> None:
    """Sets keys at the top of a settings file, as JSON."""
    data = json.loads(path.read_text(encoding="utf-8"))
    data.update(keys)
    write_text(path, json.dumps(data, indent=2) + "\n")


def recommended_answers(settings: Path) -> Any:
    saved = json.loads(settings.read_text(encoding="utf-8"))
    return saved["claudeCode"]["folders"]["~/.claude"].get("recommendedSettings")


def test_a_run_by_hand_offers_the_recommended_settings_and_enter_takes_the_recommended_ones(
    box: Sandbox,
    settings: Path,
    waiting: Path,
    person: Person,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Each setting shows its value now and what that means, in columns. Enter takes the
    # recommended ones and keeps a value someone chose, and the work writes them with the lines
    # the folder needs, in one write, then saves the answers.
    with_keys(
        waiting,
        permissions={"additionalDirectories": [str(box.content)]},
        attribution={"commit": "", "pr": ""},
        remoteControlAtStartup=False,
    )
    person.answers[RECOMMENDED] = ""
    backups = set(waiting.parent.glob("settings.json.bak-*"))
    returned = setup_here(box)
    out = capsys.readouterr().out
    written = json.loads(waiting.read_text(encoding="utf-8"))
    assert returned == 0, out
    hint = r"'a' for all, 'r' for the recommended ones, .*\[a/R/n/e/s/<days>\]: $"
    assert any(re.search(RECOMMENDED + hint, asked) for asked in person.asked), person.asked
    intro = f"Settings dev-home-toolkit recommends for Claude Code in {box.profile / '.claude'}:"
    assert f"\n{intro}\n\n  Leave Claude Code's name" in out, out
    assert '      Now:          {"commit": "", "pr": ""}, an older form\n' in out, out
    # The recommended value says what it means for the person, as the value now does.
    off = (
        '      Recommended:  {"commit": "", "pr": "", "sessionUrl": false}\n'
        "                    Attribution is off: Claude Code adds no"
    )
    assert off in out, out
    now = "      Now:          false\n                    Remote Control is off at startup:"
    assert now in out, out
    # Lines break only at spaces, so a command stays whole.
    assert " /remote-control.\n" in out and "/remote-\n" not in out, out
    remote = (
        r"^  Connect Remote Control when each Claude Code session starts\s+Enter keeps its value$"
    )
    assert re.search(remote, out, re.M), out
    pattern = (
        rf"^SET\s+Claude Code settings in \.claude: {SET_OFF}, "
        r"feedbackSurveyRate to 0, idleCompaction to false, and autoCompactWindow to 1000000, and "
        r"added dev-home-toolkit to permissions\.additionalDirectories in .*settings\.json\. "
        r"Backup of the old file: "
    )
    assert re.search(pattern, out, re.M), out
    assert len(set(waiting.parent.glob("settings.json.bak-*")) - backups) == 1, out
    assert written["attribution"] == OFF and written["feedbackSurveyRate"] == 0, written
    assert written["remoteControlAtStartup"] is False and written["idleCompaction"] is False
    assert written["autoCompactWindow"] == 1_000_000, written
    assert len(written["permissions"]["additionalDirectories"]) == 2, written
    assert recommended_answers(settings) == {
        "attribution-off": True,
        "feedback-survey-off": True,
        "remote-control-at-startup": False,
        "idle-compaction-off": True,
        "auto-compact-window-1m": True,
    }
    # The menu, after the questions, counts the yeses the work then writes as recommended, as the
    # Skills row counts a skill by what setup will do.
    row = r"^\s+9\s+Recommended Claude Code settings\s+~/\.claude: 4 of 5 as recommended, 1 no$"
    assert re.search(row, out, re.M), out


def test_each_recommended_setting_can_be_answered_skipped_or_given_a_reminder(
    box: Sandbox,
    settings: Path,
    waiting: Path,
    person: Person,
    capsys: pytest.CaptureFixture[str],
) -> None:
    person.answers.update({RECOMMENDED: "e", ATTRIBUTION: "y", SURVEY: "7", REMOTE: "s", IDLE: "n"})
    person.answers[WINDOW] = "y"
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 0, out
    assert f"Setup asks again from {in_days(7)}." in out, out
    reminder = {"$state": "remind", "on": in_days(7)}
    expected = {
        "attribution-off": True,
        "feedback-survey-off": reminder,
        "idle-compaction-off": False,
        "auto-compact-window-1m": True,
    }
    assert recommended_answers(settings) == expected
    written = json.loads(waiting.read_text(encoding="utf-8"))
    assert written["attribution"] == OFF, written
    assert "feedbackSurveyRate" not in written and "remoteControlAtStartup" not in written, written
    assert "idleCompaction" not in written, written
    assert written["autoCompactWindow"] == 1_000_000, written
    # Skip saved nothing, so the next run asks about that one alone: its folder and what it is
    # first, then its own question.
    person.asked.clear()
    person.answers = {REMOTE: "n"}
    setup_here(box)
    out = capsys.readouterr().out
    assert [asked for asked in person.asked if re.search(REMOTE, asked)] == [
        "Connect Remote Control when each Claude Code session starts? 'y', 'n', 's' to skip for "
        "now, or a number of days until setup asks again [Y/n/s/<days>]: "
    ], person.asked
    intro = f"Settings dev-home-toolkit recommends for Claude Code in {box.profile / '.claude'}:"
    shown = f"{intro}\n\n  Connect Remote Control when each Claude Code session starts\n"
    assert shown + "      Setting:      remoteControlAtStartup, in settings.json\n" in out, out
    assert recommended_answers(settings)["remote-control-at-startup"] is False


def test_no_answer_to_the_recommended_settings_gives_the_new_line_a_sync_gives(
    box: Sandbox,
    settings: Path,
    waiting: Path,
    person: Person,
    capsys: pytest.CaptureFixture[str],
) -> None:
    before = settings.read_bytes(), waiting.read_bytes()
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 0, out
    assert any(re.search(RECOMMENDED, asked) for asked in person.asked), person.asked
    pattern = (
        r"^NEW\s+Setup has no answer yet about 5 settings dev-home-toolkit recommends for Claude "
        r"Code in ~/\.claude: 'attribution-off' \(.*\)\. It leaves them as they are\. "
    )
    assert re.search(pattern, out, re.M), out
    assert (settings.read_bytes(), waiting.read_bytes()) == before


def test_the_work_leaves_out_a_yes_whose_value_changed_after_the_answer(
    box: Sandbox,
    settings: Path,
    waiting: Path,
    person: Person,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Such as one switched in Claude Code's /config while setup asked: the work writes only what
    # the person saw, saves no answer for the rest, and says so, so it's asked again.
    def yes_while_it_changes(prompt: str) -> str:
        with_keys(waiting, attribution={"commit": "Changed meanwhile"})
        return ""

    person.answers[RECOMMENDED] = yes_while_it_changes
    returned = setup_here(box)
    out = capsys.readouterr().out
    written = json.loads(waiting.read_text(encoding="utf-8"))
    assert returned == 0, out
    pattern = (
        r"^NEW\s+Claude Code settings in \.claude: left attribution as it is in .*settings\.json, "
        r"since it changed after you answered\. Setup asks again\.$"
    )
    assert re.search(pattern, out, re.M), out
    assert written["attribution"] == {"commit": "Changed meanwhile"}, written
    assert written["feedbackSurveyRate"] == 0 and written["remoteControlAtStartup"] is True
    assert written["idleCompaction"] is False, written
    assert written["autoCompactWindow"] == 1_000_000, written
    assert recommended_answers(settings) == {
        "feedback-survey-off": True,
        "remote-control-at-startup": True,
        "idle-compaction-off": True,
        "auto-compact-window-1m": True,
    }


def test_the_work_leaves_out_each_yes_in_a_settings_file_it_wont_rewrite_any_more(
    box: Sandbox,
    settings: Path,
    waiting: Path,
    person: Person,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Such as a comment added by hand while setup asked: setup won't rewrite that file, so it
    # writes nothing there, saves no answer, and says why.
    def yes_while_a_comment_goes_in(prompt: str) -> str:
        text = waiting.read_text(encoding="utf-8")
        write_text(waiting, text.replace("{", "{\n  // mine", 1))
        return ""

    person.answers[RECOMMENDED] = yes_while_a_comment_goes_in
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 0, out
    pattern = (
        r"^NEW\s+Claude Code settings in \.claude: left attribution, feedbackSurveyRate, "
        r"remoteControlAtStartup, idleCompaction, and autoCompactWindow as they are in "
        r".*settings\.json, since setup won't change the file now: it is not plain JSON .*\. "
        r"Setup asks again\.$"
    )
    assert re.search(pattern, out, re.M), out
    assert "// mine" in waiting.read_text(encoding="utf-8")
    assert recommended_answers(settings) is None


def test_the_menu_keeps_a_yes_whose_value_changed_at_enter_and_sets_it_again_at_y(
    box: Sandbox,
    settings: Path,
    waiting: Path,
    person: Person,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Setup never changes it back by itself: the menu shows the value, Enter keeps it as it is,
    # and only a y writes it again. The four the folder has already aren't asked about.
    with_keys(
        waiting,
        attribution={"commit": "Mine"},
        feedbackSurveyRate=0,
        remoteControlAtStartup=True,
        idleCompaction=False,
        autoCompactWindow=1_000_000,
    )
    saved = json.loads(settings.read_text(encoding="utf-8"))
    saved["claudeCode"]["folders"]["~/.claude"]["recommendedSettings"] = {"attribution-off": True}
    write_text(settings, json.dumps(saved, indent=2) + "\n")
    person.answers.update({MENU: ["9", "", "9", ""], SET_AGAIN: ["", "y"]})
    kept = setup_here(box)
    out = capsys.readouterr().out
    attribution = json.loads(waiting.read_text(encoding="utf-8"))["attribution"]
    assert kept == 0 and attribution == {"commit": "Mine"}, out
    # The four the folder has already count as recommended, whether or not they have an answer.
    # Past the console's width, the counts break after a comma, with the rest set in.
    row = r"^\s+9\s+Recommended Claude Code settings\s+~/\.claude: 4 of 5 as recommended,$"
    lines = out.splitlines()
    nine = next(index for index, line in enumerate(lines) if re.search(row, line))
    column = lines[nine].index("~/.claude:")
    assert lines[nine + 1] == " " * (column + 2) + "1 changed since your yes", out
    assert len(f"{lines[nine]} 1 changed since your yes") > 100 >= len(lines[nine]), out
    assert "      Your answer:  yes, but the value changed since\n" in out, out
    assert "      Now:          true, as recommended\n" in out, out
    asked = [p for p in person.asked if not re.search(MENU, p) and not re.search(CHANGE_SKILLS, p)]
    assert len(asked) == 1 and re.search(SET_AGAIN, asked[0]), person.asked
    again = setup_here(box)
    out = capsys.readouterr().out
    assert again == 0 and json.loads(waiting.read_text(encoding="utf-8"))["attribution"] == OFF
    pattern = rf"^SET\s+Claude Code settings in \.claude: {SET_OFF}"
    assert re.search(pattern, out, re.M), out
    assert recommended_answers(settings) == {"attribution-off": True}


def test_a_yes_that_replaced_a_no_and_is_left_out_takes_the_no_back_so_it_asks_again(
    box: Sandbox,
    settings: Path,
    waiting: Path,
    person: Person,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # The person's last answer was a yes, which couldn't be written, so the no it replaced goes
    # too, and the offer comes back, as the NEW line says.
    with_keys(
        waiting,
        feedbackSurveyRate=0,
        remoteControlAtStartup=True,
        idleCompaction=False,
        autoCompactWindow=1_000_000,
    )
    saved = json.loads(settings.read_text(encoding="utf-8"))
    saved["claudeCode"]["folders"]["~/.claude"]["recommendedSettings"] = {"attribution-off": False}
    write_text(settings, json.dumps(saved, indent=2) + "\n")

    def yes_while_it_changes(prompt: str) -> str:
        with_keys(waiting, attribution={"commit": "Changed meanwhile"})
        return "y"

    person.answers.update({MENU: ["9", ""], rf"{ATTRIBUTION}\[y/N\]: $": yes_while_it_changes})
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 0, out
    assert re.search(r"^NEW\s+Claude Code settings in \.claude: left attribution", out, re.M), out
    assert recommended_answers(settings) is None, out
    assert any(re.search(ATTRIBUTION, asked) for asked in person.asked), person.asked


def test_a_yes_isnt_written_when_this_pcs_settings_cant_be_read_again(
    box: Sandbox,
    settings: Path,
    waiting: Path,
    person: Person,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # Such as a hand edit that breaks the file while setup asks: its answer couldn't be saved,
    # so setup writes neither, says why, and leaves the file as it is.
    before = waiting.read_bytes()

    def yes_while_the_settings_break(prompt: str) -> str:
        write_text(settings, "{ not json\n")
        return ""

    person.answers[RECOMMENDED] = yes_while_the_settings_break
    returned = setup_here(box)
    out = capsys.readouterr().out
    assert returned == 1, out
    assert re.search(r"^PROBLEM\s+This PC's settings weren't saved: .* can't be read", out, re.M)
    assert settings.read_text(encoding="utf-8") == "{ not json\n"
    assert waiting.read_bytes() == before
