import argparse
import importlib
import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from advent_of_code.answers import UNSOLVED
from advent_of_code.input import input_path, read_input
from advent_of_code.menu import select_choice
from advent_of_code.theme import banner, color, theme_for


@dataclass(frozen=True)
class Day:
    """Identify a discovered puzzle module by year, day, and file path."""
    year: int
    day: int
    file: Path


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
    entries = []
    for year in root.iterdir():
        if not year.is_dir() or not re.fullmatch(r"year\d{4}", year.name):
            continue
        for day in year.iterdir():
            if not day.is_dir() or not re.fullmatch(r"day\d{2}", day.name):
                continue
            file = day / (day.name + ".py")
            if file.is_file():
                entries.append(Day(int(year.name[4:]), int(day.name[3:]), file))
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
        UsageError: If there are too many positional arguments or a selection is invalid.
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
    return tuple(parse_level(name, getattr(args, name) or positional[index])
                 for index, name in enumerate(("year", "day", "part")))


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
        raise UsageError("No yearYYYY/dayNN/dayNN.py solutions found")
    if year is None:
        year = select("Year", ["all", *years])
    if year != "all" and year not in years:
        raise UsageError(f"No solutions for year {year}; available: {', '.join(map(str, years))}")
    days = sorted({entry.day for entry in entries if year == "all" or entry.year == year})
    if day is None:
        day = "all" if year == "all" else select("Day", ["all", *days])
    if part is None:
        part = "all" if day == "all" else select("Part", ["all", 1, 2])
    picked = [entry for entry in entries
              if (year == "all" or entry.year == year) and (day == "all" or entry.day == day)]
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
    return importlib.import_module(f"advent_of_code.year{entry.year}.day{entry.day:02}.day{entry.day:02}")


def run_day(entry, parts):
    """Run a day's solver once and collect the requested results.

    Args:
        entry: Discovered day to run.
        parts: Part numbers to report, in display order.

    Returns:
        A tuple of outcome strings, elapsed milliseconds or None, and an error flag.
    """
    try:
        module = load_day(entry)
        solve = getattr(module, "solve", None)
        if not callable(solve):
            raise ValueError("the day does not export solve()")
        puzzle_input = read_input(entry.year, entry.day)
        if puzzle_input is None:
            return ["no input yet (expected " + str(input_path(entry.year, entry.day)) + ")"] * len(parts), None, False
        start = time.perf_counter()
        answers = solve(puzzle_input)
        elapsed = (time.perf_counter() - start) * 1000
        outcomes = [FreeStar("free star") if entry.day == 25 and part == 2 else
                    Wrapped("wrapped") if answers[part - 1] is UNSOLVED else str(answers[part - 1])
                    for part in parts]
        return outcomes, elapsed, False
    except Exception as error:
        if isinstance(error, NotImplementedError) and str(error).lower() == "not implemented":
            return [Wrapped("wrapped")] * len(parts), None, False
        return [f"error: {error}"] * len(parts), None, True


def format_outcome(outcome, year, failed, elapsed):
    """Present an answer, an unfinished part, or a runner problem.

    Args:
        outcome: Answer or marked runner outcome to display.
        year: Puzzle year, used to select the theme.
        failed: Whether the day's run failed.
        elapsed: Solver time in milliseconds, or None if the solver did not run.

    Returns:
        The formatted outcome, with terminal colors when enabled.
    """
    theme = theme_for(year)
    if failed:
        return color(f"🪨 {outcome}", "31")
    if isinstance(outcome, FreeStar):
        return "🎄 free star"
    if isinstance(outcome, Wrapped):
        return color(f"{theme.unsolved} (unsolved)", "33")
    if elapsed is None:
        return color(f"📜 {outcome}", "33")
    return color(f"{theme.solved} {outcome}", "32")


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
            outcomes, elapsed, error = run_day(entry, parts)
            failed |= error
            columns = "  ".join(f"Part {part}: {format_outcome(outcome, entry.year, error, elapsed)}"
                                for part, outcome in zip(parts, outcomes))
            timing = f"  {elapsed:.2f} ms" if elapsed is not None else ""
            print(f"{entry.year} Day {entry.day:02}: {columns}{timing}")
        return 1 if failed else 0
    except (MenuCancelled, KeyboardInterrupt):
        print("🛷 Back to the North Pole. Merry Christmas!")
        return 130
    except UsageError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
