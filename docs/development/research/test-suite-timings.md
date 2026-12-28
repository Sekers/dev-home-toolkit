# Test suite timings

What the tests spend their time on, measured to see whether the whole suite's run time buys
anything, and what would shorten it. Measured twice on the same Windows PC: each file on one
worker on 2026-11-11, and the whole suite with its groups ignored, with setup's own costs, on
2026-12-19.

## 2026-11-11: each file on one worker

### How

On 2026-11-11, on a Windows PC with 8 cores and Python 3.14.8, with the tests of `e9bdb92`, each
test file was timed on a single worker with pytest's `--durations=0`, so each test was timed
without others competing. At pytest's default of one worker per core, the whole suite took 205 to
252 seconds in three runs that day.

### Results

| File | Time on one worker | Tests | Average per test |
| --- | --- | --- | --- |
| `test_setup.py` | 198 s | 336 | 0.45 s |
| `test_sync.py` | 184 s | 98 | 1.7 s |
| `test_setup_questions.py` | 147 s | 173 | 0.7 s |
| `test_facts.py` | 74 s | 132 | 0.5 s |
| The other nine files | 104 s together | 315 | |

- The tests took 708 s in all. 421 take under 0.05 s each, 4.5 s together; the 170 that take
  over 1 s take 384 s, 54% of the time.
- The slow tests run setup or a sync as a separate process against real git repos: fetch, push,
  merge, and locks. [Testing](../testing.md) asks for that, since git and the file system stay
  real, and it's what finds a sync's bugs.
- Building a module's sandbox takes 5 to 15 s: 14.6 s for `test_sync.py`'s, 5.4 s for
  `test_setup.py`'s.
- Each file marked `xdist_group`, seven of the thirteen, runs on one worker against one shared
  sandbox. So a run with one worker per core takes about as long as its slowest group, 198 s for
  `test_setup.py` alone, where 708 s spread evenly over 8 workers would take about 88 s. Most
  workers sit idle once their groups finish.
- Only `test_docs.py` reads `README.md` and the pages under `docs/`, and ruff and mypy read no
  Markdown, so a commit that changes only those runs `test_docs.py` alone.
- `written_files` in `test_docs.py` walks all of `.venv`, 3,596 files in 0.35 s, to find 175
  (walked no more since `05f0974`, below).

## 2026-12-19: the groups ignored, and setup's own costs

### How

On 2026-12-19, on the same PC, an Intel Core Ultra 5 238V with 8 cores, with Python 3.14.8 and
Windows Defender's real-time protection on:

- The whole suite, at `48ec4ae` with 4 workers and its groups, as usual, then with the tests of
  `f3df9e5` on 8 workers with the groups ignored (`-n auto --dist load`), so any worker could
  take any test and each built its own copy of a module's sandbox.
- A setup run and a sync, each timed in a throwaway sandbox built as the tests build theirs,
  with git's own trace counting the git processes; setup's second run profiled with cProfile.
- Starting Python, git, and `cmd.exe` 10 or 20 times each, and reading 80 new files, then the
  same files again, then again after rewriting them.
- `written_files` timed, and the paths it visited counted, with three kept sandboxes present.

### Results

- With 4 workers and the groups, the suite took 250 s. With 8 workers and no groups, it took
  245 s, and five tests in `test_sync.py` failed, each because it relies on what the tests before
  it left in the shared sandbox. Each sandbox took 14 to 17 s to build under that load, against
  7 to 9 s alone (a 3.4 s copy and a first setup run of 3.6 to 5.8 s). So on this PC the cores,
  not the groups, set the run's length: work slows when more of it runs at once.
- Two later runs, with the PC on battery at the end of the second, took 386 s and 377 s.
- A setup run with nothing to change took 1.14 s, then 0.88 s and 0.73 s on the next runs, and
  rewrote no file. The profile of another such run, 1.20 s in all: 0.89 s in Python, of which
  0.32 s opening 80 files, 0.34 s importing 87 modules (0.11 s of it `configure.py`), and 0.13 s
  for two git calls. A sync with nothing to do took 2.12 s and started 9 git processes.
- Starting Python took about 88 ms, or about 150 ms through the virtual environment's
  `python.exe`, which starts the base one in turn; git took 55 to 75 ms after a first round of
  140 ms each; `cmd /c exit` took 30 ms.
- Reading 80 new files took 177 to 229 ms, reading them again 9 ms, and reading them after a
  rewrite 178 to 193 ms: about 2 to 3 ms for the first open of a new or changed file, and 0.1 ms
  after. That's the pattern of an antivirus scan on first open; Defender couldn't be turned off
  to confirm it.
- `test_setup.py` starts setup as a process from at least 168 places, and `test_sync.py` starts a
  sync, which runs setup too, from at least 80, so setup's fixed cost is a large share of the
  suite's time (counted from the code; not timed).
- `written_files` followed each sandbox's two junctions, to the Python install, into every file
  there: of 7,906 `.py` files it visited with three sandboxes present, 6,933 were in sandboxes,
  and it took 3.2 to 3.7 s. In the run with the groups ignored, one test that calls it twice took
  83 s. Since `05f0974` it skips what programs make, and every link and junction, without walking
  into them: the same 195 files in 0.004 s.
- `test_docs.py` and `test_skill_scripts.py`, the tests for a change only to skills' prose, took
  19 s together on one worker, with `test_which_checks.py`. Of the 33 commits from 2026-12-01 to
  2026-12-19, `run-checks` (then a script, `which_checks.py`), replayed on each, picks the docs
  tests for 17, those two files for 8, and the four checks for 8.

## Limits

- One PC, and one timed run of each kind. Whether the PC ran on battery is known only for the
  end of the last full run.
- Defender's share is inferred from the pattern above, and the counts of setup runs come from
  reading the code, not from a run.
- The 2026-11-11 estimate for splitting the groups wasn't measured; the 2026-12-19 run with the
  groups ignored is its worst case, since it built a sandbox per worker for each module.

## What would shorten it

- Running only the tests a change can affect: `tasks.py run-checks` picks them
  ([Testing](../testing.md)), seconds in place of minutes for 25 of the 33 commits above.
- A faster PC, or a Dev Drive, where Defender, in its performance mode, scans a file after it
  opens instead of while it opens: another PC ran the whole suite in 91 s on 2026-12-06. Creating
  a Dev Drive needs an administrator
  ([Microsoft's docs](https://learn.microsoft.com/windows/dev-drive/)), which the account on this
  PC isn't.
- Less fixed cost per setup run, which every skill command an end user runs pays too: fewer files
  opened, and fewer modules imported. Not measured: setup calls `configure.py` in its normal flow,
  so importing it later may save little.
- Splitting the three largest groups saves no time on this PC, but would on one with spare cores
  (assumed), and would end the order dependence the five failures showed.
- Set aside: pytest-testmon, which picks tests from what code they ran, tracks no non-Python file
  ([its docs](https://testmon.org/local/)), and these tests run the scripts as processes from
  copies in sandboxes; running setup in the test process instead of starting it, as
  `test_setup_questions.py` does for setup's questions, which would leave setup's start as agents
  run it untested in most tests; and starting scripts with the base Python, about 60 ms each,
  which needs the virtual environment's for coverage.

## When to redo it

After the groups change, on another PC, or once a full run here takes a minute or more longer
than 250 s on mains power.
