import argparse
import importlib
import re
import sys
import time
from dataclasses import dataclass, replace
from pathlib import Path

from advent_of_code.answers import is_not_implemented
from advent_of_code.input import input_path, read_expected, read_input
from advent_of_code.menu import select_choice
from advent_of_code.theme import YearTheme, banner, color, theme_for


@dataclass(frozen=True)
class Day:
    """Identify a discovered puzzle module by year, day, and file path."""

    year: int
    day: int
    file: Path


ANSWER_WIDTH = 18
COLUMN_SEPARATOR = " │ "


@dataclass(frozen=True)
class PartResult:
    """Hold one part's outcome, its solver time in milliseconds, and whether it failed.

    `correct` is None when there is no recorded answer to compare against.
    """

    outcome: str
    elapsed: float | None = None
    failed: bool = False
    correct: bool | None = None


class UsageError(Exception):
    """Report an invalid command-line argument or menu selection."""


class MenuCancelled(Exception):
    """Signal that the user cancelled an interactive menu."""


class Wrapped(str):
    """Mark an unsolved part separately from a string answer."""


class FreeStar(str):
    """Mark day 25's free second star separately from an answer."""


def discover(root=None):
    """Find puzzle modules under the package directory.

    Args:
        root: Directory to search, or None to use the package directory.

    Returns:
        Discovered days sorted by year and day.
    """
    root = Path(root) if root is not None else Path(__file__).parent
    entries = [
        Day(int(year.name[4:]), int(file.stem[3:]), file)
        for year in root.iterdir()
        if year.is_dir() and re.fullmatch(r"year\d{4}", year.name)
        for file in year.iterdir()
        if file.is_file() and re.fullmatch(r"day\d{2}\.py", file.name)
    ]
    return sorted(entries, key=lambda entry: (entry.year, entry.day))


def parse_level(name, value):
    """Parse a year, day, or part selection.

    Args:
        name: Selection level: "year", "day", or "part".
        value: Numeric text, "all", or None for an omitted selection.

    Returns:
        An integer, "all", or None.

    Raises:
        UsageError: If the value is outside the level's allowed range.
    """
    if value is None:
        return None
    if value.lower() == "all":
        return "all"
    limits = {"year": (2015, 9999), "day": (1, 25), "part": (1, 2)}
    low, high = limits[name]
    if not re.fullmatch(r"[0-9]+", value) or not low <= int(value) <= high:
        raise UsageError(f"Invalid {name}: {value!r} (expected {low}–{high} or all)")
    return int(value)


def parse_selection(argv):
    """Parse positional and named year, day, and part arguments.

    Args:
        argv: Command-line arguments without the program name.

    Returns:
        A tuple of year, day, and part selections; omitted values are None.

    Raises:
        UsageError: If there are too many positional arguments or a selection is
            invalid.
        SystemExit: If argparse encounters invalid options or displays help.
    """
    parser = argparse.ArgumentParser(description="Run Advent of Code solutions")
    parser.add_argument("positionals", nargs="*", metavar="YEAR DAY PART")
    for name in ("year", "day", "part"):
        parser.add_argument(f"--{name}")
    args = parser.parse_intermixed_args(argv)
    if len(args.positionals) > 3:
        raise UsageError("Expected at most year, day and part")
    positional = args.positionals + [None] * (3 - len(args.positionals))
    return tuple(
        parse_level(name, getattr(args, name) or positional[index])
        for index, name in enumerate(("year", "day", "part"))
    )


def select(label, options):
    """Prompt for one of the available values.

    Args:
        label: Prompt describing the selection.
        options: Nonempty sequence of selectable values.

    Returns:
        The selected value.

    Raises:
        MenuCancelled: If the interactive menu is cancelled.
        UsageError: If text input is unavailable or does not match an option.
    """
    if sys.stdin.isatty() and sys.stdout.isatty():
        choice = select_choice(label, options)
        if choice is None:
            raise MenuCancelled
        return choice
    print(f"{label} ({', '.join(map(str, options))}): ", end="", flush=True)
    try:
        value = input().strip().lower()
    except EOFError as error:
        raise UsageError("Selection requires interactive input") from error
    for option in options:
        if value == str(option):
            return option
    raise UsageError(f"Invalid selection: {value!r}")


