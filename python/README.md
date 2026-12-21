# Advent of Code: Python

Python 3.14 and `uv`, with only the standard library at runtime.

```sh
uv sync
uv run advent-of-code                   # select year, day and part
uv run advent-of-code 2026 1 1          # run a specific part
uv run advent-of-code --year=2026 --day=all
uv run advent-of-code --year=all        # run every discovered day
uv run python -m advent_of_code.year2026.day01.day01
uv run test                            # run all test suites
uv run test 2026                       # run one year
uv run test 2026 10                    # run one day
```

The runner discovers `src/advent_of_code/yearYYYY/dayNN.py`. Omitted selections are prompted for,
except below `all`, which selects everything. A day exports `part1(input)` and `part2(input)`, each
returning one answer; the runner calls and times only the parts selected, and prints each part's time and
the day's total. Answers are checked against `dayNN.expected.json`: the first column shows `[★ ·]`, a star for
each answer that matches the recorded one, and an answer that differs is marked ❌. In an interactive terminal, use arrow keys or `j`/`k`, then Enter; press `q` or Escape
to leave. Piped input can provide the displayed selections as text. The 2026 theme shows sugar plums for solved
answers and gumdrops for unsolved parts. Set `NO_COLOR` to disable terminal colors.

Raise `NotImplementedError("not implemented")` from an unfinished part. Day 25 needs no `part2`.

Save private inputs as `../inputs/<year>/dayNN.txt`. To use another directory, set `AOC_INPUTS_DIR` to its
path. Record answers beside the input as `dayNN.expected.json`, for example `{"part1": 1, "part2": 2}`.
Neither inputs nor personal answers should be committed.

Run `uv run test` for terminal results grouped by year and day, or select a year and optionally a day. Standard `unittest` options,
including `-k`, `-f` and `-q`, are supported. Tests live in `tests/`, with puzzle tests grouped by year (for example, `tests/year2026/test_day01.py`)
and runner and helper tests at the top level. Add an `__init__.py` file in each year's test directory so
`unittest` discovers its tests. Add puzzle-page examples before the full-input checks; `pending` from
`advent_of_code.testing` skips unfinished parts, and `full_input_tests(year, day, part1, part2)` supplies a
`unittest.TestCase` that checks each part and skips missing inputs or expected answers.
See `tests/year2026/test_day01.py` for an example.
