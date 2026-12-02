"""Shared answer marker and direct day runner."""

from collections.abc import Callable

from advent_of_code.input import input_path, read_input

UNSOLVED = object()


def print_answers(year: int, day: int, solve: Callable) -> None:
    puzzle_input = read_input(year, day)
    if puzzle_input is None:
        raise SystemExit(f"No input found at {input_path(year, day)}")
    for part, value in enumerate(solve(puzzle_input), 1):
        print(f"part {part}: {'unsolved' if value is UNSOLVED else value}")