def choose(entries, selection):
    """Resolve selections and prompt for any missing levels.

    Args:
        entries: Discovered puzzle days.
        selection: Year, day, and part values, with None for omitted levels.

    Returns:
        A tuple containing the selected days and part numbers.

    Raises:
        UsageError: If no days match or a selection is invalid.
        MenuCancelled: If the user cancels a menu.
    """
    year, day, part = selection
    years = sorted({entry.year for entry in entries})
    if not years:
        raise UsageError("No yearYYYY/dayNN.py solutions found")
    if year is None:
        year = select("Year", ["all", *years])
    if year != "all" and year not in years:
        raise UsageError(
            f"No solutions for year {year}; available: {', '.join(map(str, years))}"
        )
    days = sorted(
        {entry.day for entry in entries if year == "all" or entry.year == year}
    )
    if day is None:
        day = "all" if year == "all" else select("Day", ["all", *days])
    if part is None:
        part = "all" if day == "all" else select("Part", ["all", 1, 2])
    picked = [
        entry
        for entry in entries
        if (year == "all" or entry.year == year) and (day == "all" or entry.day == day)
    ]
    if not picked:
        raise UsageError(f"No day {day} under year {year}")
    return picked, [1, 2] if part == "all" else [part]


def load_day(entry):
    """Import a discovered day's solution module.

    Args:
        entry: Discovered day identifying the module.

    Returns:
        The imported module.

    Raises:
        ImportError: If the module cannot be imported.
    """
    return importlib.import_module(f"advent_of_code.year{entry.year}.day{entry.day:02}")


def run_day(entry, parts):
    """Run each requested part of a day and check it against the recorded answers.

    Args:
        entry: Discovered day to run.
        parts: Part numbers to report, in display order.

    Returns:
        One PartResult per requested part, in the same order.
    """
    try:
        module = load_day(entry)
        expected = read_expected(entry.year, entry.day)
    except Exception as error:
        return [PartResult(f"error: {error}", failed=True)] * len(parts)
    puzzle_input = read_input(entry.year, entry.day)
    if puzzle_input is None:
        return [
            PartResult(f"no input yet (expected {input_path(entry.year, entry.day)})")
        ] * len(parts)
    return [
        checked(
            run_part(entry, module, part, puzzle_input), expected.get(f"part{part}")
        )
        for part in parts
    ]


def run_part(entry, module, part, puzzle_input):
    """Run and time one part's solver.

    Args:
        entry: Discovered day the part belongs to.
        module: The day's imported solution module.
        part: Part number, either 1 or 2.
        puzzle_input: The day's puzzle input.

    Returns:
        The part's answer and time, or a wrapped, free-star or error outcome.
    """
    if entry.day == 25 and part == 2:
        return PartResult(FreeStar("free star"), correct=True)
    try:
        solver = solver_for(module, part)
        start = time.perf_counter()
        answer = solver(puzzle_input)
        return PartResult(str(answer), elapsed=(time.perf_counter() - start) * 1000)
    except Exception as error:
        if is_not_implemented(error):
            return PartResult(Wrapped("wrapped"))
        return PartResult(f"error: {error}", failed=True)


def checked(result, expected):
    """Compare an answer with the recorded one.

    Args:
        result: The part's result.
        expected: The recorded answer, or None if none is recorded.

    Returns:
        The result marked correct or incorrect, or unchanged when there is no
        answer to compare.
    """
    if expected is None or result.elapsed is None:
        return result
    return replace(result, correct=result.outcome == str(expected))


def solver_for(module, part):
    """Find a part's solver in a day's module.

    Args:
        module: The day's imported solution module.
        part: Part number, either 1 or 2.

    Returns:
        The module's part1 or part2 function.

    Raises:
        ValueError: If the module does not export that function.
    """
    solver = getattr(module, f"part{part}", None)
    if not callable(solver):
        raise ValueError(f"the day does not export part{part}()")
    return solver


def format_outcome(result, year):
    """Present an answer, an unfinished part, or a runner problem.

    Args:
        result: The part's outcome, time, failure flag and correctness.
        year: Puzzle year, used to select the theme.

    Returns:
        The outcome padded to the answer column, with terminal colors when enabled.
    """
    text, code = outcome_text_and_color(result, theme_for(year))
    return color(text.ljust(ANSWER_WIDTH), code)


