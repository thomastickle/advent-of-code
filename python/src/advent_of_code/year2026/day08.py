"""Advent of Code 2026, day 8."""
from math import isqrt
from typing import TypedDict

from advent_of_code.answers import print_answers


class PuzzleInputs(TypedDict):
    """Seed and one-based password location from the puzzle input."""

    seed: str
    password_start: int
    password_length: int


def parse_input(puzzle_input: str) -> PuzzleInputs:
    """Parse the seed and password parameters.

    Args:
        puzzle_input: The seed and password parameters, one per line.

    Returns:
        The seed, one-based password start, and password length.
    """
    fields = dict(line.split(": ", 1) for line in puzzle_input.splitlines() if line)
    return PuzzleInputs(
        seed=fields["Seed"],
        password_start=int(fields["Password start"]),
        password_length=int(fields["Password length"]),
    )


def part1(puzzle_input: str) -> str:
    """Find the password generated from the seed and parameters.

    Args:
        puzzle_input: The seed, password start, and password length.

    Returns:
        The generated password.
    """
    puzzle_inputs = parse_input(puzzle_input)
    return get_password(puzzle_inputs)


def char_at(seed: str, position: int) -> str:
    """Trace a zero-based stream position back to a character in the seed.

    Each appended block reverses a window from an earlier part of the stream.
    The quadratic formula locates the block using triangular-number boundaries;
    the offset within that block identifies the source position to trace next.

    Args:
        seed: The nonempty seed used to extend the stream.
        position: Zero-based position in the extended stream.

    Returns:
        The character at the requested position.
    """
    if position < len(seed):
        return seed[position]

    offset_after_seed = position - len(seed)
    previous_steps = (isqrt(1 + 8 * offset_after_seed) - 1) // 2
    start_of_step = previous_steps * (previous_steps + 1) // 2
    offset_in_step = offset_after_seed - start_of_step
    source_position = 2 * previous_steps - offset_in_step
    return char_at(seed, source_position)


def get_password(puzzle_inputs: PuzzleInputs) -> str:
    """Read the requested password from the extended stream.

    Args:
        puzzle_inputs: The seed and one-based password location.

    Returns:
        The characters at the requested password location.
    """
    seed = puzzle_inputs["seed"]
    password_start = puzzle_inputs["password_start"] - 1
    password_length = puzzle_inputs["password_length"]
    password = ""
    for i in range(password_length):
        password += char_at(seed, password_start + i)
    return password


def part2(puzzle_input: str) -> str:
    """Find the password using the adjusted starting position.

    Args:
        puzzle_input: The puzzle input.

    Returns:
        The generated password.
    """
    puzzle_inputs = parse_input(puzzle_input)
    puzzle_inputs["password_start"] += 100_000_000_000_000
    return get_password(puzzle_inputs)


if __name__ == "__main__":
    print_answers(2026, 8, part1, part2)
