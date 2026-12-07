"""Advent of Code 2026, day 1."""
from collections import Counter
from math import prod

from advent_of_code.answers import print_answers


def ranked_container_ids(puzzle_input: str) -> list[tuple[int, int]]:
    """Rank container IDs from most to least common.

    Args:
        puzzle_input: Container IDs as integers, one per line.

    Returns:
        (ID, count) pairs, most common first.

    Raises:
        ValueError: If a line is not a valid integer.
    """
    container_ids = [int(line) for line in puzzle_input.splitlines()]
    return Counter(container_ids).most_common()


def part1(puzzle_input: str) -> int:
    """Return the product of the three most common container IDs.

    Args:
        puzzle_input: Container IDs as integers, one per line.
    """
    return prod(value for value, _ in ranked_container_ids(puzzle_input)[:3])


def part2(puzzle_input: str) -> int:
    """Return the product of the three least common container IDs.

    Args:
        puzzle_input: Container IDs as integers, one per line.
    """
    return prod(value for value, _ in ranked_container_ids(puzzle_input)[-3:])


if __name__ == "__main__":
    print_answers(2026, 1, part1, part2)