def outcome_text_and_color(result: PartResult, theme: YearTheme) -> tuple[str, str]:
    """Choose an outcome's symbol, text and ANSI color code.

    Args:
        result: The part's outcome, time, failure flag and correctness.
        theme: The year's theme.

    Returns:
        The plain outcome text and its color code.
    """
    if result.failed:
        return f"🪨 {result.outcome}", "31"
    if isinstance(result.outcome, FreeStar):
        return "🎄 free star", "32"
    if isinstance(result.outcome, Wrapped):
        return theme.unsolved, "33"
    if result.elapsed is None or result.correct is None:
        return f"📜 {result.outcome}", "33"
    if result.correct is False:
        return f"❌ {result.outcome}", "31"
    return f"{theme.solved} {result.outcome}", "32"


def format_milliseconds(elapsed):
    """Format a duration in suitable units and align it with other times.

    Args:
        elapsed: Time in milliseconds, or None if nothing ran.

    Returns:
        A right-aligned duration, or blanks of the same width when no time exists.
    """
    if elapsed is None:
        return " " * 15
    if round(elapsed, 2) < 1000:
        return f"{elapsed:.2f} ms".rjust(15)

    total_seconds, centiseconds = divmod(round(elapsed / 10), 100)
    total_minutes, seconds = divmod(total_seconds, 60)
    hours, minutes = divmod(total_minutes, 60)
    if hours:
        duration = f"{hours}h {minutes:02}m {seconds:02}.{centiseconds:02}s"
    elif minutes:
        duration = f"{minutes}m {seconds:02}.{centiseconds:02}s"
    else:
        duration = f"{seconds}.{centiseconds:02} s"
    return duration.rjust(15)


def format_part(part, result, year):
    """Label a part's outcome and append its time when it ran.

    Args:
        part: Part number, either 1 or 2.
        result: The part's outcome, time, failure flag and correctness.
        year: Puzzle year, used to select the theme.

    Returns:
        Text such as "Part 1: 🍇 42                   1.23 ms".
    """
    outcome = format_outcome(result, year)
    return f"Part {part}: {outcome} {format_milliseconds(result.elapsed)}"


def format_stars(parts, results):
    """Show which of the day's two stars were earned.

    Args:
        parts: Part numbers that were run.
        results: One PartResult per part, in the same order.

    Returns:
        Text such as "[★ ·]": a star for each answer matching the recorded one,
        otherwise a dot.
    """
    earned = {part for part, result in zip(parts, results) if result.correct}
    return (
        "["
        + " ".join(color("★", "33") if part in earned else "·" for part in (1, 2))
        + "]"
    )


def format_total_time(results):
    """Sum the times of the parts that ran.

    Args:
        results: The day's part results.

    Returns:
        A total duration, or an empty string when no part ran.
    """
    times = [result.elapsed for result in results if result.elapsed is not None]
    return f"total {format_milliseconds(sum(times))}" if times else ""


def format_day(entry, parts, results):
    """Build a day's output line from its part results.

    Args:
        entry: Discovered day that was run.
        parts: Part numbers that were run, in display order.
        results: One PartResult per part, in the same order.

    Returns:
        The day's stars and label, each part's outcome and time, and the total
        time, split into columns.
    """
    columns = [
        format_stars(parts, results),
        f"Day {entry.day:02}",
        *(
            format_part(part, result, entry.year)
            for part, result in zip(parts, results)
        ),
        format_total_time(results),
    ]
    return COLUMN_SEPARATOR.join(column for column in columns if column)


def main(argv=None):
    """Run the command-line application.

    Args:
        argv: Arguments without the program name, or None to use sys.argv.

    Returns:
        Exit status: 0 for success, 1 for a solver error, 2 for invalid usage,
        or 130 when the menu is cancelled.
    """
    try:
        selection = parse_selection(sys.argv[1:] if argv is None else argv)
        print(banner())
        entries, parts = choose(discover(), selection)
        failed = False
        last_year = None
        for entry in entries:
            if entry.year != last_year:
                print(color(f"\n── 🎄 {entry.year} {'─' * 30}", "36"))
                last_year = entry.year
            results = run_day(entry, parts)
            failed |= any(result.failed for result in results)
            print(format_day(entry, parts, results))
        return 1 if failed else 0
    except MenuCancelled, KeyboardInterrupt:
        print("🛷 Back to the North Pole. Merry Christmas!")
        return 130
    except UsageError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
