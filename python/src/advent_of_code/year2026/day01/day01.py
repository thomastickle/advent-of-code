"""Advent of Code 2026, day 1."""
from collections import Counter
from math import prod

from advent_of_code.answers import print_answers


def solve(puzzle_input: str) -> tuple[int, int]:
    """Solve both parts of Day 1.

    Args:
        puzzle_input: Container IDs as integers, one per line.

    Returns:
        A tuple containing the product of the three most common IDs, followed by
        the product of the three least common IDs.

    Raises:
        ValueError: If a line is not a valid integer.
    """
    container_ids = [int(line) for line in puzzle_input.splitlines()]
    ranked_ids = Counter(container_ids).most_common()
    part1_result = prod(value for value, _ in ranked_ids[:3])
    part2_result = prod(value for value, _ in ranked_ids[-3:])
    return part1_result, part2_result


if __name__ == "__main__":
    print_answers(2026, 1, solve)
