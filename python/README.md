# Advent of Code: Python

Python 3.14 and `uv`, with only the standard library at runtime.

```sh
uv sync
uv run advent-of-code                   # select year, day and part
uv run advent-of-code 2026 1 1          # run a specific part
uv run advent-of-code --year=2026 --day=all
uv run advent-of-code --year=all        # run every discovered day
uv run python -m advent_of_code.year2026.day01.day01
uv run python -m unittest discover -s tests -v
```

The runner discovers `src/advent_of_code/yearYYYY/dayNN/dayNN.py`. Omitted selections are prompted for,
except below `all`, which selects everything. A day's `solve(input)` returns a two-item tuple of answers and
is called once per day. In an interactive terminal, use arrow keys or `j`/`k`, then Enter; press `q` or Escape
to leave. Piped input can provide the displayed selections as text. The 2026 theme shows sugar plums for solved
answers and gumdrops for unsolved parts. Set `NO_COLOR` to disable terminal colors.

Return `UNSOLVED` from `advent_of_code.answers` for an unfinished part, or raise
`NotImplementedError("not implemented")` for an unfinished day.

Save private inputs as `../inputs/<year>/dayNN.txt`. To use another directory, set `AOC_INPUTS_DIR` to its
path. Record answers beside the input as `dayNN.expected.json`, for example `{"part1": 1, "part2": 2}`.
Neither inputs nor personal answers should be committed.

Tests live in `tests/`, with puzzle tests grouped by year (for example, `tests/year2026/test_day01.py`)
and runner and helper tests at the top level. Add an `__init__.py` file in each year's test directory so
`unittest` discovers its tests. Add puzzle-page examples before the full-input checks; `pending` and `answer` from
`advent_of_code.testing` skip unfinished parts, and `full_input_tests(year, day, solve)` supplies a
`unittest.TestCase` that skips missing inputs or expected answers and shares one solve between parts.
See `tests/year2026/test_day01.py` for an example.
