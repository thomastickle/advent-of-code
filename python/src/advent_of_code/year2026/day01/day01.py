"""Advent of Code 2026, day 1."""
from collections import Counter
from math import prod

from advent_of_code.answers import print_answers

def part1(container_ids: list[int]) -> int:
    """Return the product of the three most common container IDs.

    Args:
        container_ids: List of container IDs.

    Returns:
        The product of the three most common IDs.
    """
    counts = Counter(container_ids)
    top_three = counts.most_common(3)
    return prod(value for value, _ in top_three)


def part2(container_ids: list[int]) -> int:
    """Return the product of the three least common container IDs.

    Args:
        container_ids: List of container IDs.

    Returns:
        The product of the three least common IDs.
    """
    counts = Counter(container_ids)
    bottom_three = counts.most_common()[-3:]
    return prod(value for value, _ in bottom_three)


def solve(puzzle_input: str) -> tuple[int, int]:
    """Solve both parts of Day 1.

    Args:
        puzzle_input: Container IDs as integers, one per line.

    Returns:
        A tuple containing the answers to parts 1 and 2.

    Raises:
        ValueError: If a line is not a valid integer.
    """
    container_ids = [int(line) for line in puzzle_input.splitlines()]
    part1_result = part1(container_ids)
    part2_result = part2(container_ids)
    return part1_result, part2_result


if __name__ == "__main__":
    print_answers(2026, 1, solve)
