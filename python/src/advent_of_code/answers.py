"""Recognise unfinished parts and run a day directly."""

from collections.abc import Callable

from advent_of_code.input import input_path, read_input

Solver = Callable[[str], object]


def is_not_implemented(error: BaseException) -> bool:
    """Tell whether an error is the standard stub for an unfinished part.

    Args:
        error: Error raised by a part's solver.

    Returns:
        True for NotImplementedError("not implemented"), in any letter case.
    """
    return (
        isinstance(error, NotImplementedError)
        and str(error).lower() == "not implemented"
    )


def answer_text(solver: Solver, puzzle_input: str) -> str:
    """Solve one part, describing an unfinished part as unsolved.

    Args:
        solver: The part's solver.
        puzzle_input: The day's puzzle input.

    Returns:
        The answer as text, or "unsolved".
    """
    try:
        return str(solver(puzzle_input))
    except NotImplementedError as error:
        if not is_not_implemented(error):
            raise
        return "unsolved"


def print_answers(year: int, day: int, part1: Solver, part2: Solver) -> None:
    """Print both parts' answers for a day's private input.

    Args:
        year: Puzzle year.
        day: Puzzle day, from 1 to 25.
        part1: Solver for part 1.
        part2: Solver for part 2.

    Raises:
        SystemExit: If the day's input is missing.
    """
    puzzle_input = read_input(year, day)
    if puzzle_input is None:
        raise SystemExit(f"No input found at {input_path(year, day)}")
    for part, solver in enumerate((part1, part2), 1):
        print(f"part {part}: {answer_text(solver, puzzle_input)}")
